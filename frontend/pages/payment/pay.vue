<template>
  <view class="payment-container">
    <view class="order-info card">
      <view class="info-row">
        <text class="info-label">订单编号</text>
        <text class="info-value">{{ order?.order_no }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">服务类型</text>
        <text class="info-value">{{ getTypeName(order?.order_type) }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">取件地址</text>
        <text class="info-value">{{ order?.pickup_address }}</text>
      </view>
      <view class="info-row">
        <text class="info-label">送达地址</text>
        <text class="info-value">{{ order?.delivery_address }}</text>
      </view>
    </view>

    <view class="price-detail card">
      <view class="section-title">
        <text class="title">费用明细</text>
      </view>
      <view class="price-item">
        <text class="price-label">基础费</text>
        <text class="price-value">¥{{ order?.base_price }}</text>
      </view>
      <view class="price-item">
        <text class="price-label">里程费</text>
        <text class="price-value">¥{{ order?.distance_price }}</text>
      </view>
      <view class="price-item" v-if="order?.weight_price > 0">
        <text class="price-label">重量费</text>
        <text class="price-value">¥{{ order?.weight_price }}</text>
      </view>
      <view class="price-item" v-if="order?.night_surcharge > 0">
        <text class="price-label">夜间溢价</text>
        <text class="price-value">¥{{ order?.night_surcharge }}</text>
      </view>
      <view class="price-item" v-if="order?.urgent_surcharge > 0">
        <text class="price-label">加急费</text>
        <text class="price-value">¥{{ order?.urgent_surcharge }}</text>
      </view>
      <view class="price-item" v-if="order?.coupon_discount > 0">
        <text class="price-label">优惠券</text>
        <text class="price-value discount">-¥{{ order?.coupon_discount }}</text>
      </view>
      <view class="price-total">
        <text class="total-label">应付金额</text>
        <text class="total-value">¥{{ order?.final_price }}</text>
      </view>
    </view>

    <view class="payment-methods card">
      <view class="section-title">
        <text class="title">选择支付方式</text>
      </view>
      <view
        class="method-item"
        v-for="method in paymentMethods"
        :key="method.value"
        :class="{ active: selectedMethod === method.value }"
        @tap="selectedMethod = method.value"
      >
        <text class="method-icon">{{ method.icon }}</text>
        <text class="method-name">{{ method.name }}</text>
        <view class="method-check" v-if="selectedMethod === method.value">✓</view>
      </view>
    </view>

    <view class="balance-info card" v-if="selectedMethod === 'balance'">
      <text class="balance-label">账户余额</text>
      <text class="balance-value">¥{{ userStore.userInfo?.balance || '0.00' }}</text>
      <text class="balance-insufficient" v-if="userStore.userInfo?.balance < order?.final_price">
        余额不足，请选择其他支付方式
      </text>
    </view>

    <view class="bottom-bar safe-area-bottom">
      <view class="total-amount">
        <text class="amount-label">实付：</text>
        <text class="amount-value">¥{{ order?.final_price }}</text>
      </view>
      <button class="btn-primary pay-btn" @tap="handlePayment" :loading="paying">
        确认支付
      </button>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useUserStore } from '@/stores/user.js'
import { useOrderStore } from '@/stores/order.js'
import { api } from '@/common/utils/request.js'

const userStore = useUserStore()
const orderStore = useOrderStore()

const orderId = ref(null)
const order = ref(null)
const selectedMethod = ref('balance')
const paying = ref(false)

const paymentMethods = [
  { value: 'balance', name: '余额支付', icon: '💰' },
  { value: 'wechat', name: '微信支付', icon: '💚' },
  { value: 'alipay', name: '支付宝', icon: '💙' }
]

const typeNameMap = {
  buy: '代买',
  pickup: '代取件',
  queue: '代排队',
  delivery: '同城配送'
}

const getTypeName = (type) => typeNameMap[type] || '跑腿'

const fetchOrderDetail = async () => {
  try {
    const data = await orderStore.fetchOrderDetail(orderId.value)
    order.value = data
  } catch (error) {
    console.error('获取订单详情失败', error)
  }
}

const handlePayment = async () => {
  if (selectedMethod.value === 'balance' && userStore.userInfo?.balance < order.value?.final_price) {
    uni.showToast({ title: '余额不足', icon: 'none' })
    return
  }

  paying.value = true
  try {
    await api.createPayment({
      order_id: orderId.value,
      method: selectedMethod.value
    })

    uni.showToast({ title: '支付成功', icon: 'success' })

    setTimeout(async () => {
      await userStore.refreshUserInfo()
      uni.redirectTo({ url: `/pages/order/detail?id=${orderId.value}` })
    }, 1500)
  } catch (error) {
    console.error('支付失败', error)
  } finally {
    paying.value = false
  }
}

onMounted(() => {
  const pages = getCurrentPages()
  const currentPage = pages[pages.length - 1]
  orderId.value = currentPage.options.order_id
  fetchOrderDetail()
})
</script>

<style lang="scss" scoped>
.payment-container {
  min-height: 100vh;
  background: #f5f7fa;
  padding-bottom: 200rpx;
}

.card {
  background: #fff;
  margin: 20rpx;
  border-radius: 20rpx;
  padding: 30rpx;
}

.order-info {
  .info-row {
    display: flex;
    padding: 16rpx 0;
    border-bottom: 1rpx solid #f5f5f5;

    &:last-child {
      border-bottom: none;
    }

    .info-label {
      width: 160rpx;
      font-size: 28rpx;
      color: #666;
    }

    .info-value {
      flex: 1;
      font-size: 28rpx;
      color: #333;
    }
  }
}

.section-title {
  margin-bottom: 20rpx;

  .title {
    font-size: 32rpx;
    font-weight: 500;
    color: #333;
  }
}

.price-detail {
  .price-item {
    display: flex;
    justify-content: space-between;
    padding: 12rpx 0;

    .price-label {
      font-size: 28rpx;
      color: #666;
    }

    .price-value {
      font-size: 28rpx;
      color: #333;

      &.discount {
        color: #4CAF50;
      }
    }
  }

  .price-total {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 20rpx;
    margin-top: 10rpx;
    border-top: 2rpx solid #f5f5f5;

    .total-label {
      font-size: 30rpx;
      font-weight: 500;
      color: #333;
    }

    .total-value {
      font-size: 40rpx;
      font-weight: bold;
      color: #FF6B6B;
    }
  }
}

.payment-methods {
  .method-item {
    display: flex;
    align-items: center;
    padding: 30rpx;
    border-radius: 16rpx;
    margin-bottom: 20rpx;
    background: #f5f7fa;
    border: 2rpx solid transparent;
    transition: all 0.3s;

    &:last-child {
      margin-bottom: 0;
    }

    &.active {
      background: #E3F2FD;
      border-color: #1E90FF;
    }

    .method-icon {
      font-size: 40rpx;
      margin-right: 20rpx;
    }

    .method-name {
      flex: 1;
      font-size: 30rpx;
      color: #333;
    }

    .method-check {
      width: 40rpx;
      height: 40rpx;
      background: #1E90FF;
      color: #fff;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 24rpx;
    }
  }
}

.balance-info {
  display: flex;
  align-items: center;

  .balance-label {
    font-size: 28rpx;
    color: #666;
    margin-right: 20rpx;
  }

  .balance-value {
    font-size: 36rpx;
    font-weight: bold;
    color: #333;
  }

  .balance-insufficient {
    margin-left: auto;
    font-size: 24rpx;
    color: #FF6B6B;
  }
}

.bottom-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  background: #fff;
  padding: 20rpx 30rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 -2rpx 20rpx rgba(0, 0, 0, 0.1);

  .total-amount {
    .amount-label {
      font-size: 28rpx;
      color: #666;
    }

    .amount-value {
      font-size: 40rpx;
      font-weight: bold;
      color: #FF6B6B;
    }
  }

  .pay-btn {
    width: 300rpx;
    height: 80rpx;
    font-size: 32rpx;
  }
}
</style>
