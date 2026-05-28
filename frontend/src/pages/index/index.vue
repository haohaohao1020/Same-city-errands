<template>
  <view class="index-container">
    <view class="header">
      <view class="location-bar">
        <text class="location-icon">📍</text>
        <text class="location-text">{{ currentLocation || '获取位置中...' }}</text>
      </view>
      <view class="user-info" @tap="goToProfile">
        <image
          v-if="userStore.userInfo?.avatar"
          :src="userStore.userInfo.avatar"
          class="avatar"
        />
        <view v-else class="avatar-placeholder">
          <text class="avatar-icon">👤</text>
        </view>
      </view>
    </view>

    <view class="banner">
      <view class="banner-content">
        <text class="banner-title">同城跑腿</text>
        <text class="banner-subtitle">代买·代取·代排队·同城配送</text>
        <text class="banner-desc">30分钟极速送达</text>
      </view>
    </view>

    <view class="service-grid">
      <view class="service-card" v-for="service in services" :key="service.type" @tap="goToCreateOrder(service.type)">
        <view class="service-icon" :style="{ background: service.bgColor }">
          <text>{{ service.icon }}</text>
        </view>
        <text class="service-name">{{ service.name }}</text>
        <text class="service-desc">{{ service.desc }}</text>
      </view>
    </view>

    <view class="quick-actions">
      <view class="action-card" @tap="goToOrders">
        <text class="action-icon">📋</text>
        <view class="action-info">
          <text class="action-title">我的订单</text>
          <text class="action-desc">查看订单状态</text>
        </view>
      </view>
      <view class="action-card" @tap="goToWallet">
        <text class="action-icon">💰</text>
        <view class="action-info">
          <text class="action-title">我的钱包</text>
          <text class="action-desc">余额 ¥{{ userStore.userInfo?.balance || '0.00' }}</text>
        </view>
      </view>
    </view>

    <view class="promo-section">
      <view class="promo-header">
        <text class="promo-title">优惠活动</text>
        <text class="promo-more" @tap="goToCoupons">更多 ›</text>
      </view>
      <scroll-view scroll-x class="promo-list">
        <view class="promo-card" v-for="promo in promotions" :key="promo.id">
          <text class="promo-amount">¥{{ promo.value }}</text>
          <text class="promo-name">{{ promo.name }}</text>
          <text class="promo-condition">满{{ promo.min_amount }}可用</text>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { api } from '@/common/utils/request.js'
import { locationUtils } from '@/common/utils/map.js'

const userStore = useUserStore()

const currentLocation = ref('')
const currentCoords = ref({ latitude: 0, longitude: 0 })

const services = [
  { type: 'buy', name: '代买', desc: '帮您购买物品', icon: '🛒', bgColor: '#E3F2FD' },
  { type: 'pickup', name: '代取件', desc: '帮您取送快递', icon: '📦', bgColor: '#FFF3E0' },
  { type: 'queue', name: '代排队', desc: '帮您排队办事', icon: '⏰', bgColor: '#E8F5E9' },
  { type: 'delivery', name: '同城配送', desc: '点对点极速配送', icon: '🚴', bgColor: '#FCE4EC' }
]

const promotions = ref([])

const getLocation = async () => {
  try {
    const location = await locationUtils.getCurrentLocation()
    currentCoords.value = {
      latitude: location.latitude,
      longitude: location.longitude
    }
    currentLocation.value = location.address || '当前位置已获取'
    uni.setStorageSync('userLocation', currentCoords.value)
  } catch (error) {
    console.error('获取位置失败', error)
    currentLocation.value = '北京市'
    currentCoords.value = {
      latitude: 39.9042,
      longitude: 116.4074
    }
    uni.setStorageSync('userLocation', currentCoords.value)
  }
}

const fetchCoupons = async () => {
  try {
    const res = await api.getCoupons()
    promotions.value = res
  } catch (error) {
    console.error('获取优惠券失败', error)
  }
}

