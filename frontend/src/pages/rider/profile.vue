<template>
  <view class="rider-profile-container">
    <view class="header-section">
      <view class="rider-avatar">
        <text class="avatar-icon">🚴</text>
      </view>
      <view class="rider-info">
        <text class="rider-name">{{ riderInfo?.nickname || '骑手' }}</text>
        <text class="rider-phone">{{ riderInfo?.phone || '' }}</text>
        <view class="rider-status" :class="riderInfo?.status">
          {{ getStatusName(riderInfo?.status) }}
        </view>
      </view>
    </view>

    <view class="stats-section">
      <view class="stat-item">
        <text class="stat-value">{{ riderInfo?.total_orders || 0 }}</text>
        <text class="stat-label">完成订单</text>
      </view>
      <view class="stat-divider"></view>
      <view class="stat-item">
        <text class="stat-value">⭐ {{ riderInfo?.rating || 5.0 }}</text>
        <text class="stat-label">服务评分</text>
      </view>
      <view class="stat-divider"></view>
      <view class="stat-item">
        <text class="stat-value">¥{{ riderInfo?.balance || '0.00' }}</text>
        <text class="stat-label">账户余额</text>
      </view>
    </view>

    <view class="menu-section">
      <view class="menu-item" @tap="goToPage('/pages/rider/orders')">
        <text class="menu-icon">📋</text>
        <text class="menu-text">我的订单</text>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="goToPage('/pages/rider/earnings')">
        <text class="menu-icon">💰</text>
        <text class="menu-text">收益明细</text>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="goToPage('/pages/rider/home')">
        <text class="menu-icon">🏠</text>
        <text class="menu-text">返回首页</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <view class="menu-section">
      <view class="menu-item" @tap="showReviews">
        <text class="menu-icon">⭐</text>
        <text class="menu-text">用户评价</text>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="showAbout">
        <text class="menu-icon">ℹ️</text>
        <text class="menu-text">关于我们</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <view class="logout-section">
      <button class="btn-outline logout-btn" @tap="handleLogout">
        退出登录
      </button>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { api } from '@/common/utils/request.js'

const userStore = useUserStore()

const riderInfo = computed(() => userStore.userInfo)

const getStatusName = (status) => {
  const statusMap = {
    pending: '待审核',
    approved: '已通过',
    rejected: '已拒绝',
    online: '在线',
    offline: '离线'
  }
  return statusMap[status] || status
}

const goToPage = (url) => {
  uni.navigateTo({ url })
}

const showReviews = async () => {
  try {
    const res = await api.getRiderReviews()
    if (res.reviews && res.reviews.length > 0) {
      const reviewText = res.reviews.slice(0, 5).map(r =>
        `⭐ ${'⭐'.repeat(r.rating - 1)}\n${r.content || '用户未填写评价'}\n`
      ).join('\n')
      uni.showModal({
        title: '用户评价',
        content: reviewText,
        showCancel: false
      })
    } else {
      uni.showToast({ title: '暂无评价', icon: 'none' })
    }
  } catch (error) {
    console.error('获取评价失败', error)
  }
}

const showAbout = () => {
  uni.showModal({
    title: '关于我们',
    content: '同城跑腿骑手端 v1.0.0\n专业的同城配送服务平台',
    showCancel: false
  })
}

const handleLogout = () => {
  uni.showModal({
    title: '确认退出',
    content: '确定要退出登录吗？',
    success: (res) => {
      if (res.confirm) {
        userStore.logout()
        uni.reLaunch({ url: '/pages/login/login' })
      }
    }
  })
}

onMounted(() => {
  if (!userStore.isLoggedIn || userStore.userType !== 'rider') {
    uni.navigateTo({ url: '/pages/login/login' })
  }
})
</script>

<style lang="scss" scoped>
.rider-profile-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 120rpx;
}

.header-section {
  background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
  padding: 60rpx 30rpx;
  display: flex;
  align-items: center;

  .rider-avatar {
    width: 140rpx;
    height: 140rpx;
    background: rgba(255, 255, 255, 0.3);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-right: 30rpx;
    border: 4rpx solid #fff;

    .avatar-icon {
      font-size: 60rpx;
    }
  }

  .rider-info {
    flex: 1;
    color: #fff;

    .rider-name {
      display: block;
      font-size: 36rpx;
      font-weight: 500;
      margin-bottom: 10rpx;
    }

    .rider-phone {
      display: block;
      font-size: 26rpx;
      opacity: 0.9;
      margin-bottom: 10rpx;
    }

    .rider-status {
      display: inline-block;
      font-size: 22rpx;
      padding: 6rpx 16rpx;
      border-radius: 20rpx;
      background: rgba(255, 255, 255, 0.3);

      &.pending {
        background: #FF9800;
      }

      &.approved, &.online {
        background: #4CAF50;
      }

      &.rejected {
        background: #F44336;
      }

      &.offline {
        background: #9E9E9E;
      }
    }
  }
}

.stats-section {
  background: #fff;
  margin: -40rpx 30rpx 20rpx;
  border-radius: 20rpx;
  padding: 40rpx;
  display: flex;
  align-items: center;
  box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.1);

  .stat-item {
    flex: 1;
    text-align: center;

    .stat-value {
      display: block;
      font-size: 36rpx;
      font-weight: bold;
      color: #FF8C00;
      margin-bottom: 10rpx;
    }

    .stat-label {
      font-size: 24rpx;
      color: #999;
    }
  }

  .stat-divider {
    width: 1rpx;
    height: 60rpx;
    background: #e0e0e0;
  }
}

.menu-section {
  background: #fff;
  margin: 20rpx 30rpx;
  border-radius: 20rpx;
  overflow: hidden;

  .menu-item {
    display: flex;
    align-items: center;
    padding: 30rpx;
    border-bottom: 1rpx solid #f5f5f5;

    &:last-child {
      border-bottom: none;
    }

    .menu-icon {
      font-size: 36rpx;
      margin-right: 20rpx;
    }

    .menu-text {
      flex: 1;
      font-size: 30rpx;
      color: #333;
    }

    .menu-arrow {
      font-size: 36rpx;
      color: #ccc;
    }
  }
}

.logout-section {
  padding: 40rpx 30rpx;

  .logout-btn {
    width: 100%;
    height: 80rpx;
    border-color: #FF6B6B;
    color: #FF6B6B;
    font-size: 30rpx;
  }
}
</style>
