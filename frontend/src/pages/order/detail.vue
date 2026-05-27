<template>
  <view class="order-detail-container">
    <view class="status-header" :class="`status-bg-${order.status}`">
      <view class="status-icon">{{ getStatusIcon(order.status) }}</view>
      <text class="status-text">{{ getStatusName(order.status) }}</text>
      <text class="status-tip" v-if="order.status === 'pending'">等待骑手接单</text>
    </view>

    <view class="map-section" v-if="showMap">
      <view class="map-placeholder">
        <text class="map-icon">🗺️</text>
        <text class="map-text">地图追踪</text>
        <text class="map-hint" v-if="order.rider_id">骑手实时位置追踪</text>
      </view>
    </view>

    <view class="progress-timeline" v-if="['assigned', 'picked_up', 'delivering', 'completed'].includes(order.status)">
      <view class="timeline-item" :class="{ active: true, done: true }">
        <view class="timeline-dot"></view>
        <view class="timeline-content">
          <text class="timeline-title">订单创建</text>
          <text class="timeline-time">{{ formatTime(order.created_at) }}</text>
        </view>
      </view>
      <view class="timeline-line" v-if="['assigned', 'picked_up', 'delivering', 'completed'].includes(order.status)"></view>
      <view class="timeline-item" :class="{ active: ['assigned', 'picked_up', 'delivering', 'completed'].includes(order.status), done: ['assigned', 'picked_up', 'delivering', 'completed'].includes(order.status) }">
        <view class="timeline-dot"></view>
        <view class="timeline-content">
          <text class="timeline-title">骑手接单</text>
          <text class="timeline-time" v-if="order.status !== 'pending'">{{ formatTime(order.pickup_time || order.created_at) }}</text>
        </view>
      </view>
      <view class="timeline-line" v-if="['picked_up', 'delivering', 'completed'].includes(order.status)"></view>
      <view class="timeline-item" :class="{ active: ['picked_up', 'delivering', 'completed'].includes(order.status), done: ['picked_up', 'delivering', 'completed'].includes(order.status) }">
        <view class="timeline-dot"></view>
        <view class="timeline-content">
          <text class="timeline-title">已取件</text>
          <text class="timeline-time" v-if="order.pickup_time">{{ formatTime(order.pickup_time) }}</text>
        </view>
      </view>
      <view class="timeline-line" v-if="['delivering', 'completed'].includes(order.status)"></view>
      <view class="timeline-item" :class="{ active: ['delivering', 'completed'].includes(order.status), done: order.status === 'completed' }">
        <view class="timeline-dot"></view>
        <view class="timeline-content">
          <text class="timeline-title">配送中</text>
        </view>
      </view>
      <view class="timeline-line" v-if="order.status === 'completed'"></view>
      <view class="timeline-item" :class="{ active: order.status === 'completed', done: order.status === 'completed' }">
        <view class="timeline-dot"></view>
        <view class="timeline-content">
          <text class="timeline-title">已送达</text>
          <text class="timeline-time" v-if="order.completed_time">{{ formatTime(order.completed_time) }}</text>
        </view>
      </view>
    </view>

    <view class="address-section card">
      <view class="address-item">
        <view class="address-tag pickup">取</view>
        <view class="address-info">
          <text class="address-title">取件地址</text>
          <text class="address-detail">{{ order.pickup_address }}</text>
        </view>
      </view>
      <view class="address-divider"></view>
      <view class="address-item">
        <view class="address-tag delivery">送</view>
        <view class="address-info">
          <text class="address-title">送达地址</text>
          <text class="address-detail">{{ order.delivery_address }}</text>
        </view>
      </view>
    </view>

    <view class="info-section card">
      <view class="section-title">
        <text class="title">订单信息</text>
      </view>
      <view class="info-item">
        <text class="info-label">订单编号</text>
        <text class="info-value">{{ order.order_no }}</text>
      </view>
      <view class="info-item">
        <text class="info-label">服务类型</text>
        <text class="info-value">{{ getTypeName(order.order_type) }}</text>
      </view>
      <view class="info-item" v-if="order.item_name">
        <text class="info-label">物品名称</text>
        <text class="info-value">{{ order.item_name }}</text>
      </view>
      <view class="info-item" v-if="order.item_weight > 0">
        <text class="info-label">物品重量</text>
        <text class="info-value">{{ order.item_weight }}kg</text>
      </view>
      <view class="info-item">
        <text class="info-label">配送距离</text>
        <text class="info-value">{{ order.distance.toFixed(1) }}km</text>
      </view>
      <view class="info-item" v-if="order.remark">
        <text class="info-label">备注</text>
        <text class="info-value">{{ order.remark }}</text>
      </view>
    </view>

    <view class="price-section card">
      <view class="section-title">
        <text class="title">费用明细</text>
      </view>
      <view class="price-item">
        <text class="price-label">基础费</text>
        <text class="price-value">¥{{ order.base_price }}</text>
      </view>
      <view class="price-item">
        <text class="price-label">里程费</text>
        <text class="price-value">¥{{ order.distance_price }}</text>
      </view>
      <view class="price-item" v-if="order.weight_price > 0">
        <text class="price-label">重量费</text>
        <text class="price-value">¥{{ order.weight_price }}</text>
      </view>
      <view class="price-item" v-if="order.night_surcharge > 0">
        <text class="price-label">夜间溢价</text>
        <text class="price-value">¥{{ order.night_surcharge }}</text>
      </view>
      <view class="price-item" v-if="order.urgent_surcharge > 0">
        <text class="price-label">加急费</text>
        <text class="price-value">¥{{ order.urgent_surcharge }}</text>
      </view>
      <view class="price-item" v-if="order.coupon_discount > 0">
        <text class="price-label">优惠券</text>
        <text class="price-value discount">-¥{{ order.coupon_discount }}</text>
      </view>
      <view class="price-total">
        <text class="total-label">实付金额</text>
        <text class="total-value">¥{{ order.final_price }}</text>
      </view>
    </view>

    <view class="rider-section card" v-if="order.rider_id">
      <view class="section-title">
        <text class="title">骑手信息</text>
      </view>
      <view class="rider-info">
        <view class="rider-avatar">
          <text class="avatar-icon">🚴</text>
        </view>
        <view class="rider-detail">
          <text class="rider-name">骑手 {{ order.rider_id }}</text>
          <text class="rider-rating">⭐ {{ riderRating }}</text>
        </view>
        <view class="contact-btn" @tap="contactRider">
          <text>📞</text>
        </view>
      </view>
    </view>

    <view class="action-buttons" v-if="showActions">
      <button
        v-if="order.status === 'pending'"
        class="btn-outline"
        @tap="cancelOrder"
      >
        取消订单
      </button>
      <button
        v-if="order.status === 'completed'"
        class="btn-primary"
        @tap="showReviewPopup = true"
      >
        评价订单
      </button>
      <button
        v-if="order.status === 'assigned' && isRider"
        class="btn-primary"
        @tap="updateStatus('picked_up')"
      >
        确认取件
      </button>
      <button
        v-if="order.status === 'picked_up' && isRider"
        class="btn-primary"
        @tap="updateStatus('delivering')"
      >
        开始配送
      </button>
      <button
        v-if="order.status === 'delivering' && isRider"
        class="btn-primary"
        @tap="updateStatus('completed')"
      >
        确认送达
      </button>
    </view>

    <view class="review-popup" v-if="showReviewPopup">
      <view class="popup-mask" @tap="showReviewPopup = false"></view>
      <view class="popup-content">
        <view class="popup-title">评价订单</view>
        <view class="rating-section">
          <text
            v-for="i in 5"
            :key="i"
            class="star"
            :class="{ active: i <= reviewForm.rating }"
            @tap="reviewForm.rating = i"
          >
            ⭐
          </text>
        </view>
        <textarea
          v-model="reviewForm.content"
          class="review-input"
          placeholder="请输入评价内容（选填）"
          :maxlength="200"
        />
        <view class="popup-buttons">
          <button class="btn-outline" @tap="showReviewPopup = false">取消</button>
          <button class="btn-primary" @tap="submitReview" :loading="submitting">提交评价</button>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useOrderStore } from '@/stores/order.js'
