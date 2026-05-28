<template>
  <view class="earnings-container">
    <view class="stats-section">
      <view class="stats-header">
        <text class="stats-title">收益统计</text>
        <text class="stats-period">本月</text>
      </view>

      <view class="stats-card">
        <view class="stats-item">
          <text class="stats-value">¥{{ earningsStats.month_earnings }}</text>
          <text class="stats-label">本月收入</text>
        </view>
        <view class="stats-divider"></view>
        <view class="stats-item">
          <text class="stats-value">¥{{ earningsStats.today_earnings }}</text>
          <text class="stats-label">今日收入</text>
        </view>
        <view class="stats-divider"></view>
        <view class="stats-item">
          <text class="stats-value">¥{{ earningsStats.total_earnings }}</text>
          <text class="stats-label">累计收入</text>
        </view>
      </view>

    <view class="order-section">
      <view class="order-stats">
        <view class="order-stat-item">
          <text class="stat-value">{{ earningsStats.month_orders }}</text>
          <text class="stat-label">本月订单</text>
        </view>
        <view class="order-stat-item">
          <text class="stat-value">{{ earningsStats.today_orders }}</text>
          <text class="stat-label">今日订单</text>
        </view>
        <view class="order-stat-item">
          <text class="stat-value">{{ earningsStats.total_orders }}</text>
          <text class="stat-label">累计订单</text>
        </view>
      </view>
    </view>

    <view class="balance-section">
      <view class="balance-info">
        <text class="balance-label">可提现余额</text>
        <text class="balance-amount">¥{{ userStore.userInfo?.balance || '0.00' }}</text>
      </view>
      <button class="btn-primary withdraw-btn" @tap="showWithdraw = true">
        申请提现
      </button>
    </view>

    <view class="records-section">
      <view class="section-header">
        <text class="section-title">收益明细</text>
      </view>

      <view class="records-list" v-if="earnings.length > 0">
        <view class="record-item" v-for="earning in earnings" :key="earning.id">
          <view class="record-icon">💰</view>
          <view class="record-info">
            <text class="record-desc">订单收入 #{{ earning.order_id }}</text>
            <text class="record-time">{{ formatTime(earning.created_at) }}</text>
          </view>
          <view class="record-amount">
            <text class="amount-income">+¥{{ earning.actual_amount }}</text>
            <text class="amount-fee">平台费 ¥{{ earning.platform_fee }}</text>
          </view>
        </view>
      </view>

      <view class="empty-state" v-else>
        <text class="empty-icon">💰</text>
        <text class="empty-text">暂无收益记录</text>
      </view>
    </view>

    <view class="withdraw-popup" v-if="showWithdraw">
      <view class="popup-mask" @tap="showWithdraw = false"></view>
      <view class="popup-content">
        <view class="popup-title">申请提现</view>
        <view class="withdraw-form">
          <text class="withdraw-balance">可提现余额：¥{{ userStore.userInfo?.balance || '0.00' }}</text>
          <input
            v-model="withdrawAmount"
            class="withdraw-input"
            type="digit"
            placeholder="请输入提现金额"
          />
          <text class="withdraw-tip">最低提现金额1元</text>
        </view>
        <view class="popup-buttons">
          <button class="btn-outline" @tap="showWithdraw = false">取消</button>
          <button class="btn-primary" @tap="confirmWithdraw" :loading="withdrawing">确认提现</button>
        </view>
      </view>
    </view>
  </view>
  </view>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { api } from '@/common/utils/request.js'

const userStore = useUserStore()

const earnings = ref([])
const earningsStats = reactive({
  today_earnings: '0.00',
  month_earnings: '0.00',
  total_earnings: '0.00',
  today_orders: 0,
  month_orders: 0,
  total_orders: 0
})
const showWithdraw = ref(false)
const withdrawAmount = ref('')
const withdrawing = ref(false)

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

const fetchEarnings = async () => {
  try {
    const res = await api.getRiderEarnings()
    earnings.value = res
  } catch (error) {
    console.error('获取收益明细失败', error)
  }
}

