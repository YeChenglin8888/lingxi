// app.js - 全局应用逻辑
const api = require('./utils/api')

App({
  globalData: {
    // API 基础地址
    apiBaseUrl: 'http://localhost:8000/api',

    // 用户状态
    token: '',
    userInfo: null,
    isLoggedIn: false,

    // 档案状态
    profiles: [],
    currentProfile: null,
    currentBazi: null,

    // 聊天状态
    sessionId: '',
    messages: []
  },

  async onLaunch() {
    // 检查登录状态（验证 token 是否有效）
    await this.checkLogin()
  },

  // 检查登录状态
  async checkLogin() {
    const token = wx.getStorageSync('token')
    if (token) {
      this.globalData.token = token
      this.globalData.isLoggedIn = true
      const userInfo = wx.getStorageSync('userInfo')
      if (userInfo) {
        this.globalData.userInfo = userInfo
      }
      // 验证 token 是否仍然有效
      try {
        const info = await api.getUserInfo()
        this.globalData.userInfo = info
        wx.setStorageSync('userInfo', info)
      } catch (e) {
        // token 已失效，清除登录状态
        this.clearToken()
        console.log('Token 已失效，已清除')
      }
    }
  },

  // 设置 token
  setToken(token) {
    this.globalData.token = token
    this.globalData.isLoggedIn = true
    wx.setStorageSync('token', token)
  },

  // 清除登录状态
  clearToken() {
    this.globalData.token = ''
    this.globalData.isLoggedIn = false
    this.globalData.userInfo = null
    wx.removeStorageSync('token')
    wx.removeStorageSync('userInfo')
  }
})