import { useUserStore } from '@/stores/user.js'

const orderStore = useOrderStore()
const userStore = useUserStore()

const orderId = ref(null)
const order = ref({})
const showMap = ref(false)
const showReviewPopup = ref(false)
const submitting = ref(false)
const riderRating = ref(5.0)

const reviewForm = reactive({
  rating: 5,
  content: ''
})

const isRider = computed(() => userStore.userType === 'rider')
const showActions = computed(() => {
  const statuses = ['pending', 'assigned', 'picked_up', 'delivering', 'completed']
  return statuses.includes(order.value.status)
})

const statusIconMap = {
  pending: '⏳',
  assigned: '🚴',
  picked_up: '📦',
  delivering: '🚴',
  completed: '✅',
  cancelled: '❌'
}

const statusNameMap = {
  pending: '待接单',
  assigned: '已接单',
  picked_up: '已取件',
  delivering: '配送中',
  completed: '已完成',
  cancelled: '已取消'
}

const typeNameMap = {
  buy: '代买',
  pickup: '代取件',
  queue: '代排队',
  delivery: '同城配送'
}

const getStatusIcon = (status) => statusIconMap[status] || '📋'
const getStatusName = (status) => statusNameMap[status] || status
const getTypeName = (type) => typeNameMap[type] || '跑腿'

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

