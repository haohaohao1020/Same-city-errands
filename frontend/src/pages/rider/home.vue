<template>
  <view class="rider-home-container">
    <view class="header-section">
      <view class="status-bar">
        <view class="online-status" :class="{ online: isOnline }">
          <view class="status-dot"></view>
          <text class="status-text">{{ isOnline ? '在线接单中' : '离线状态' }}</text>
        </view>
        <switch
          :checked="isOnline"
          @change="toggleOnline"
          color="#4CAF50"
        />
      </view>

      <view class="rider-info">
        <view class="rider-avatar">
          <text class="avatar-icon">🚴</text>
        </view>
        <view class="rider-detail">
          <text class="rider-name">{{ riderInfo?.nickname || '骑手' }}</text>
          <text class="rider-rating">⭐ {{ riderInfo?.rating || 5.0 }} · {{ riderInfo?.total_orders || 0 }}单</text>
        </view>
      </view>

      <view class="earnings-card">
        <view class="earnings-item">
          <text class="earnings-value">¥{{ todayEarnings }}</text>
          <text class="earnings-label">今日收入</text>
        </view>
        <view class="earnings-divider"></view>
        <view class="earnings-item">
          <text class="earnings-value">{{ todayOrders }}</text>
          <text class="earnings-label">今日订单</text>
        </view>
        <view class="earnings-divider"></view>
        <view class="earnings-item">
          <text class="earnings-value">¥{{ riderInfo?.balance || '0.00' }}</text>
          <text class="earnings-label">账户余额</text>
        </view>
      </view>
    </view>

    <view class="quick-actions">
      <view class="action-card" @tap="goToOrders">
        <text class="action-icon">📋</text>
        <text class="action-text">我的订单</text>
      </view>
      <view class="action-card" @tap="goToEarnings">
        <text class="action-icon">💰</text>
        <text class="action-text">收益明细</text>
      </view>
      <view class="action-card" @tap="goToProfile">
        <text class="action-icon">👤</text>
        <text class="action-text">个人中心</text>
      </view>
    </view>

    <view class="order-section">
      <view class="section-header">
        <text class="section-title">待抢订单</text>
        <text class="section-more" @tap="refreshOrders">刷新</text>
      </view>

      <view class="order-list" v-if="availableOrders.length > 0">
        <view
          class="order-card"
          v-for="order in availableOrders"
          :key="order.id"
        >
          <view class="order-header">
            <view class="order-type">
              <text class="type-icon">{{ getTypeIcon(order.order_type) }}</text>
              <text class="type-name">{{ getTypeName(order.order_type) }}</text>
            </view>
            <text class="order-price">¥{{ order.final_price }}</text>
          </view>

          <view class="order-address">
            <view class="address-line">
              <view class="address-tag pickup">取</view>
              <text class="address-text">{{ order.pickup_address }}</text>
            </view>
            <view class="address-arrow">⬇️</view>
            <view class="address-line">
              <view class="address-tag delivery">送</view>
              <text class="address-text">{{ order.delivery_address }}</text>
            </view>
          </view>

          <view class="order-info">
            <text class="info-item">📏 {{ order.distance.toFixed(1) }}km</text>
            <text class="info-item" v-if="order.item_weight > 0">⚖️ {{ order.item_weight }}kg</text>
          </view>

          <button class="btn-secondary grab-btn" @tap="grabOrder(order.id)" :loading="grabbingOrderId === order.id">
            立即抢单
          </button>
        </view>
      </view>

      <view class="empty-state" v-else>
        <text class="empty-icon">📦</text>
        <text class="empty-text">暂无可抢订单</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { useOrderStore } from '@/stores/order.js'
import { api } from '@/common/utils/request.js'

const userStore = useUserStore()
const orderStore = useOrderStore()

const riderInfo = computed(() => userStore.userInfo)
const isOnline = ref(false)
const availableOrders = ref([])
const grabbingOrderId = ref(null)
const todayEarnings = ref('0.00')
const todayOrders = ref(0)

const typeIconMap = {
  buy: '🛒',
  pickup: '📦',
  queue: '⏰',
  delivery: '🚴'
}

const typeNameMap = {
  buy: '代买',
  pickup: '代取件',
  queue: '代排队',
  delivery: '同城配送'
}

const getTypeIcon = (type) => typeIconMap[type] || '📦'
const getTypeName = (type) => typeNameMap[type] || '跑腿'

const toggleOnline = async (e) => {
  isOnline.value = e.detail.value
  try {
    await api.updateRiderStatus({ is_online: isOnline.value })
    uni.showToast({
      title: isOnline.value ? '已上线' : '已下线',
      icon: 'success'
    })
  } catch (error) {
    console.error('更新状态失败', error)
    isOnline.value = !isOnline.value
  }
}

const fetchAvailableOrders = async () => {
  try {
    const res = await orderStore.fetchAvailableOrders()
    availableOrders.value = res.orders || []
  } catch (error) {
    console.error('获取可抢订单失败', error)
  }
}

const refreshOrders = () => {
  fetchAvailableOrders()
}

const grabOrder = async (orderId) => {
  grabbingOrderId.value = orderId
  try {
    await orderStore.grabOrder(orderId)
    uni.showToast({ title: '抢单成功', icon: 'success' })
    fetchAvailableOrders()
    setTimeout(() => {
      uni.navigateTo({ url: `/pages/order/detail?id=${orderId}` })
    }, 1000)
  } catch (error) {
    console.error('抢单失败', error)
  } finally {
    grabbingOrderId.value = null
  }
}

