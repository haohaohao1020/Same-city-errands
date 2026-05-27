<template>
  <view class="profile-container">
    <view class="header-section">
      <view class="user-avatar">
        <image
          v-if="userStore.userInfo?.avatar"
          :src="userStore.userInfo.avatar"
          class="avatar-image"
        />
        <view v-else class="avatar-placeholder">
          <text class="avatar-icon">👤</text>
        </view>
      </view>
      <view class="user-info">
        <text class="user-name">{{ userStore.userInfo?.nickname || '用户' }}</text>
        <text class="user-phone">{{ userStore.userInfo?.phone || '' }}</text>
      </view>
      <view class="edit-btn" @tap="editProfile">
        <text>✏️</text>
      </view>
    </view>

    <view class="stats-section">
      <view class="stat-item">
        <text class="stat-value">{{ userStore.userInfo?.total_orders || 0 }}</text>
        <text class="stat-label">订单数</text>
      </view>
      <view class="stat-divider"></view>
      <view class="stat-item">
        <text class="stat-value">¥{{ userStore.userInfo?.balance || '0.00' }}</text>
        <text class="stat-label">余额</text>
      </view>
      <view class="stat-divider"></view>
      <view class="stat-item">
        <text class="stat-value">⭐ {{ userStore.userInfo?.rating || 5.0 }}</text>
        <text class="stat-label">评分</text>
      </view>
    </view>

    <view class="menu-section">
      <view class="menu-item" @tap="goToPage('/pages/order/list')">
        <text class="menu-icon">📋</text>
        <text class="menu-text">我的订单</text>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="goToPage('/pages/address/list')">
        <text class="menu-icon">📍</text>
        <text class="menu-text">收货地址</text>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="goToPage('/pages/user/wallet')">
        <text class="menu-icon">💰</text>
        <text class="menu-text">我的钱包</text>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="goToPage('/pages/user/coupons')">
        <text class="menu-icon">🎫</text>
        <text class="menu-text">优惠券</text>
        <view class="menu-badge">3</view>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="goToRiderRegister">
        <text class="menu-icon">🚴</text>
        <text class="menu-text">骑手入驻</text>
        <text class="menu-arrow">›</text>
      </view>
    </view>

    <view class="menu-section">
      <view class="menu-item" @tap="showAbout">
        <text class="menu-icon">ℹ️</text>
        <text class="menu-text">关于我们</text>
        <text class="menu-arrow">›</text>
      </view>

      <view class="menu-item" @tap="showSettings">
        <text class="menu-icon">⚙️</text>
        <text class="menu-text">设置</text>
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
import { onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'

const userStore = useUserStore()

const goToPage = (url) => {
  uni.navigateTo({ url })
}

const goToRiderRegister = () => {
  uni.navigateTo({ url: '/pages/rider/register' })
}

const editProfile = () => {
  uni.showToast({ title: '编辑功能开发中', icon: 'none' })
}

const showAbout = () => {
  uni.showModal({
    title: '关于我们',
    content: '同城跑腿 v1.0.0\n专业的同城配送服务平台',
    showCancel: false
  })
}

const showSettings = () => {
  uni.showToast({ title: '设置功能开发中', icon: 'none' })
}

const handleLogout = () => {
  uni.showModal({
    title: '确认退出',
    content: '确定要退出登录吗？',
    success: (res) => {
      if (res.confirm) {
        userStore.logout()
        uni.navigateTo({ url: '/pages/login/login' })
      }
    }
  })
}

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
  }
})
</script>

<style lang="scss" scoped>
.profile-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 120rpx;
}

.header-section {
  background: linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%);
  padding: 60rpx 30rpx;
  display: flex;
  align-items: center;

  .user-avatar {
    width: 140rpx;
    height: 140rpx;
    margin-right: 30rpx;

    .avatar-image {
      width: 100%;
      height: 100%;
      border-radius: 50%;
      border: 4rpx solid #fff;
    }

    .avatar-placeholder {
      width: 100%;
      height: 100%;
      background: rgba(255, 255, 255, 0.3);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      border: 4rpx solid #fff;

      .avatar-icon {
        font-size: 60rpx;
      }
    }
  }

  .user-info {
    flex: 1;

    .user-name {
      display: block;
      font-size: 36rpx;
      font-weight: 500;
      color: #fff;
      margin-bottom: 10rpx;
    }

    .user-phone {
      font-size: 26rpx;
      color: rgba(255, 255, 255, 0.8);
    }
  }

  .edit-btn {
    width: 60rpx;
    height: 60rpx;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 30rpx;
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
      color: #1E90FF;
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

    .menu-badge {
      background: #FF6B6B;
      color: #fff;
      font-size: 20rpx;
      padding: 4rpx 12rpx;
      border-radius: 20rpx;
      margin-right: 10rpx;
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