const fetchEarningsStats = async () => {
  try {
    const res = await api.getRiderEarningsStats()
    Object.assign(earningsStats, res)
  } catch (error) {
    console.error('获取收益统计失败', error)
  }
}

const confirmWithdraw = async () => {
  const amount = parseFloat(withdrawAmount.value)
  if (!amount || amount < 1) {
    uni.showToast({ title: '请输入正确的提现金额', icon: 'none' })
    return
  }

  if (amount > parseFloat(userStore.userInfo?.balance || 0)) {
    uni.showToast({ title: '余额不足', icon: 'none' })
    return
  }

  withdrawing.value = true
  try {
    await api.riderWithdraw(amount)
    uni.showToast({ title: '提现申请已提交', icon: 'success' })
    showWithdraw.value = false
    withdrawAmount.value = ''
    await userStore.refreshUserInfo()
    fetchEarningsStats()
  } catch (error) {
    console.error('提现失败', error)
  } finally {
    withdrawing.value = false
  }
}

onMounted(() => {
  if (!userStore.isLoggedIn || userStore.userType !== 'rider') {
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }
  fetchEarnings()
  fetchEarningsStats()
})
</script>

<style lang="scss" scoped>
.earnings-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.stats-section {
  background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
  padding: 40rpx 30rpx;
  color: #fff;

  .stats-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 30rpx;

    .stats-title {
      font-size: 32rpx;
      font-weight: 500;
    }

    .stats-period {
      font-size: 26rpx;
      opacity: 0.9;
    }
  }

  .stats-card {
    background: rgba(255, 255, 255, 0.2);
    border-radius: 20rpx;
    padding: 30rpx;
    display: flex;
    align-items: center;

    .stats-item {
      flex: 1;
      text-align: center;

      .stats-value {
        display: block;
        font-size: 36rpx;
        font-weight: bold;
        margin-bottom: 10rpx;
      }

      .stats-label {
        font-size: 24rpx;
        opacity: 0.9;
      }
    }

    .stats-divider {
      width: 1rpx;
      height: 60rpx;
      background: rgba(255, 255, 255, 0.3);
    }
  }
}

.order-section {
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  padding: 30rpx;

  .order-stats {
    display: flex;

    .order-stat-item {
      flex: 1;
      text-align: center;

      .stat-value {
        display: block;
        font-size: 40rpx;
        font-weight: bold;
        color: #FF8C00;
        margin-bottom: 10rpx;
      }

      .stat-label {
        font-size: 26rpx;
        color: #666;
      }
    }
  }
}

.balance-section {
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  padding: 30rpx;
  display: flex;
  justify-content: space-between;
  align-items: center;

  .balance-info {
    .balance-label {
      display: block;
      font-size: 26rpx;
      color: #666;
      margin-bottom: 10rpx;
    }

    .balance-amount {
      font-size: 40rpx;
      font-weight: bold;
      color: #FF6B6B;
    }
  }

  .withdraw-btn {
    width: 200rpx;
    height: 70rpx;
    font-size: 28rpx;
    background: linear-gradient(135deg, #FF8C00 0%, #FFA500 100%);
  }
}

.records-section {
  padding: 0 20rpx;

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
        font-size: 40rpx;
        margin-right: 20rpx;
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
        text-align: right;

        .amount-income {
          display: block;
          font-size: 32rpx;
          font-weight: 500;
          color: #4CAF50;
        }

        .amount-fee {
          font-size: 22rpx;
          color: #999;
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

.withdraw-popup {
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

    .withdraw-form {
      margin-bottom: 40rpx;

      .withdraw-balance {
        display: block;
        font-size: 28rpx;
        color: #666;
        margin-bottom: 20rpx;
      }

      .withdraw-input {
        width: 100%;
        height: 90rpx;
        background: #f5f7fa;
        border-radius: 16rpx;
        padding: 0 30rpx;
        font-size: 32rpx;
        box-sizing: border-box;
        margin-bottom: 16rpx;
      }

      .withdraw-tip {
        font-size: 24rpx;
        color: #999;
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