const goToOrders = () => {
  uni.navigateTo({ url: '/pages/rider/orders' })
}

const goToEarnings = () => {
  uni.navigateTo({ url: '/pages/rider/earnings' })
}

const goToProfile = () => {
  uni.navigateTo({ url: '/pages/rider/profile' })
}

const fetchEarningsStats = async () => {
  try {
    const res = await api.getRiderEarningsStats()
    todayEarnings.value = res.today_earnings
    todayOrders.value = res.today_orders
  } catch (error) {
    console.error('获取收益统计失败', error)
  }
}

let refreshTimer = null

onMounted(() => {
  if (!userStore.isLoggedIn || userStore.userType !== 'rider') {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }

  if (riderInfo.value) {
    isOnline.value = riderInfo.value.is_online
  }

  fetchAvailableOrders()
  fetchEarningsStats()

  refreshTimer = setInterval(() => {
    if (isOnline.value) {
      fetchAvailableOrders()
    }
  }, 15000)
})

onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style lang="scss" scoped>
.rider-home-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 40rpx;
}

.header-section {
  background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
  padding: 40rpx 30rpx;
  color: #fff;

  .status-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 30rpx;

    .online-status {
      display: flex;
      align-items: center;

      .status-dot {
        width: 16rpx;
        height: 16rpx;
        border-radius: 50%;
        background: #999;
        margin-right: 12rpx;
      }

      &.online .status-dot {
        background: #4CAF50;
        box-shadow: 0 0 10rpx #4CAF50;
      }

      .status-text {
        font-size: 28rpx;
      }
    }
  }

  .rider-info {
    display: flex;
    align-items: center;
    margin-bottom: 30rpx;

    .rider-avatar {
      width: 120rpx;
      height: 120rpx;
      background: rgba(255, 255, 255, 0.3);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-right: 20rpx;

      .avatar-icon {
        font-size: 60rpx;
      }
    }

    .rider-detail {
      .rider-name {
        display: block;
        font-size: 36rpx;
        font-weight: 500;
        margin-bottom: 10rpx;
      }

      .rider-rating {
        font-size: 26rpx;
        opacity: 0.9;
      }
    }
  }

  .earnings-card {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 20rpx;
    padding: 30rpx;
    display: flex;
    align-items: center;

    .earnings-item {
      flex: 1;
      text-align: center;

      .earnings-value {
        display: block;
        font-size: 32rpx;
        font-weight: bold;
        margin-bottom: 8rpx;
      }

      .earnings-label {
        font-size: 22rpx;
        opacity: 0.9;
      }
    }

    .earnings-divider {
      width: 1rpx;
      height: 60rpx;
      background: rgba(255, 255, 255, 0.3);
    }
  }
}

.quick-actions {
  display: flex;
  gap: 20rpx;
  padding: 30rpx;
  margin-top: -30rpx;

  .action-card {
    flex: 1;
    background: #fff;
    border-radius: 20rpx;
    padding: 30rpx;
    text-align: center;

    .action-icon {
      display: block;
      font-size: 48rpx;
      margin-bottom: 10rpx;
    }

    .action-text {
      font-size: 26rpx;
      color: #333;
    }
  }
}

.order-section {
  padding: 0 30rpx;

  .section-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20rpx;

    .section-title {
      font-size: 32rpx;
      font-weight: 500;
      color: #333;
    }

    .section-more {
      font-size: 26rpx;
      color: #FF8C00;
    }
  }

  .order-list {
    .order-card {
      background: #fff;
      border-radius: 20rpx;
      padding: 30rpx;
      margin-bottom: 20rpx;

      .order-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 20rpx;

        .order-type {
          display: flex;
          align-items: center;

          .type-icon {
            font-size: 32rpx;
            margin-right: 10rpx;
          }

          .type-name {
            font-size: 28rpx;
            color: #333;
            font-weight: 500;
          }
        }

        .order-price {
          font-size: 36rpx;
          font-weight: bold;
          color: #FF6B6B;
        }
      }

      .order-address {
        background: #f5f7fa;
        border-radius: 12rpx;
        padding: 20rpx;

        .address-line {
          display: flex;
          align-items: flex-start;

          .address-tag {
            width: 36rpx;
            height: 36rpx;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20rpx;
            color: #fff;
            margin-right: 12rpx;
            flex-shrink: 0;

            &.pickup {
              background: #1E90FF;
            }

            &.delivery {
              background: #4CAF50;
            }
          }

          .address-text {
            flex: 1;
            font-size: 26rpx;
            color: #333;
            line-height: 1.4;
          }
        }

        .address-arrow {
          text-align: center;
          margin: 8rpx 0;
          margin-left: 18rpx;
          font-size: 20rpx;
          color: #999;
        }
      }

      .order-info {
        display: flex;
        gap: 30rpx;
        margin-top: 20rpx;

        .info-item {
          font-size: 24rpx;
          color: #999;
        }
      }

      .grab-btn {
        width: 100%;
        height: 70rpx;
        margin-top: 20rpx;
        font-size: 28rpx;
        background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
      }
    }
  }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 80rpx 0;

  .empty-icon {
    font-size: 80rpx;
    margin-bottom: 20rpx;
  }

  .empty-text {
    font-size: 28rpx;
    color: #999;
  }
}
</style>
