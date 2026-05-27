const BASE_URL = 'http://localhost:8000/api'

export const request = (options) => {
  return new Promise((resolve, reject) => {
    const token = uni.getStorageSync('token')

    uni.request({
      url: BASE_URL + options.url,
      method: options.method || 'GET',
      data: options.data || {},
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else if (res.statusCode === 401) {
          uni.removeStorageSync('token')
          uni.removeStorageSync('userInfo')
          uni.removeStorageSync('userType')
          uni.navigateTo({ url: '/pages/login/login' })
          reject(new Error('登录已过期'))
        } else {
          uni.showToast({
            title: res.data?.detail || '请求失败',
            icon: 'none'
          })
          reject(res.data)
        }
      },
      fail: (err) => {
        uni.showToast({
          title: '网络连接失败',
          icon: 'none'
        })
        reject(err)
      }
    })
  })
}

export const api = {
  login: (data) => request({ url: '/auth/login', method: 'POST', data }),
  registerUser: (data) => request({ url: '/auth/register/user', method: 'POST', data }),
  registerRider: (data) => request({ url: '/auth/register/rider', method: 'POST', data }),
  getUserInfo: () => request({ url: '/auth/me/user' }),
  getRiderInfo: () => request({ url: '/auth/me/rider' }),
  updateUserInfo: (data) => request({ url: '/auth/me/user', method: 'PUT', data }),

  getAddresses: () => request({ url: '/addresses' }),
  getDefaultAddress: () => request({ url: '/addresses/default' }),
  createAddress: (data) => request({ url: '/addresses', method: 'POST', data }),
  updateAddress: (id, data) => request({ url: `/addresses/${id}`, method: 'PUT', data }),
  deleteAddress: (id) => request({ url: `/addresses/${id}`, method: 'DELETE' }),

  calculatePrice: (data) => request({ url: '/orders/calculate', method: 'POST', data }),
  createOrder: (data) => request({ url: '/orders', method: 'POST', data }),
  getOrders: (params) => request({ url: '/orders', data: params }),
  getOrderDetail: (id) => request({ url: `/orders/${id}` }),
  updateOrderStatus: (id, data) => request({ url: `/orders/${id}/status`, method: 'PUT', data }),
  grabOrder: (id) => request({ url: `/orders/${id}/grab`, method: 'POST' }),
  getAvailableOrders: () => request({ url: '/orders/dispatch/available' }),
  createReview: (id, data) => request({ url: `/orders/${id}/review`, method: 'POST', data }),
  getOrderTracking: (id) => request({ url: `/orders/${id}/tracking` }),
  updateTracking: (id, data) => request({ url: `/orders/${id}/tracking`, method: 'POST', data }),

  createPayment: (data) => request({ url: '/payments', method: 'POST', data }),
  getPayments: () => request({ url: '/payments' }),
  rechargeWallet: (amount) => request({ url: '/payments/wallet/recharge', method: 'POST', data: { amount } }),
  getWalletRecords: () => request({ url: '/payments/wallet/records' }),
  getRiderEarnings: () => request({ url: '/payments/rider/earnings' }),
  getRiderEarningsStats: () => request({ url: '/payments/rider/earnings/stats' }),
  riderWithdraw: (amount) => request({ url: '/payments/rider/withdraw', method: 'POST', data: { amount } }),

  updateRiderStatus: (data) => request({ url: '/riders/status', method: 'PUT', data }),
  updateRiderLocation: (data) => request({ url: '/riders/location', method: 'POST', data }),
  getActiveOrders: () => request({ url: '/riders/orders/active' }),
  getRiderReviews: () => request({ url: '/riders/reviews' }),
  getRiderDetail: (id) => request({ url: `/riders/${id}` }),

  getCoupons: () => request({ url: '/coupons' }),
  claimCoupon: (id) => request({ url: `/coupons/${id}/claim`, method: 'POST' }),
  getMyCoupons: () => request({ url: '/coupons/my' })
}
