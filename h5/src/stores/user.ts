import { defineStore } from 'pinia'
import { ref } from 'vue'
import { devLogin, getUserInfo, setToken, clearToken, LoginResponse, UserInfo } from '../api'

export const useUserStore = defineStore('user', () => {
  const token = ref<string>('')
  const userInfo = ref<UserInfo | null>(null)
  const isLoggedIn = ref<boolean>(false)

  function checkLogin() {
    const savedToken = localStorage.getItem('token')
    if (savedToken) {
      token.value = savedToken
      isLoggedIn.value = true
      fetchUserInfo()
    }
  }

  async function fetchUserInfo() {
    try {
      const info = await getUserInfo()
      userInfo.value = info
      localStorage.setItem('userInfo', JSON.stringify(info))
    } catch (e) {
      console.error('获取用户信息失败', e)
    }
  }

  async function loginDev(): Promise<LoginResponse> {
    const result = await devLogin()
    token.value = result.access_token
    isLoggedIn.value = true
    await fetchUserInfo()
    return result
  }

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
    logout,
  }
})
