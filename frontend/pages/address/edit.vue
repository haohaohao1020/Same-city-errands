<template>
  <view class="address-edit-container">
    <view class="form-card">
      <view class="form-item">
        <text class="label">收货人</text>
        <input
          v-model="form.name"
          class="input"
          placeholder="请输入收货人姓名"
        />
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
        <text class="label">所在地区</text>
        <picker
          mode="region"
          :value="region"
          @change="onRegionChange"
        >
          <view class="picker-value">
            {{ form.province ? `${form.province} ${form.city} ${form.district}` : '请选择省市区' }}
          </view>
        </picker>
      </view>

      <view class="form-item">
        <text class="label">详细地址</text>
        <textarea
          v-model="form.detail"
          class="input textarea"
          placeholder="请输入详细地址，如街道、门牌号等"
          :maxlength="200"
        />
      </view>

      <view class="form-item">
        <text class="label">设为默认地址</text>
        <switch
          :checked="form.is_default"
          @change="onDefaultChange"
          color="#1E90FF"
        />
      </view>
    </view>

    <view class="bottom-bar safe-area-bottom">
      <button class="btn-primary save-btn" @tap="saveAddress" :loading="saving">
        保存地址
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { api } from '@/common/utils/request.js'

const userStore = useUserStore()

const addressId = ref(null)
const saving = ref(false)
const region = ref([])

const form = reactive({
  name: '',
  phone: '',
  province: '',
  city: '',
  district: '',
  detail: '',
  is_default: false,
  latitude: 39.9042,
  longitude: 116.4074
})

const onRegionChange = (e) => {
  region.value = e.detail.value
  form.province = e.detail.value[0]
  form.city = e.detail.value[1]
  form.district = e.detail.value[2]
}

const onDefaultChange = (e) => {
  form.is_default = e.detail.value
}

const saveAddress = async () => {
  if (!form.name) {
    uni.showToast({ title: '请输入收货人姓名', icon: 'none' })
    return
  }
  if (!form.phone) {
    uni.showToast({ title: '请输入手机号', icon: 'none' })
    return
  }
  if (!form.detail) {
    uni.showToast({ title: '请输入详细地址', icon: 'none' })
    return
  }

  saving.value = true
  try {
    if (addressId.value) {
      await api.updateAddress(addressId.value, form)
    } else {
      await api.createAddress(form)
    }
    uni.showToast({ title: '保存成功', icon: 'success' })
    setTimeout(() => {
      uni.navigateBack()
    }, 1000)
  } catch (error) {
    console.error('保存地址失败', error)
  } finally {
    saving.value = false
  }
}

const fetchAddressDetail = async () => {
  try {
    const res = await api.getAddresses()
    const address = res.find(a => a.id === addressId.value)
    if (address) {
      Object.assign(form, address)
      region.value = [address.province, address.city, address.district]
    }
  } catch (error) {
    console.error('获取地址详情失败', error)
  }
}

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }

  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  if (currentPage.options.id) {
    addressId.value = currentPage.options.id
    fetchAddressDetail()
  }
})
</script>

<style lang="scss" scoped>
.address-edit-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 150rpx;
}

.form-card {
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  padding: 10rpx 30rpx;

  .form-item {
    padding: 30rpx 0;
    border-bottom: 1rpx solid #f5f5f5;
    display: flex;
    align-items: center;
    flex-wrap: wrap;

    &:last-child {
      border-bottom: none;
    }

    .label {
      width: 160rpx;
      font-size: 28rpx;
      color: #666;
    }

    .input {
      flex: 1;
      font-size: 30rpx;
      color: #333;
    }

    .textarea {
      width: 100%;
      min-height: 150rpx;
      margin-top: 20rpx;
      padding: 20rpx;
      background: #f5f7fa;
      border-radius: 12rpx;
    }

    .picker-value {
      flex: 1;
      font-size: 30rpx;
      color: form.province ? '#333' : '#999';
    }
  }
}

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  padding: 20rpx 30rpx;
  box-shadow: 0 -2rpx 20rpx rgba(0, 0, 0, 0.1);

  .save-btn {
    width: 100%;
    height: 80rpx;
    font-size: 32rpx;
  }
}
</style>
