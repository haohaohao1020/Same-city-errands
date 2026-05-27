<template>
  <view class="rider-orders-container">
    <view class="status-tabs">
      <view
        class="tab-item"
        :class="{ active: currentStatus === '' }"
        @tap="changeStatus('')"
      >
        全部
      </view>
      <view
        class="tab-item"
        :class="{ active: currentStatus === 'active' }"
        @tap="changeStatus('active')"
      >
        进行中
      </view>
      <view
        class="tab-item"
        :class="{ active: currentStatus === 'completed' }"
        @tap="changeStatus('completed')"
      >
        已完成
      </view>
    </view>

    <view class="order-list" v-if="orders.length > 0">
      <view
        class="order-card"
        v-for="order in orders"
        :key="order.id"
        @tap="goToDetail(order.id)"
      >
        <view class="order-header">
          <view class="order-type">
            <text class="type-icon">{{ getTypeIcon(order.order_type) }}</text>
            <text class="type-name">{{ getTypeName(order.order_type) }}</text>
          </view>
          <view class="order-status" :class="`status-${order.status}`">
            {{ getStatusName(order.status) }}
          </view>
        </view>

        <view class="order-address">
          <view class="address-item">
            <view class="address-tag pickup">取</view>
            <text class="address-text">{{ order.pickup_address }}</text>
          </view>
          <view class="address-arrow">⬇️</view>
          <view class="address-item">
            <view class="address-tag delivery">送</view>
            <text class="address-text">{{ order.delivery_address }}</text>
          </view>
        </view>

        <view class="order-footer">
          <text class="order-price">¥{{ order.final_price }}</text>
          <text class="order-time">{{ formatTime(order.created_at) }}</text>
        </view>

        <view class="order-actions" v-if="['assigned', 'picked_up', 'delivering'].includes(order.status)">
          <button
            v-if="order.status === 'assigned'"
            class="btn-primary action-btn"
            @tap.stop="updateOrderStatus(order.id, 'picked_up')"
          >
            确认取件
          </button>
          <button
            v-if="order.status === 'picked_up'"
            class="btn-primary action-btn"
            @tap.stop="updateOrderStatus(order.id, 'delivering')"
          >
            开始配送
          </button>
          <button
            v-if="order.status === 'delivering'"
            class="btn-primary action-btn"
            @tap.stop="updateOrderStatus(order.id, 'completed')"
          >
            确认送达
          </button>
        </view>
      </view>
    </view>

    <view class="empty-state" v-else>
      <text class="empty-icon">📋</text>
      <text class="empty-text">暂无订单</text>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useOrderStore } from '@/stores/order.js'
import { useUserStore } from '@/stores/user.js'

const orderStore = useOrderStore()
const userStore = useUserStore()

const currentStatus = ref('')
const orders = ref([])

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

const statusNameMap = {
  pending: '待接单',
  assigned: '已接单',
  picked_up: '已取件',
  delivering: '配送中',
  completed: '已完成',
  cancelled: '已取消'
}

const getTypeIcon = (type) => typeIconMap[type] || '📦'
const getTypeName = (type) => typeNameMap[type] || '跑腿'
const getStatusName = (status) => statusNameMap[status] || status

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return `${date.getMonth() + 1}-${date.getDate()} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

const changeStatus = (status) => {
  currentStatus.value = status
  fetchOrders()
}

const fetchOrders = async () => {
  try {
    const res = await orderStore.fetchOrders({})
    let orderList = res.orders

    if (currentStatus.value === 'active') {
      orderList = orderList.filter(o =>
        ['assigned', 'picked_up', 'delivering'].includes(o.status)
      )
    } else if (currentStatus.value === 'completed') {
      orderList = orderList.filter(o => o.status === 'completed')
    }

    orders.value = orderList
  } catch (error) {
    console.error('获取订单列表失败', error)
  }
}

const goToDetail = (orderId) => {
  uni.navigateTo({ url: `/pages/order/detail?id=${orderId}` })
}

const updateOrderStatus = async (orderId, status) => {
  try {
    await orderStore.updateOrderStatus(orderId, status)
    uni.showToast({ title: '操作成功', icon: 'success' })
    fetchOrders()
  } catch (error) {
    console.error('更新状态失败', error)
  }
}

onMounted(() => {
  if (!userStore.isLoggedIn || userStore.userType !== 'rider') {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  fetchOrders()
})
</script>

<style lang="scss" scoped>
.rider-orders-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.status-tabs {
  display: flex;
  background: #fff;
  padding: 20rpx 0;
  position: sticky;
  top: 0;
  z-index: 10;

  .tab-item {
    flex: 1;
    text-align: center;
    padding: 20rpx 0;
    font-size: 28rpx;
    color: #666;
    position: relative;

    &.active {
      color: #FF8C00;
      font-weight: 500;

      &::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 40rpx;
        height: 4rpx;
        background: #FF8C00;
        border-radius: 2rpx;
      }
    }
  }
}

.order-list {
  padding: 20rpx;
}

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

    .order-status {
      font-size: 24rpx;
      padding: 8rpx 16rpx;
      border-radius: 20rpx;

      &.status-pending {
        background: #FFF3E0;
        color: #FF9800;
      }

      &.status-assigned, &.status-picked_up, &.status-delivering {
        background: #E3F2FD;
        color: #2196F3;
      }

      &.status-completed {
        background: #E8F5E9;
        color: #4CAF50;
      }

      &.status-cancelled {
        background: #FFEBEE;
        color: #F44336;
      }
    }
  }

  .order-address {
    background: #f5f7fa;
    border-radius: 12rpx;
    padding: 20rpx;

    .address-item {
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

  .order-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-top: 20rpx;
    padding-top: 20rpx;
    border-top: 1rpx solid #f5f5f5;

    .order-price {
      font-size: 32rpx;
      font-weight: bold;
      color: #FF6B6B;
    }

    .order-time {
      font-size: 24rpx;
      color: #999;
    }
  }

  .order-actions {
    display: flex;
    gap: 20rpx;
    margin-top: 20rpx;

    .action-btn {
      flex: 1;
      height: 70rpx;
      font-size: 28rpx;
      background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
    }
  }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 150rpx 0;

  .empty-icon {
    font-size: 120rpx;
    margin-bottom: 30rpx;
  }

  .empty-text {
    font-size: 28rpx;
    color: #999;
  }
}
</style>
