const AMAP_KEY = '16a960d11532e5d71f6f64f7b35aa12a'

const getDefaultLocation = () => {
  return {
    latitude: 39.9042,
    longitude: 116.4074,
    address: '北京市'
  }
}

const callAmapApi = async (url, params) => {
  try {
    const queryString = new URLSearchParams({
      key: AMAP_KEY,
      ...params
    }).toString()
    
    const response = await fetch(`https://restapi.amap.com${url}?${queryString}`)
    return await response.json()
  } catch (error) {
    console.error('高德API调用失败', error)
    throw error
  }
}

export const locationUtils = {
  getCurrentLocation: () => {
    return new Promise((resolve) => {
      if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
          async (position) => {
            const lat = position.coords.latitude
            const lng = position.coords.longitude
            try {
              const addressInfo = await locationUtils.regeocode(lat, lng)
              resolve({
                latitude: lat,
                longitude: lng,
                address: addressInfo.address || '当前位置'
              })
            } catch {
              resolve({
                latitude: lat,
                longitude: lng,
                address: '当前位置'
              })
            }
          },
          (error) => {
            console.warn('浏览器定位失败，使用默认位置', error)
            resolve(getDefaultLocation())
          },
          {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 0
          }
        )
      } else {
        uni.getLocation({
          type: 'gcj02',
          success: (res) => {
            resolve({
              latitude: res.latitude,
              longitude: res.longitude,
              address: '当前位置'
            })
          },
          fail: (err) => {
            console.warn('uni定位失败，使用默认位置', err)
            resolve(getDefaultLocation())
          }
        })
      }
    })
  },

  calculateDistance: (lat1, lng1, lat2, lng2) => {
    const radLat1 = (lat1 * Math.PI) / 180
    const radLat2 = (lat2 * Math.PI) / 180
    const a = radLat1 - radLat2
    const b = (lng1 * Math.PI) / 180 - (lng2 * Math.PI) / 180
    const s = 2 * Math.asin(
      Math.sqrt(
        Math.pow(Math.sin(a / 2), 2) +
        Math.cos(radLat1) * Math.cos(radLat2) * Math.pow(Math.sin(b / 2), 2)
      )
    )
    const distance = s * 6378.137
    return Math.round(distance * 100) / 100
  },

  geocode: async (address) => {
    try {
      const result = await callAmapApi('/v3/geocode/geo', { address })
      
      if (result.status === '1' && result.geocodes && result.geocodes.length > 0) {
        const [lng, lat] = result.geocodes[0].location.split(',')
        return {
          latitude: parseFloat(lat),
          longitude: parseFloat(lng)
        }
      }
      throw new Error('地址解析失败')
    } catch (error) {
      console.warn('地址解析失败，使用默认坐标', error)
      return {
        latitude: 39.9042,
        longitude: 116.4074
      }
    }
  },

  regeocode: async (latitude, longitude) => {
    try {
      const result = await callAmapApi('/v3/geocode/regeo', {
        location: `${longitude},${latitude}`
      })
      
      if (result.status === '1' && result.regeocode) {
        return {
          address: result.regeocode.formatted_address,
          province: result.regeocode.addressComponent?.province,
          city: result.regeocode.addressComponent?.city,
          district: result.regeocode.addressComponent?.district
        }
      }
      throw new Error('逆地址解析失败')
    } catch (error) {
      console.warn('逆地址解析失败，使用默认地址', error)
      return {
        address: '北京市朝阳区',
        province: '北京市',
        city: '北京市',
        district: '朝阳区'
      }
    }
  }
}

export const pricingCalculator = {
  config: {
    BASE_PRICE: 6.0,
    PRICE_PER_KM: 2.0,
    FREE_DISTANCE: 2.0,
    PRICE_PER_KG: 1.0,
    FREE_WEIGHT: 5.0,
    NIGHT_START: 22,
    NIGHT_END: 6,
    NIGHT_SURCHARGE_RATE: 0.3,
    URGENT_SURCHARGE_RATE: 0.3,
    PLATFORM_FEE_RATE: 0.2,
    MIN_DELIVERY_FEE: 6.0
  },

  calculatePrice: (distanceKm, weightKg, isUrgent = false, orderTime = new Date()) => {
    const distance = Math.max(0, distanceKm)
    const weight = Math.max(0, weightKg)

    const basePrice = this.config.BASE_PRICE

    const distancePrice = distance > this.config.FREE_DISTANCE
      ? (distance - this.config.FREE_DISTANCE) * this.config.PRICE_PER_KM
      : 0

    const weightPrice = weight > this.config.FREE_WEIGHT
      ? (weight - this.config.FREE_WEIGHT) * this.config.PRICE_PER_KG
      : 0

    const hour = orderTime.getHours()
    const isNightTime = hour >= this.config.NIGHT_START || hour < this.config.NIGHT_END
    const nightSurcharge = isNightTime
      ? (basePrice + distancePrice + weightPrice) * this.config.NIGHT_SURCHARGE_RATE
      : 0

    const urgentSurcharge = isUrgent
      ? (basePrice + distancePrice + weightPrice) * this.config.URGENT_SURCHARGE_RATE
      : 0

    const totalPrice = Math.max(
      this.config.MIN_DELIVERY_FEE,
      basePrice + distancePrice + weightPrice + nightSurcharge + urgentSurcharge
    )

    const platformFee = totalPrice * this.config.PLATFORM_FEE_RATE
    const riderEarning = totalPrice - platformFee

    return {
      base_price: parseFloat(basePrice.toFixed(2)),
      distance_price: parseFloat(distancePrice.toFixed(2)),
      weight_price: parseFloat(weightPrice.toFixed(2)),
      night_surcharge: parseFloat(nightSurcharge.toFixed(2)),
      urgent_surcharge: parseFloat(urgentSurcharge.toFixed(2)),
      total_price: parseFloat(totalPrice.toFixed(2)),
      platform_fee: parseFloat(platformFee.toFixed(2)),
      rider_earning: parseFloat(riderEarning.toFixed(2)),
      distance: parseFloat(distance.toFixed(2)),
      is_night_time: isNightTime
    }
  }
}

export default {
  locationUtils,
  pricingCalculator
}
