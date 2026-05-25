<template>
  <view class="register-container">
    <view class="form-card">
      <view class="form-title">
        <text class="title">用户注册</text>
        <text class="subtitle">注册账号即可享受同城配送服务</text>
      </view>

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
        <text class="label">昵称</text>
        <input
          v-model="form.nickname"
          class="input"
          placeholder="请输入昵称（选填）"
        />
      </view>

      <view class="form-item">
        <text class="label">密码</text>
        <input
          v-model="form.password"
          class="input"
          :password="!showPassword"
          placeholder="请设置6-20位密码"
        />
        <text class="toggle-password" @tap="showPassword = !showPassword">
          {{ showPassword ? '👁️' : '👁️‍🗨️' }}
        </text>
      </view>

      <view class="form-item">
        <text class="label">确认密码</text>
        <input
          v-model="form.confirmPassword"
          class="input"
          :password="!showConfirmPassword"
          placeholder="请再次输入密码"
        />
        <text class="toggle-password" @tap="showConfirmPassword = !showConfirmPassword">
          {{ showConfirmPassword ? '👁️' : '👁️‍🗨️' }}
        </text>
      </view>

      <button class="btn-primary register-btn" @tap="handleRegister" :loading="loading">
        注册
      </button>

      <view class="form-footer">
        <text>已有账号？</text>
        <text class="login-link" @tap="goToLogin">去登录</text>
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
  nickname: '',
  password: '',
  confirmPassword: ''
})

const showPassword = ref(false)
const showConfirmPassword = ref(false)
const loading = ref(false)

const handleRegister = async () => {
  if (!form.phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!/^1[3-9]\d{9}$/.test(form.phone)) {
    uni.showToast({ title: '手机号格式不正确', icon: 'none' })
    return
  }
  if (!form.password || form.password.length < 6) {
    uni.showToast({ title: '密码至少6位', icon: 'none' })
    return
  }
  if (form.password !== form.confirmPassword) {
    uni.showToast({ title: '两次密码不一致', icon: 'none' })
    return
  }

  loading.value = true
  try {
    await userStore.registerUser({
      phone: form.phone,
      nickname: form.nickname,
      password: form.password,
      role: 'user'
    })

    uni.showToast({ title: '注册成功，请登录', icon: 'success' })

    setTimeout(() => {
      uni.navigateBack()
    }, 1500)
  } catch (error) {
    console.error('注册失败', error)
  } finally {
    loading.value = false
  }
}

const goToLogin = () => {
  uni.navigateBack()
}
</script>

<style lang="scss" scoped>
.register-container {
  min-height: 100vh;
  background: linear-gradient(180deg, #1E90FF 0%, #00BFFF 30%, #f5f7fa 30%);
  padding: 40rpx 30rpx;
}

.form-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 50rpx 40rpx;
  box-shadow: 0 10rpx 40rpx rgba(0, 0, 0, 0.1);

  .form-title {
    text-align: center;
    margin-bottom: 50rpx;

    .title {
      display: block;
      font-size: 40rpx;
      font-weight: bold;
      color: #333;
      margin-bottom: 16rpx;
    }

    .subtitle {
      font-size: 26rpx;
      color: #999;
    }
  }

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

  .register-btn {
    width: 100%;
    height: 90rpx;
    font-size: 34rpx;
    margin-top: 20rpx;
  }

  .form-footer {
    text-align: center;
    margin-top: 30rpx;
    font-size: 28rpx;
    color: #666;

    .login-link {
      color: #1E90FF;
      margin-left: 10rpx;
    }
  }
}
</style>