const fetchOrderDetail = async () => {
  try {
    const data = await orderStore.fetchOrderDetail(orderId.value)
    order.value = data
    showMap.value = ['assigned', 'picked_up', 'delivering'].includes(data.status)
  } catch (error) {
    console.error('获取订单详情失败', error)
  }
}

const cancelOrder = async () => {
  uni.showModal({
    title: '确认取消',
    content: '确定要取消该订单吗？',
    success: async (res) => {
      if (res.confirm) {
        try {
          await orderStore.updateOrderStatus(orderId.value, 'cancelled')
          uni.showToast({ title: '订单已取消', icon: 'success' })
          fetchOrderDetail()
        } catch (error) {
          console.error('取消订单失败', error)
        }
      }
    }
  })
}

const updateStatus = async (status) => {
  try {
    await orderStore.updateOrderStatus(orderId.value, status)
    uni.showToast({ title: '操作成功', icon: 'success' })
    fetchOrderDetail()
  } catch (error) {
    console.error('更新状态失败', error)
  }
}

const contactRider = () => {
  uni.showToast({ title: '联系骑手功能开发中', icon: 'none' })
}

const submitReview = async () => {
  submitting.value = true
  try {
    await orderStore.createReview(orderId.value, {
      rating: reviewForm.rating,
      content: reviewForm.content
    })
    uni.showToast({ title: '评价成功', icon: 'success' })
    showReviewPopup.value = false
  } catch (error) {
    console.error('提交评价失败', error)
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  orderId.value = currentPage.options.id
  fetchOrderDetail()
})
</script>

<style lang="scss" scoped>
.order-detail-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 200rpx;
}

