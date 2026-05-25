<template>
  <view class="address-list-container">
    <view class="address-list" v-if="addresses.length > 0">
      <view
        class="address-card"
        v-for="address in addresses"
        :key="address.id"
        @tap="selectAddress(address)"
      >
        <view class="address-content">
          <view class="address-header">
            <text class="address-name">{{ address.name }}</text>
            <text class="address-phone">{{ address.phone }}</text>
            <view class="default-tag" v-if="address.is_default">默认</view>
          </view>
          <text class="address-detail">
            {{ address.province }}{{ address.city }}{{ address.district }}{{ address.detail }}
          </text>
        </view>
        <view class="address-actions">
          <view class="action-btn" @tap.stop="editAddress(address)">
            <text>✏️</text>
          </view>
          <view class="action-btn" @tap.stop="deleteAddress(address)">
            <text>🗑️</text>
          </view>
        </view>
      </view>
    </view>

    <view class="empty-state" v-else>
      <text class="empty-icon">📍</text>
      <text class="empty-text">暂无收货地址</text>
    </view>

    <view class="bottom-bar safe-area-bottom">
      <button class="btn-primary add-btn" @tap="addAddress">
        + 添加新地址
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { api } from '@/common/utils/request.js'

const userStore = useUserStore()
const addresses = ref([])

const fetchAddresses = async () => {
  try {
    const res = await api.getAddresses()
    addresses.value = res
  } catch (error) {
    console.error('获取地址列表失败', error)
  }
}

const selectAddress = (address) => {
  const pages = getCurrentPages()
  const prevPage = pages[pages.length - 2]
  if (prevPage && prevPage.$vm) {
    prevPage.$vm.selectAddress(address)
  }
  uni.navigateBack()
}

const editAddress = (address) => {
  uni.navigateTo({
    url: `/pages/address/edit?id=${address.id}`
  })
}

const deleteAddress = (address) => {
  uni.showModal({
    title: '确认删除',
    content: '确定要删除该地址吗？',
    success: async (res) => {
      if (res.confirm) {
        try {
          await api.deleteAddress(address.id)
          uni.showToast({ title: '删除成功', icon: 'success' })
          fetchAddresses()
        } catch (error) {
          console.error('删除地址失败', error)
        }
      }
    }
  })
}

const addAddress = () => {
  uni.navigateTo({ url: '/pages/address/edit' })
}

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  fetchAddresses()
})
</script>

<style lang="scss" scoped>
.address-list-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 150rpx;
}

.address-list {
  padding: 20rpx;

  .address-card {
    background: #fff;
    border-radius: 20rpx;
    padding: 30rpx;
    margin-bottom: 20rpx;
    display: flex;
    align-items: flex-start;

    .address-content {
      flex: 1;

      .address-header {
        display: flex;
        align-items: center;
        margin-bottom: 16rpx;

        .address-name {
          font-size: 32rpx;
          font-weight: 500;
          color: #333;
          margin-right: 20rpx;
        }

        .address-phone {
          font-size: 28rpx;
          color: #666;
          margin-right: 20rpx;
        }

        .default-tag {
          background: #1E90FF;
          color: #fff;
          font-size: 20rpx;
          padding: 4rpx 12rpx;
          border-radius: 20rpx;
        }
      }

      .address-detail {
        font-size: 28rpx;
        color: #666;
        line-height: 1.5;
      }
    }

    .address-actions {
      display: flex;
      gap: 20rpx;

      .action-btn {
        width: 60rpx;
        height: 60rpx;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 28rpx;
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
    font-size: 100rpx;
    margin-bottom: 30rpx;
  }

  .empty-text {
    font-size: 28rpx;
    color: #999;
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

  .add-btn {
    width: 100%;
    height: 80rpx;
    font-size: 32rpx;
  }
}
</style>
