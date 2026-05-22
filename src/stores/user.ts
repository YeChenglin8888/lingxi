import { defineStore } from 'pinia'
import { ref } from 'vue'
import { devLogin, wechatLogin, getUserInfo, setToken, clearToken, LoginResponse, UserInfo } from '../api'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>('')
  const userInfo = ref<UserInfo | null>(null)
  const isLoggedIn = ref<boolean>(false)

  // 检查登录状态
  function checkLogin() {
    const savedToken = uni.getStorageSync('token')
    if (savedToken) {
      token.value = savedToken
      isLoggedIn.value = true
      // 尝试获取用户信息
      fetchUserInfo()
    }
  }

  // 获取用户信息
  async function fetchUserInfo() {
    try {
      const info = await getUserInfo()
      userInfo.value = info
      uni.setStorageSync('userInfo', info)
    } catch (e) {
      console.error('获取用户信息失败', e)
    }
  }

  // 开发环境登录
  async function loginDev() {
    try {
      const result = await devLogin()
      token.value = result.access_token
      isLoggedIn.value = true
      await fetchUserInfo()
      return result
    } catch (e) {
      console.error('登录失败', e)
      throw e
    }
  }

  // 微信登录
  async function loginWechat() {
    try {
      // 获取微信登录 code
      const loginResult = await uni.login({ provider: 'weixin' })
      if (loginResult.code) {
        const result = await wechatLogin(loginResult.code)
        token.value = result.access_token
        isLoggedIn.value = true
        await fetchUserInfo()
        return result
      } else {
        throw new Error('获取微信登录凭证失败')
      }
    } catch (e) {
      console.error('微信登录失败', e)
      throw e
    }
  }

  // 退出登录
  function logout() {
    clearToken()
    token.value = ''
    userInfo.value = null
    isLoggedIn.value = false
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    checkLogin,
    fetchUserInfo,
    loginDev,
    loginWechat,
    logout
  }
})