.status-header {
  padding: 60rpx 30rpx;
  text-align: center;
  color: #fff;

  &.status-bg-pending {
    background: linear-gradient(135deg, #FF9800 0%, #FFB74D 100%);
  }

  &.status-bg-assigned, &.status-bg-picked_up, &.status-bg-delivering {
    background: linear-gradient(135deg, #2196F3 0%, #64B5F6 100%);
  }

  &.status-bg-completed {
    background: linear-gradient(135deg, #4CAF50 0%, #81C784 100%);
  }

  &.status-bg-cancelled {
    background: linear-gradient(135deg, #9E9E9E 0%, #BDBDBD 100%);
  }

  .status-icon {
    font-size: 80rpx;
    display: block;
    margin-bottom: 20rpx;
  }

  .status-text {
    font-size: 40rpx;
    font-weight: bold;
    display: block;
  }

  .status-tip {
    font-size: 26rpx;
    opacity: 0.9;
    margin-top: 10rpx;
    display: block;
  }
}

.map-section {
  height: 300rpx;
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  overflow: hidden;

  .map-placeholder {
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: #fff;

    .map-icon {
      font-size: 60rpx;
      margin-bottom: 16rpx;
    }

    .map-text {
      font-size: 32rpx;
      font-weight: 500;
    }

    .map-hint {
      font-size: 24rpx;
      opacity: 0.8;
      margin-top: 10rpx;
    }
  }
}

.progress-timeline {
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  padding: 30rpx;

  .timeline-item {
    display: flex;
    align-items: flex-start;
    position: relative;

    .timeline-dot {
      width: 20rpx;
      height: 20rpx;
      border-radius: 50%;
      background: #ddd;
      margin-right: 20rpx;
      margin-top: 6rpx;
      flex-shrink: 0;

      &.active, &.done {
        background: #1E90FF;
      }
    }

    .timeline-content {
      flex: 1;
      padding-bottom: 30rpx;

      .timeline-title {
        display: block;
        font-size: 28rpx;
        color: #333;
      }

      .timeline-time {
        font-size: 24rpx;
        color: #999;
        margin-top: 8rpx;
      }
    }

    &.active .timeline-title {
      color: #1E90FF;
      font-weight: 500;
    }
  }

  .timeline-line {
    width: 2rpx;
    height: 30rpx;
    background: #1E90FF;
    margin-left: 9rpx;
  }
}

.card {
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  padding: 30rpx;
}

.address-section {
  .address-item {
    display: flex;
    align-items: flex-start;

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
      flex-shrink: 0;

      &.pickup {
        background: #1E90FF;
      }

      &.delivery {
        background: #4CAF50;
      }
    }

    .address-info {
      flex: 1;

      .address-title {
        display: block;
        font-size: 26rpx;
        color: #999;
        margin-bottom: 8rpx;
      }

      .address-detail {
        font-size: 30rpx;
        color: #333;
        line-height: 1.4;
      }
    }
  }

  .address-divider {
    height: 1rpx;
    background: #f5f5f5;
    margin: 20rpx 0;
    margin-left: 64rpx;
  }
}

.section-title {
  margin-bottom: 30rpx;

  .title {
    font-size: 32rpx;
    font-weight: 500;
    color: #333;
  }
}

.info-item {
  display: flex;
  justify-content: space-between;
  padding: 16rpx 0;

  .info-label {
    font-size: 28rpx;
    color: #666;
  }

  .info-value {
    font-size: 28rpx;
    color: #333;
  }
}

.price-section {
  .price-item {
    display: flex;
    justify-content: space-between;
    padding: 12rpx 0;

    .price-label {
      font-size: 28rpx;
      color: #666;
    }

    .price-value {
      font-size: 28rpx;
      color: #333;

      &.discount {
        color: #4CAF50;
      }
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

.rider-section {
  .rider-info {
    display: flex;
    align-items: center;

    .rider-avatar {
      width: 100rpx;
      height: 100rpx;
      background: linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-right: 20rpx;

      .avatar-icon {
        font-size: 48rpx;
      }
    }

    .rider-detail {
      flex: 1;

      .rider-name {
        display: block;
        font-size: 30rpx;
        color: #333;
        margin-bottom: 8rpx;
      }

      .rider-rating {
        font-size: 26rpx;
        color: #FF9800;
      }
    }

    .contact-btn {
      width: 80rpx;
      height: 80rpx;
      background: #E3F2FD;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 36rpx;
    }
  }
}

.action-buttons {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  padding: 20rpx 30rpx;
  display: flex;
  gap: 20rpx;
  box-shadow: 0 -2rpx 20rpx rgba(0, 0, 0, 0.1);
  padding-bottom: calc(20rpx + constant(safe-area-inset-bottom));
  padding-bottom: calc(20rpx + env(safe-area-inset-bottom));

  .btn-primary, .btn-outline {
    flex: 1;
    height: 80rpx;
    font-size: 30rpx;
  }
}

.review-popup {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 999;
  display: flex;
  align-items: flex-end;

  .popup-mask {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.5);
  }

  .popup-content {
    position: relative;
    width: 100%;
    background: #fff;
    border-radius: 30rpx 30rpx 0 0;
    padding: 40rpx;
    padding-bottom: calc(40rpx + constant(safe-area-inset-bottom));
    padding-bottom: calc(40rpx + env(safe-area-inset-bottom));

    .popup-title {
      font-size: 36rpx;
      font-weight: 500;
      color: #333;
      text-align: center;
      margin-bottom: 40rpx;
    }

    .rating-section {
      display: flex;
      justify-content: center;
      gap: 20rpx;
      margin-bottom: 30rpx;

      .star {
        font-size: 60rpx;
        opacity: 0.3;

        &.active {
          opacity: 1;
        }
      }
    }

    .review-input {
      width: 100%;
      min-height: 200rpx;
      background: #f5f7fa;
      border-radius: 16rpx;
      padding: 20rpx;
      font-size: 28rpx;
      box-sizing: border-box;
      margin-bottom: 30rpx;
    }

    .popup-buttons {
      display: flex;
      gap: 20rpx;

      .btn-primary, .btn-outline {
        flex: 1;
        height: 80rpx;
        font-size: 30rpx;
      }
    }
  }
}
</style>
