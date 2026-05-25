<template>
  <view class="coupons-container">
    <view class="tabs">
      <view
        class="tab-item"
        :class="{ active: currentTab === 'available' }"
        @tap="currentTab = 'available'"
      >
        可使用
      </view>
      <view
        class="tab-item"
        :class="{ active: currentTab === 'used' }"
        @tap="currentTab = 'used'"
      >
        已使用
      </view>
    </view>

    <view class="coupon-list" v-if="myCoupons.length > 0">
      <view
        class="coupon-card"
        v-for="coupon in myCoupons"
        :key="coupon.id"
        :class="{ disabled: coupon.is_used }"
      >
        <view class="coupon-left">
          <text class="coupon-amount">¥{{ coupon.coupon.value }}</text>
          <text class="coupon-condition">满{{ coupon.coupon.min_order_amount }}可用</text>
        </view>
        <view class="coupon-divider"></view>
        <view class="coupon-right">
          <text class="coupon-name">{{ coupon.coupon.name }}</text>
          <text class="coupon-date" v-if="coupon.coupon.end_date">
            {{ formatDate(coupon.coupon.end_date) }}前有效
          </text>
          <view class="coupon-status" v-if="coupon.is_used">已使用</view>
        </view>
      </view>
    </view>

    <view class="empty-state" v-else>
      <text class="empty-icon">🎫</text>
      <text class="empty-text">暂无优惠券</text>
      <button class="btn-primary" @tap="fetchAvailableCoupons">去领券</button>
    </view>

    <view class="available-section" v-if="availableCoupons.length > 0">
      <view class="section-header">
        <text class="section-title">可领取优惠券</text>
      </view>

      <view class="coupon-list">
        <view
          class="coupon-card available"
          v-for="coupon in availableCoupons"
          :key="coupon.id"
        >
          <view class="coupon-left">
            <text class="coupon-amount">¥{{ coupon.value }}</text>
            <text class="coupon-condition">满{{ coupon.min_order_amount }}可用</text>
          </view>
          <view class="coupon-divider"></view>
          <view class="coupon-right">
            <text class="coupon-name">{{ coupon.name }}</text>
            <button class="btn-secondary claim-btn" @tap="claimCoupon(coupon.id)">
              领取
            </button>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { api } from '@/common/utils/request.js'

const userStore = useUserStore()

const currentTab = ref('available')
const myCoupons = ref([])
const availableCoupons = ref([])

const formatDate = (date) => {
  if (!date) return ''
  const d = new Date(date)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

const fetchMyCoupons = async () => {
  try {
    const res = await api.getMyCoupons()
    if (currentTab.value === 'available') {
      myCoupons.value = res.filter(c => !c.is_used)
    } else {
      myCoupons.value = res.filter(c => c.is_used)
    }
  } catch (error) {
    console.error('获取我的优惠券失败', error)
  }
}

const fetchAvailableCoupons = async () => {
  try {
    const res = await api.getCoupons()
    availableCoupons.value = res
  } catch (error) {
    console.error('获取可领取优惠券失败', error)
  }
}

const claimCoupon = async (couponId) => {
  try {
    await api.claimCoupon(couponId)
    uni.showToast({ title: '领取成功', icon: 'success' })
    fetchAvailableCoupons()
    fetchMyCoupons()
  } catch (error) {
    console.error('领取优惠券失败', error)
  }
}

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  fetchMyCoupons()
  fetchAvailableCoupons()
})
</script>

<style lang="scss" scoped>
.coupons-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 40rpx;
}

.tabs {
  display: flex;
  background: #fff;
  padding: 20rpx 0;

  .tab-item {
    flex: 1;
    text-align: center;
    padding: 20rpx 0;
    font-size: 30rpx;
    color: #666;
    position: relative;

    &.active {
      color: #1E90FF;
      font-weight: 500;

      &::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: 50%;
        transform: translateX(-50%);
        width: 40rpx;
        height: 4rpx;
        background: #1E90FF;
        border-radius: 2rpx;
      }
    }
  }
}

.coupon-list {
  padding: 20rpx;

  .coupon-card {
    display: flex;
    background: #fff;
    border-radius: 16rpx;
    margin-bottom: 20rpx;
    overflow: hidden;
    box-shadow: 0 2rpx 10rpx rgba(0, 0, 0, 0.05);

    &.disabled {
      opacity: 0.6;
    }

    &.available {
      border: 2rpx dashed #FF8C00;
    }

    .coupon-left {
      width: 200rpx;
      background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
      padding: 30rpx;
      text-align: center;
      color: #fff;
      display: flex;
      flex-direction: column;
      justify-content: center;

      .coupon-amount {
        font-size: 48rpx;
        font-weight: bold;
        margin-bottom: 10rpx;
      }

      .coupon-condition {
        font-size: 20rpx;
        opacity: 0.9;
      }
    }

    .coupon-divider {
      width: 2rpx;
      background: repeating-linear-gradient(
        to bottom,
        #e0e0e0 0,
        #e0e0e0 10rpx,
        transparent 10rpx,
        transparent 20rpx
      );
    }

    .coupon-right {
      flex: 1;
      padding: 30rpx;
      display: flex;
      flex-direction: column;
      justify-content: center;

      .coupon-name {
        font-size: 30rpx;
        color: #333;
        font-weight: 500;
        margin-bottom: 10rpx;
      }

      .coupon-date {
        font-size: 24rpx;
        color: #999;
        margin-bottom: 10rpx;
      }

      .coupon-status {
        font-size: 24rpx;
        color: #999;
      }

      .claim-btn {
        width: 120rpx;
        height: 50rpx;
        font-size: 24rpx;
        margin-top: 10rpx;
      }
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
    margin-bottom: 40rpx;
  }

  .btn-primary {
    width: 300rpx;
  }
}

.available-section {
  padding: 0 20rpx;

  .section-header {
    margin-bottom: 20rpx;

    .section-title {
      font-size: 32rpx;
      font-weight: 500;
      color: #333;
    }
  }
}
</style>