const goToCreateOrder = (type) => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  uni.navigateTo({ url: `/pages/order/create?type=${type}` })
}

const goToOrders = () => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  uni.switchTab({ url: '/pages/order/list' })
}

const goToWallet = () => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  uni.navigateTo({ url: '/pages/user/wallet' })
}

const goToCoupons = () => {
  uni.navigateTo({ url: '/pages/user/coupons' })
}

const goToProfile = () => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  uni.switchTab({ url: '/pages/user/profile' })
}

onMounted(() => {
  getLocation()
  fetchCoupons()
})
</script>

<style lang="scss" scoped>
.index-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 120rpx;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 30rpx;
  background: #fff;

  .location-bar {
    display: flex;
    align-items: center;

    .location-icon {
      font-size: 32rpx;
      margin-right: 10rpx;
    }

    .location-text {
      font-size: 28rpx;
      color: #333;
    }
  }

  .user-info {
    .avatar {
      width: 70rpx;
      height: 70rpx;
      border-radius: 50%;
    }

    .avatar-placeholder {
      width: 70rpx;
      height: 70rpx;
      background: #f5f7fa;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;

      .avatar-icon {
        font-size: 36rpx;
      }
    }
  }
}

.banner {
  margin: 20rpx;
  border-radius: 24rpx;
  background: linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%);
  padding: 50rpx;
  color: #fff;

  .banner-content {
    .banner-title {
      display: block;
      font-size: 48rpx;
      font-weight: bold;
      margin-bottom: 16rpx;
    }

    .banner-subtitle {
      display: block;
      font-size: 28rpx;
      margin-bottom: 12rpx;
      opacity: 0.9;
    }

    .banner-desc {
      font-size: 26rpx;
      padding: 8rpx 20rpx;
      background: rgba(255, 255, 255, 0.2);
      border-radius: 30rpx;
    }
  }
}

.service-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20rpx;
  padding: 0 20rpx;

  .service-card {
    background: #fff;
    border-radius: 20rpx;
    padding: 40rpx 30rpx;
    text-align: center;

    .service-icon {
      width: 100rpx;
      height: 100rpx;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin: 0 auto 20rpx;
      font-size: 48rpx;
    }

    .service-name {
      display: block;
      font-size: 32rpx;
      font-weight: 500;
      color: #333;
      margin-bottom: 8rpx;
    }

    .service-desc {
      font-size: 24rpx;
      color: #999;
    }
  }
}

.quick-actions {
  display: flex;
  gap: 20rpx;
  padding: 20rpx;

  .action-card {
    flex: 1;
    background: #fff;
    border-radius: 20rpx;
    padding: 30rpx;
    display: flex;
    align-items: center;

    .action-icon {
      font-size: 48rpx;
      margin-right: 20rpx;
    }

    .action-info {
      .action-title {
        display: block;
        font-size: 30rpx;
        font-weight: 500;
        color: #333;
        margin-bottom: 8rpx;
      }

      .action-desc {
        font-size: 24rpx;
        color: #999;
      }
    }
  }
}

.promo-section {
  padding: 0 20rpx;

  .promo-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20rpx 0;

    .promo-title {
      font-size: 32rpx;
      font-weight: 500;
      color: #333;
    }

    .promo-more {
      font-size: 26rpx;
      color: #1E90FF;
    }
  }

  .promo-list {
    white-space: nowrap;
  }

  .promo-card {
    display: inline-block;
    width: 240rpx;
    background: #fff;
    border-radius: 16rpx;
    padding: 30rpx;
    margin-right: 20rpx;
    border: 2rpx solid #FF8C00;

    .promo-amount {
      display: block;
      font-size: 48rpx;
      font-weight: bold;
      color: #FF8C00;
    }

    .promo-name {
      display: block;
      font-size: 26rpx;
      color: #333;
      margin: 10rpx 0;
    }

    .promo-condition {
      font-size: 22rpx;
      color: #999;
    }
  }
}
</style>
