<template>
  <view class="login-container">
    <view class="login-header">
      <view class="logo">
        <text class="logo-icon">🚴</text>
      </view>
      <text class="app-name">同城跑腿</text>
      <text class="app-slogan">极速送达，随叫随到</text>
    </view>

    <view class="login-form">
      <view class="form-item">
        <text class="label">手机号</text>
        <input
          v-model="form.phone"
          class="input"
          type="number"
          placeholder="请输入手机号"
          maxlength="11"
        />
      </view>

      <view class="form-item">
        <text class="label">密码</text>
        <input
          v-model="form.password"
          class="input"
          :password="!showPassword"
          placeholder="请输入密码"
        />
        <text class="toggle-password" @tap="showPassword = !showPassword">
          {{ showPassword ? '👁️' : '👁️‍🗨️' }}
        </text>
      </view>

      <view class="role-tabs">
        <view
          class="role-tab"
          :class="{ active: form.role === 'user' }"
          @tap="form.role = 'user'"
        >
          用户端
        </view>
        <view
          class="role-tab"
          :class="{ active: form.role === 'rider' }"
          @tap="form.role = 'rider'"
        >
          骑手端
        </view>
      </view>

      <button class="btn-primary login-btn" @tap="handleLogin" :loading="loading">
        登录
      </button>

      <view class="login-footer">
        <text class="register-link" @tap="goToRegister">
          {{ form.role === 'user' ? '用户注册' : '骑手入驻' }}
        </text>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useUserStore } from '@/stores/user.js'

const userStore = useUserStore()

const form = reactive({
  phone: '',
  password: '',
  role: 'user'
})

const showPassword = ref(false)
const loading = ref(false)

const handleLogin = async () => {
  if (!form.phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!form.password) {
    uni.showToast({ title: '请输入密码', icon: 'none' })
    return
  }

  loading.value = true
  try {
    await userStore.login({
      phone: form.phone,
      password: form.password,
      role: form.role
    })

    uni.showToast({ title: '登录成功', icon: 'success' })

    setTimeout(() => {
      if (form.role === 'user') {
        uni.switchTab({ url: '/pages/index/index' })
      } else {
        uni.navigateTo({ url: '/pages/rider/home' })
      }
    }, 1000)
  } catch (error) {
    console.error('登录失败', error)
  } finally {
    loading.value = false
  }
}

const goToRegister = () => {
  if (form.role === 'user') {
    uni.navigateTo({ url: '/pages/register/register?type=user' })
  } else {
    uni.navigateTo({ url: '/pages/rider/register' })
  }
}
</script>

<style lang="scss" scoped>
.login-container {
  min-height: 100vh;
  background: linear-gradient(180deg, #1E90FF 0%, #00BFFF 50%, #ffffff 50%);
  padding: 60rpx 40rpx;
}

.login-header {
  text-align: center;
  padding: 60rpx 0;

  .logo {
    width: 160rpx;
    height: 160rpx;
    background: #fff;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 30rpx;
    box-shadow: 0 10rpx 30rpx rgba(0, 0, 0, 0.1);
  }

  .logo-icon {
    font-size: 80rpx;
  }

  .app-name {
    display: block;
    font-size: 48rpx;
    font-weight: bold;
    color: #fff;
    margin-bottom: 16rpx;
  }

  .app-slogan {
    font-size: 28rpx;
    color: rgba(255, 255, 255, 0.9);
  }
}

.login-form {
  background: #fff;
  border-radius: 24rpx;
  padding: 50rpx 40rpx;
  box-shadow: 0 10rpx 40rpx rgba(0, 0, 0, 0.1);

  .form-item {
    position: relative;
    margin-bottom: 30rpx;

    .label {
      display: block;
      font-size: 28rpx;
      color: #666;
      margin-bottom: 16rpx;
    }

    .input {
      width: 100%;
      height: 90rpx;
      background: #f5f7fa;
      border-radius: 16rpx;
      padding: 0 30rpx;
      font-size: 32rpx;
      box-sizing: border-box;
    }

    .toggle-password {
      position: absolute;
      right: 30rpx;
      bottom: 25rpx;
      font-size: 36rpx;
    }
  }

  .role-tabs {
    display: flex;
    background: #f5f7fa;
    border-radius: 50rpx;
    padding: 8rpx;
    margin-bottom: 40rpx;

    .role-tab {
      flex: 1;
      text-align: center;
      padding: 20rpx 0;
      font-size: 28rpx;
      color: #666;
      border-radius: 50rpx;
      transition: all 0.3s;

      &.active {
        background: linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%);
        color: #fff;
      }
    }
  }

  .login-btn {
    width: 100%;
    height: 90rpx;
    font-size: 34rpx;
  }

  .login-footer {
    text-align: center;
    margin-top: 30rpx;

    .register-link {
      color: #1E90FF;
      font-size: 28rpx;
    }
  }
}
</style>
