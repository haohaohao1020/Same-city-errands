<template>
  <view class="rider-register-container">
    <view class="form-card">
      <view class="form-title">
        <text class="title">骑手入驻</text>
        <text class="subtitle">成为骑手，轻松赚钱</text>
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
        <text class="label">昵称</text>
        <input
          v-model="form.nickname"
          class="input"
          placeholder="请输入昵称（选填）"
        />
      </view>

      <view class="form-item">
        <text class="label">真实姓名</text>
        <input
          v-model="form.real_name"
          class="input"
          placeholder="请输入真实姓名"
        />
      </view>

      <view class="form-item">
        <text class="label">身份证号</text>
        <input
          v-model="form.id_card"
          class="input"
          placeholder="请输入身份证号"
        />
      </view>

      <view class="form-item">
        <text class="label">车辆类型</text>
        <picker :range="vehicleTypes" @change="onVehicleTypeChange">
          <view class="picker-value">
            {{ form.vehicle_type || '请选择车辆类型' }}
          </view>
        </picker>
      </view>

      <view class="form-item">
        <text class="label">车牌号</text>
        <input
          v-model="form.vehicle_number"
          class="input"
          placeholder="请输入车牌号（选填）"
        />
      </view>

      <view class="upload-section">
        <text class="label">身份证照片</text>
        <view class="upload-items">
          <view class="upload-item" @tap="uploadIdCard('front')">
            <image v-if="form.id_card_front" :src="form.id_card_front" class="upload-image" />
            <view v-else class="upload-placeholder">
              <text class="upload-icon">📷</text>
              <text class="upload-text">上传身份证正面</text>
            </view>
          </view>
          <view class="upload-item" @tap="uploadIdCard('back')">
            <image v-if="form.id_card_back" :src="form.id_card_back" class="upload-image" />
            <view v-else class="upload-placeholder">
              <text class="upload-icon">📷</text>
              <text class="upload-text">上传身份证背面</text>
            </view>
          </view>
        </view>
      </view>

      <view class="agreement">
        <checkbox :checked="agreed" @change="agreed = !agreed" color="#1E90FF" />
        <text class="agreement-text">
          我已阅读并同意
          <text class="link">《骑手服务协议》</text>
          和
          <text class="link">《隐私政策》</text>
        </text>
      </view>

      <button class="btn-primary submit-btn" @tap="handleRegister" :loading="loading">
        提交审核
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

const vehicleTypes = ['电动车', '摩托车', '自行车', '汽车']

const form = reactive({
  phone: '',
  password: '',
  nickname: '',
  real_name: '',
  id_card: '',
  id_card_front: '',
  id_card_back: '',
  vehicle_type: '',
  vehicle_number: ''
})

const showPassword = ref(false)
const agreed = ref(false)
const loading = ref(false)

const onVehicleTypeChange = (e) => {
  form.vehicle_type = vehicleTypes[e.detail.value]
}

const uploadIdCard = (type) => {
  uni.chooseImage({
    count: 1,
    success: (res) => {
      if (type === 'front') {
        form.id_card_front = res.tempFilePaths[0]
      } else {
        form.id_card_back = res.tempFilePaths[0]
      }
    }
  })
}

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
  if (!form.real_name) {
    uni.showToast({ title: '请输入真实姓名', icon: 'none' })
    return
  }
  if (!form.id_card) {
    uni.showToast({ title: '请输入身份证号', icon: 'none' })
    return
  }
  if (!form.id_card_front || !form.id_card_back) {
    uni.showToast({ title: '请上传身份证照片', icon: 'none' })
    return
  }
  if (!agreed.value) {
    uni.showToast({ title: '请同意服务协议', icon: 'none' })
    return
  }

  loading.value = true
  try {
    await userStore.registerRider(form)

    uni.showToast({ title: '提交成功，请等待审核', icon: 'success' })

    setTimeout(() => {
      uni.navigateTo({ url: '/pages/login/login?role=rider' })
    }, 2000)
  } catch (error) {
    console.error('注册失败', error)
  } finally {
    loading.value = false
  }
}

const goToLogin = () => {
  uni.navigateTo({ url: '/pages/login/login?role=rider' })
}
</script>

<style lang="scss" scoped>
.rider-register-container {
  min-height: 100vh;
  background: linear-gradient(180deg, #FF8C00 0%, #FFA500 30%, #f5f7fa 30%);
  padding: 40rpx 30rpx;
}

.form-card {
  background: #fff;
  border-radius: 24rpx;
  padding: 50rpx 40rpx;
  box-shadow: 0 10rpx 40rpx rgba(0, 0, 0, 0.1);

  .form-title {
    text-align: center;
    margin-bottom: 40rpx;

    .title {
      display: block;
      font-size: 40rpx;
      font-weight: bold;
      color: #333;
      margin-bottom: 10rpx;
    }

    .subtitle {
      font-size: 26rpx;
      color: #999;
    }
  }

  .form-item {
    position: relative;
    margin-bottom: 25rpx;

    .label {
      display: block;
      font-size: 26rpx;
      color: #666;
      margin-bottom: 12rpx;
    }

    .input {
      width: 100%;
      height: 80rpx;
      background: #f5f7fa;
      border-radius: 12rpx;
      padding: 0 20rpx;
      font-size: 28rpx;
      box-sizing: border-box;
    }

    .picker-value {
      background: #f5f7fa;
      border-radius: 12rpx;
      padding: 20rpx;
      font-size: 28rpx;
      color: #333;
    }

    .toggle-password {
      position: absolute;
      right: 20rpx;
      bottom: 20rpx;
      font-size: 32rpx;
    }
  }

  .upload-section {
    margin-bottom: 25rpx;

    .label {
      display: block;
      font-size: 26rpx;
      color: #666;
      margin-bottom: 15rpx;
    }

    .upload-items {
      display: flex;
      gap: 20rpx;

      .upload-item {
        flex: 1;
        height: 200rpx;
        background: #f5f7fa;
        border-radius: 12rpx;
        overflow: hidden;

        .upload-image {
          width: 100%;
          height: 100%;
        }

        .upload-placeholder {
          height: 100%;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;

          .upload-icon {
            font-size: 48rpx;
            margin-bottom: 10rpx;
          }

          .upload-text {
            font-size: 22rpx;
            color: #999;
          }
        }
      }
    }
  }

  .agreement {
    display: flex;
    align-items: flex-start;
    margin-bottom: 30rpx;

    .agreement-text {
      flex: 1;
      font-size: 24rpx;
      color: #666;
      line-height: 1.5;
      margin-left: 10rpx;

      .link {
        color: #1E90FF;
      }
    }
  }

  .submit-btn {
    width: 100%;
    height: 80rpx;
    font-size: 32rpx;
    background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
  }

  .form-footer {
    text-align: center;
    margin-top: 25rpx;
    font-size: 26rpx;
    color: #666;

    .login-link {
      color: #FF8C00;
      margin-left: 10rpx;
    }
  }
}
</style>
