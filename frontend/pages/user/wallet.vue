<template>
  <view class="wallet-container">
    <view class="balance-section">
      <text class="balance-label">账户余额</text>
      <text class="balance-amount">¥{{ userStore.userInfo?.balance || '0.00' }}</text>
      <view class="balance-actions">
        <button class="btn-primary" @tap="showRecharge = true">充值</button>
        <button class="btn-outline" @tap="withdraw">提现</button>
      </view>
    </view>

    <view class="records-section">
      <view class="section-header">
        <text class="section-title">交易记录</text>
      </view>

      <view class="records-list" v-if="records.length > 0">
        <view class="record-item" v-for="record in records" :key="record.id">
          <view class="record-icon" :class="record.type">
            {{ getTypeIcon(record.type) }}
          </view>
          <view class="record-info">
            <text class="record-desc">{{ record.description }}</text>
            <text class="record-time">{{ formatTime(record.created_at) }}</text>
          </view>
          <text class="record-amount" :class="{ income: record.type === 'recharge' }">
            {{ record.type === 'recharge' ? '+' : '-' }}¥{{ record.amount }}
          </text>
        </view>
      </view>

      <view class="empty-state" v-else>
        <text class="empty-icon">💰</text>
        <text class="empty-text">暂无交易记录</text>
      </view>
    </view>

    <view class="recharge-popup" v-if="showRecharge">
      <view class="popup-mask" @tap="showRecharge = false"></view>
      <view class="popup-content">
        <view class="popup-title">充值金额</view>
        <view class="amount-options">
          <view
            class="amount-option"
            v-for="amount in rechargeAmounts"
            :key="amount"
            :class="{ active: selectedAmount === amount }"
            @tap="selectedAmount = amount"
          >
            ¥{{ amount }}
          </view>
        </view>
        <view class="popup-buttons">
          <button class="btn-outline" @tap="showRecharge = false">取消</button>
          <button class="btn-primary" @tap="confirmRecharge" :loading="recharging">确认充值</button>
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

const records = ref([])
const showRecharge = ref(false)
const selectedAmount = ref(50)
const recharging = ref(false)

const rechargeAmounts = [10, 20, 50, 100, 200, 500]

const getTypeIcon = (type) => {
  const icons = {
    pay: '💳',
    recharge: '💰',
    withdraw: '💵',
    refund: '↩️'
  }
  return icons[type] || '💰'
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

const fetchRecords = async () => {
  try {
    const res = await api.getWalletRecords()
    records.value = res
  } catch (error) {
    console.error('获取交易记录失败', error)
  }
}

const confirmRecharge = async () => {
  recharging.value = true
  try {
    await api.rechargeWallet(selectedAmount.value)
    uni.showToast({ title: '充值成功', icon: 'success' })
    showRecharge.value = false
    await userStore.refreshUserInfo()
    fetchRecords()
  } catch (error) {
    console.error('充值失败', error)
  } finally {
    recharging.value = false
  }
}

const withdraw = () => {
  uni.showToast({ title: '提现功能开发中', icon: 'none' })
}

onMounted(() => {
  if (!userStore.isLoggedIn) {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  fetchRecords()
})
</script>

<style lang="scss" scoped>
.wallet-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.balance-section {
  background: linear-gradient(135deg, #1E90FF 0%, #00BFFF 100%);
  padding: 60rpx 30rpx;
  text-align: center;
  color: #fff;

  .balance-label {
    display: block;
    font-size: 28rpx;
    opacity: 0.9;
    margin-bottom: 20rpx;
  }

  .balance-amount {
    display: block;
    font-size: 72rpx;
    font-weight: bold;
    margin-bottom: 40rpx;
  }

  .balance-actions {
    display: flex;
    justify-content: center;
    gap: 30rpx;

    .btn-primary, .btn-outline {
      width: 200rpx;
      height: 70rpx;
      font-size: 28rpx;
      background: rgba(255, 255, 255, 0.2);
      color: #fff;
      border-color: #fff;
    }
  }
}

.records-section {
  padding: 30rpx;

  .section-header {
    margin-bottom: 20rpx;

    .section-title {
      font-size: 32rpx;
      font-weight: 500;
      color: #333;
    }
  }

  .records-list {
    background: #fff;
    border-radius: 20rpx;
    overflow: hidden;

    .record-item {
      display: flex;
      align-items: center;
      padding: 30rpx;
      border-bottom: 1rpx solid #f5f5f5;

      &:last-child {
        border-bottom: none;
      }

      .record-icon {
        width: 80rpx;
        height: 80rpx;
        background: #f5f7fa;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 36rpx;
        margin-right: 20rpx;

        &.recharge {
          background: #E8F5E9;
        }

        &.pay {
          background: #FFEBEE;
        }
      }

      .record-info {
        flex: 1;

        .record-desc {
          display: block;
          font-size: 28rpx;
          color: #333;
          margin-bottom: 8rpx;
        }

        .record-time {
          font-size: 24rpx;
          color: #999;
        }
      }

      .record-amount {
        font-size: 32rpx;
        font-weight: 500;
        color: #333;

        &.income {
          color: #4CAF50;
        }
      }
    }
  }
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 100rpx 0;

  .empty-icon {
    font-size: 100rpx;
    margin-bottom: 30rpx;
  }

  .empty-text {
    font-size: 28rpx;
    color: #999;
  }
}

.recharge-popup {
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

    .amount-options {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20rpx;
      margin-bottom: 40rpx;

      .amount-option {
        padding: 30rpx;
        text-align: center;
        background: #f5f7fa;
        border-radius: 16rpx;
        font-size: 32rpx;
        color: #333;
        border: 2rpx solid transparent;

        &.active {
          background: #E3F2FD;
          border-color: #1E90FF;
          color: #1E90FF;
        }
      }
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
