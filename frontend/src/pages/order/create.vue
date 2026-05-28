<template>
  <view class="create-order-container">
    <view class="type-selector">
      <view
        class="type-item"
        v-for="item in orderTypes"
        :key="item.value"
        :class="{ active: form.order_type === item.value }"
        @tap="selectType(item.value)"
      >
        <text class="type-icon">{{ item.icon }}</text>
        <text class="type-name">{{ item.label }}</text>
      </view>
    </view>

    <view class="address-section">
      <view class="address-card pickup">
        <view class="address-header">
          <view class="address-tag pickup-tag">取</view>
          <text class="address-label">取件地址</text>
        </view>
        <textarea
          v-model="form.pickup_address"
          class="address-input"
          placeholder="请输入取件详细地址"
          :maxlength="200"
        />
        <view class="location-btn" @tap="getLocation('pickup')">
          <text>📍 获取当前位置</text>
        </view>
      </view>

      <view class="address-arrow">
        <text class="arrow-icon">⬇️</text>
      </view>

      <view class="address-card delivery">
        <view class="address-header">
          <view class="address-tag delivery-tag">送</view>
          <text class="address-label">送达地址</text>
        </view>
        <textarea
          v-model="form.delivery_address"
          class="address-input"
          placeholder="请输入送达详细地址"
          :maxlength="200"
        />
      </view>
    </view>

    <view class="item-section card">
      <view class="section-title">
        <text class="title">物品信息</text>
      </view>

      <view class="form-item">
        <text class="label">物品名称</text>
        <input
          v-model="form.item_name"
          class="input"
          placeholder="请输入物品名称（选填）"
        />
      </view>

      <view class="form-item">
        <text class="label">物品重量(kg)</text>
        <input
          v-model.number="form.item_weight"
          class="input"
          type="digit"
          placeholder="请输入重量"
        />
      </view>

      <view class="form-item">
        <text class="label">备注</text>
        <textarea
          v-model="form.remark"
          class="input textarea"
          placeholder="请输入服务备注（选填）"
          :maxlength="200"
        />
      </view>

      <view class="form-item">
        <text class="label">预约时间</text>
        <picker
          mode="date"
          :value="form.appointment_date"
          @change="onDateChange"
        >
          <view class="picker-value">
            {{ form.appointment_date || '请选择日期' }}
          </view>
        </picker>
        <picker
          mode="time"
          :value="form.appointment_time"
          @change="onTimeChange"
        >
          <view class="picker-value">
            {{ form.appointment_time || '请选择时间' }}
          </view>
        </picker>
      </view>

      <view class="form-item">
        <text class="label">加急服务</text>
        <switch
          :checked="form.is_urgent"
          @change="onUrgentChange"
          color="#FF8C00"
        />
        <text class="urgent-tip">加价30%</text>
      </view>
    </view>

    <view class="price-section card" v-if="priceDetail">
      <view class="section-title">
        <text class="title">费用明细</text>
      </view>

      <view class="price-item">
        <text class="price-label">基础费</text>
        <text class="price-value">¥{{ priceDetail.base_price }}</text>
      </view>
      <view class="price-item">
        <text class="price-label">里程费({{ priceDetail.distance.toFixed(1) }}km)</text>
        <text class="price-value">¥{{ priceDetail.distance_price }}</text>
      </view>
      <view class="price-item">
        <text class="price-label">重量费</text>
        <text class="price-value">¥{{ priceDetail.weight_price }}</text>
      </view>
      <view class="price-item" v-if="priceDetail.night_surcharge > 0">
        <text class="price-label">夜间溢价</text>
        <text class="price-value">¥{{ priceDetail.night_surcharge }}</text>
      </view>
      <view class="price-item" v-if="priceDetail.urgent_surcharge > 0">
        <text class="price-label">加急费</text>
        <text class="price-value">¥{{ priceDetail.urgent_surcharge }}</text>
      </view>

      <view class="price-total">
        <text class="total-label">预计费用</text>
        <text class="total-value">¥{{ priceDetail.total_price }}</text>
      </view>
    </view>

    <view class="bottom-bar safe-area-bottom">
      <view class="price-display">
        <text class="price-label">预估</text>
        <text class="price-amount">¥{{ priceDetail?.total_price || '0.00' }}</text>
      </view>
      <button class="btn-secondary submit-btn" @tap="calculatePrice" v-if="!priceDetail">
        计算价格
      </button>
      <button class="btn-primary submit-btn" @tap="submitOrder" v-else :loading="submitting">
        提交订单
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { useOrderStore } from '@/stores/order.js'
import { locationUtils, pricingCalculator } from '@/common/utils/map.js'

