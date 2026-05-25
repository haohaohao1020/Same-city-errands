import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api } from '@/common/utils/request.js'

export const useOrderStore = defineStore('order', () => {
  const currentOrder = ref(null)
  const orders = ref([])
  const availableOrders = ref([])

  const setCurrentOrder = (order) => {
    currentOrder.value = order
  }

  const calculatePrice = async (orderData) => {
    try {
      const res = await api.calculatePrice(orderData)
      return res
    } catch (error) {
      throw error
    }
  }

  const createOrder = async (orderData) => {
    try {
      const res = await api.createOrder(orderData)
      currentOrder.value = res
      return res
    } catch (error) {
      throw error
    }
  }

  const fetchOrders = async (params = {}) => {
    try {
      const res = await api.getOrders(params)
      orders.value = res.orders
      return res
    } catch (error) {
      throw error
    }
  }

  const fetchOrderDetail = async (id) => {
    try {
      const res = await api.getOrderDetail(id)
      currentOrder.value = res
      return res
    } catch (error) {
      throw error
    }
  }

  const updateOrderStatus = async (id, status) => {
    try {
      const res = await api.updateOrderStatus(id, { status })
      return res
    } catch (error) {
      throw error
    }
  }

  const grabOrder = async (id) => {
    try {
      const res = await api.grabOrder(id)
      return res
    } catch (error) {
      throw error
    }
  }

  const fetchAvailableOrders = async () => {
    try {
      const res = await api.getAvailableOrders()
      availableOrders.value = res.orders || []
      return res
    } catch (error) {
      throw error
    }
  }

  const fetchOrderTracking = async (id) => {
    try {
      const res = await api.getOrderTracking(id)
      return res
    } catch (error) {
      throw error
    }
  }

  const updateTracking = async (id, location) => {
    try {
      const res = await api.updateTracking(id, location)
      return res
    } catch (error) {
      throw error
    }
  }

  const createReview = async (id, reviewData) => {
    try {
      const res = await api.createReview(id, reviewData)
      return res
    } catch (error) {
      throw error
    }
  }

  return {
    currentOrder,
    orders,
    availableOrders,
    setCurrentOrder,
    calculatePrice,
    createOrder,
    fetchOrders,
    fetchOrderDetail,
    updateOrderStatus,
    grabOrder,
    fetchAvailableOrders,
    fetchOrderTracking,
    updateTracking,
    createReview
  }
})
