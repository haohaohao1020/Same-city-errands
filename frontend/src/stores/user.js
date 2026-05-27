import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { api } from '@/common/utils/request.js'

export const useUserStore = defineStore('user', () => {
  const token = ref(uni.getStorageSync('token') || '')
  const userInfo = ref(uni.getStorageSync('userInfo') || null)
  const userType = ref(uni.getStorageSync('userType') || 'user')

  const isLoggedIn = computed(() => !!token.value)

  const setToken = (newToken) => {
    token.value = newToken
    uni.setStorageSync('token', newToken)
  }

  const setUserInfo = (info) => {
    userInfo.value = info
    uni.setStorageSync('userInfo', info)
  }

  const setUserType = (type) => {
    userType.value = type
    uni.setStorageSync('userType', type)
  }

  const login = async (loginData) => {
    try {
      const res = await api.login(loginData)
      setToken(res.access_token)
      setUserType(res.user_type)

      if (res.user_type === 'user') {
        const userInfo = await api.getUserInfo()
        setUserInfo(userInfo)
      } else {
        const riderInfo = await api.getRiderInfo()
        setUserInfo(riderInfo)
      }

      return res
    } catch (error) {
      throw error
    }
  }

  const registerUser = async (registerData) => {
    try {
      const res = await api.registerUser(registerData)
      return res
    } catch (error) {
      throw error
    }
  }

  const registerRider = async (registerData) => {
    try {
      const res = await api.registerRider(registerData)
      return res
    } catch (error) {
      throw error
    }
  }

  const logout = () => {
    token.value = ''
    userInfo.value = null
    userType.value = 'user'
    uni.removeStorageSync('token')
    uni.removeStorageSync('userInfo')
    uni.removeStorageSync('userType')
  }

  const refreshUserInfo = async () => {
    try {
      let info
      if (userType.value === 'user') {
        info = await api.getUserInfo()
      } else {
        info = await api.getRiderInfo()
      }
      setUserInfo(info)
      return info
    } catch (error) {
      console.error('刷新用户信息失败', error)
    }
  }

  const updateProfile = async (data) => {
    try {
      const res = await api.updateUserInfo(data)
      setUserInfo(res)
      return res
    } catch (error) {
      throw error
    }
  }

  return {
    token,
    userInfo,
    userType,
    isLoggedIn,
    login,
    registerUser,
    registerRider,
    logout,
    refreshUserInfo,
    updateProfile,
    setToken,
    setUserInfo,
    setUserType
  }
})