const orderStore = useOrderStore()

const orderTypes = [
  { value: 'buy', label: '代买', icon: '🛒' },
  { value: 'pickup', label: '代取件', icon: '📦' },
  { value: 'queue', label: '代排队', icon: '⏰' },
  { value: 'delivery', label: '同城配送', icon: '🚴' }
]

const form = reactive({
  order_type: 'delivery',
  pickup_address: '',
  pickup_latitude: 39.9042,
  pickup_longitude: 116.4074,
  delivery_address: '',
  delivery_latitude: 39.9142,
  delivery_longitude: 116.4174,
  item_name: '',
  item_weight: 0,
  remark: '',
  appointment_date: '',
  appointment_time: '',
  appointment_time_full: null,
  is_urgent: false
})

const priceDetail = ref(null)
const submitting = ref(false)

const selectType = (type) => {
  form.order_type = type
  priceDetail.value = null
}

const getLocation = async (type) => {
  try {
    const location = await locationUtils.getCurrentLocation()
    if (type === 'pickup') {
      form.pickup_latitude = location.latitude
      form.pickup_longitude = location.longitude
      form.pickup_address = location.address || '当前位置'
    } else {
      form.delivery_latitude = location.latitude
      form.delivery_longitude = location.longitude
      form.delivery_address = location.address || '当前位置'
    }
    uni.showToast({ title: '位置获取成功', icon: 'success' })
  } catch (error) {
    console.error('获取位置失败', error)
    uni.showToast({ title: '获取位置失败', icon: 'none' })
  }
}

const onDateChange = (e) => {
  form.appointment_date = e.detail.value
  updateAppointmentTime()
}

const onTimeChange = (e) => {
  form.appointment_time = e.detail.value
  updateAppointmentTime()
}

const updateAppointmentTime = () => {
  if (form.appointment_date && form.appointment_time) {
    form.appointment_time_full = new Date(
      `${form.appointment_date} ${form.appointment_time}`
    )
  }
}

const onUrgentChange = (e) => {
  form.is_urgent = e.detail.value
  if (priceDetail.value) {
    calculatePrice()
  }
}

const calculatePrice = async () => {
  if (!form.pickup_address) {
    uni.showToast({ title: '请输入取件地址', icon: 'none' })
    return
  }
  if (!form.delivery_address) {
    uni.showToast({ title: '请输入送达地址', icon: 'none' })
    return
  }

  try {
    uni.showLoading({ title: '计算中...' })

    let pickupLat = form.pickup_latitude
    let pickupLng = form.pickup_longitude
    let deliveryLat = form.delivery_latitude
    let deliveryLng = form.delivery_longitude

    if (form.pickup_address && (!form.pickup_latitude || form.pickup_latitude === 39.9042)) {
      try {
        const pickupCoords = await locationUtils.geocode(form.pickup_address)
        pickupLat = pickupCoords.latitude
        pickupLng = pickupCoords.longitude
        form.pickup_latitude = pickupLat
        form.pickup_longitude = pickupLng
      } catch (e) {
        console.log('取件地址解析失败，使用默认坐标')
      }
    }

    if (form.delivery_address && (!form.delivery_latitude || form.delivery_latitude === 39.9142)) {
      try {
        const deliveryCoords = await locationUtils.geocode(form.delivery_address)
        deliveryLat = deliveryCoords.latitude
        deliveryLng = deliveryCoords.longitude
        form.delivery_latitude = deliveryLat
        form.delivery_longitude = deliveryLng
      } catch (e) {
        console.log('送达地址解析失败，使用默认坐标')
      }
    }

    const distance = locationUtils.calculateDistance(
      pickupLat,
      pickupLng,
      deliveryLat,
      deliveryLng
    )

    const orderTime = form.appointment_time_full || new Date()
    const result = pricingCalculator.calculatePrice(
      distance,
      form.item_weight || 0,
      form.is_urgent,
      orderTime
    )

    priceDetail.value = result
    uni.hideLoading()
  } catch (error) {
    uni.hideLoading()
    console.error('计算价格失败', error)
    uni.showToast({ title: '计算价格失败', icon: 'none' })
  }
}

const submitOrder = async () => {
  submitting.value = true
  try {
    const orderData = {
      order_type: form.order_type,
      pickup_address: form.pickup_address,
      pickup_latitude: form.pickup_latitude,
      pickup_longitude: form.pickup_longitude,
      delivery_address: form.delivery_address,
      delivery_latitude: form.delivery_latitude,
      delivery_longitude: form.delivery_longitude,
      item_name: form.item_name,
      item_weight: form.item_weight || 0,
      remark: form.remark,
      appointment_time: form.appointment_time_full,
      is_urgent: form.is_urgent
    }

    const order = await orderStore.createOrder(orderData)

    uni.showToast({ title: '订单创建成功', icon: 'success' })

    setTimeout(() => {
      uni.navigateTo({
        url: `/pages/payment/pay?order_id=${order.id}`
      })
    }, 1500)
  } catch (error) {
    console.error('创建订单失败', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  const options = currentPage.options
  if (options.type) {
    form.order_type = options.type
  }
})
</script>

<style lang="scss" scoped>
.create-order-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 200rpx;
}

.type-selector {
  display: flex;
  background: #fff;
  padding: 30rpx 20rpx;
  gap: 20rpx;

  .type-item {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 20rpx;
    border-radius: 16rpx;
    background: #f5f7fa;
    transition: all 0.3s;

    &.active {
      background: linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%);

      .type-name {
        color: #fff;
      }
    }

    .type-icon {
      font-size: 40rpx;
      margin-bottom: 10rpx;
    }

    .type-name {
      font-size: 26rpx;
      color: #333;
    }
  }
}

.address-section {
  background: #fff;
  padding: 30rpx;
  margin-top: 20rpx;

  .address-card {
    border-radius: 16rpx;
    padding: 30rpx;

    &.pickup {
      background: #E3F2FD;
    }

    &.delivery {
      background: #E8F5E9;
    }

    .address-header {
      display: flex;
      align-items: center;
      margin-bottom: 20rpx;

      .address-tag {
        width: 48rpx;
        height: 48rpx;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24rpx;
        color: #fff;
        margin-right: 16rpx;
      }

      .pickup-tag {
        background: #1E90FF;
      }

      .delivery-tag {
        background: #4CAF50;
      }

      .address-label {
        font-size: 30rpx;
        font-weight: 500;
        color: #333;
      }
    }

    .address-input {
      width: 100%;
      min-height: 100rpx;
      background: #fff;
      border-radius: 12rpx;
      padding: 20rpx;
      font-size: 28rpx;
      box-sizing: border-box;
    }

    .location-btn {
      margin-top: 16rpx;
      font-size: 24rpx;
      color: #1E90FF;
    }
  }

  .address-arrow {
    text-align: center;
    margin: 10rpx 0;

    .arrow-icon {
      font-size: 32rpx;
      color: #999;
    }
  }
}

.card {
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  padding: 30rpx;
}

.section-title {
  margin-bottom: 30rpx;

  .title {
    font-size: 32rpx;
    font-weight: 500;
    color: #333;
  }
}

.form-item {
  margin-bottom: 30rpx;

  .label {
    display: block;
    font-size: 28rpx;
    color: #666;
    margin-bottom: 16rpx;
  }

  .input {
    width: 100%;
    min-height: 80rpx;
    background: #f5f7fa;
    border-radius: 12rpx;
    padding: 20rpx;
    font-size: 28rpx;
    box-sizing: border-box;
  }

  .textarea {
    min-height: 150rpx;
  }

  .picker-value {
    background: #f5f7fa;
    border-radius: 12rpx;
    padding: 20rpx;
    font-size: 28rpx;
    margin-bottom: 16rpx;
  }

  .urgent-tip {
    font-size: 24rpx;
    color: #FF8C00;
    margin-left: 10rpx;
  }
}

.price-section {
  .price-item {
    display: flex;
    justify-content: space-between;
    padding: 16rpx 0;
    border-bottom: 1rpx solid #f5f5f5;

    .price-label {
      font-size: 28rpx;
      color: #666;
    }

    .price-value {
      font-size: 28rpx;
      color: #333;
    }
  }

  .price-total {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 20rpx;
    margin-top: 10rpx;
    border-top: 2rpx solid #f5f5f5;

    .total-label {
      font-size: 30rpx;
      font-weight: 500;
      color: #333;
    }

    .total-value {
      font-size: 40rpx;
      font-weight: bold;
      color: #FF6B6B;
    }
  }
}

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  padding: 20rpx 30rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 -2rpx 20rpx rgba(0, 0, 0, 0.1);

  .price-display {
    display: flex;
    align-items: baseline;

    .price-label {
      font-size: 26rpx;
      color: #666;
      margin-right: 10rpx;
    }

    .price-amount {
      font-size: 40rpx;
      font-weight: bold;
      color: #FF6B6B;
    }
  }

  .submit-btn {
    width: 300rpx;
    height: 80rpx;
    font-size: 32rpx;
  }
}
</style>
