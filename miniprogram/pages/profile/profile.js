// 格式化日期
const api = require('../../utils/api')
const app = getApp()

function formatDate(p) {
  const calendarType = p.is_lunar ? '农历' : '公历'
  return `${p.birth_year}年${p.birth_month}月${p.birth_day}日 (${calendarType})`
}

// 格式化时间
function formatTime(p) {
  const h = (p.birth_hour || 0).toString().padStart(2, '0')
  const m = (p.birth_minute || 0).toString().padStart(2, '0')
  return `${h}:${m}`
}

// 格式化八字
function formatBazi(bazi) {
  if (!bazi || !bazi.four_pillars) return '未计算'
  const pillars = bazi.four_pillars
  return `${pillars.year.gan_zhi} ${pillars.month.gan_zhi} ${pillars.day.gan_zhi} ${pillars.hour.gan_zhi}`
}

Page({
  data: {
    isLoggedIn: false,
    profiles: [],
    loading: false,
    showDeleteModal: false,
    deletingProfile: null
  },

  onShow() {
    const app = getApp()
    // 同步登录状态：优先看 globalData，再检查本地存储
    const hasToken = app.globalData.isLoggedIn || !!wx.getStorageSync('token')
    this.setData({ isLoggedIn: hasToken })

    if (hasToken) {
      this.loadProfiles()
    }
  },

  // 加载档案列表
  async loadProfiles() {
    this.setData({ loading: true })

    try {
      const profiles = await api.getProfiles()

      // 格式化显示数据
      const formattedProfiles = profiles.map(p => ({
        ...p,
        dateText: formatDate(p),
        timeText: formatTime(p),
        baziText: p.bazi_cache ? formatBazi(p.bazi_cache) : ''
      }))

      this.setData({
        profiles: formattedProfiles,
        loading: false
      })
    } catch (e) {
      console.error('加载档案列表失败', e)
      // 如果是 401，说明 token 失效，清除登录状态
      if (e.message === '未授权' || e.message === 'Not authenticated') {
        app.clearToken()
        this.setData({ isLoggedIn: false })
      }
      this.setData({ loading: false })
    }
  },

  // 登录
  async handleLogin() {
    try {
      const result = await api.devLogin()
      this.setData({ isLoggedIn: true })
      wx.showToast({ title: '登录成功', icon: 'success' })
      this.loadProfiles()
    } catch (e) {
      wx.showToast({ title: '登录失败', icon: 'none' })
    }
  },

  // 选择档案
  selectProfile(e) {
    const profile = e.currentTarget.dataset.profile
    app.globalData.currentProfile = profile
    if (profile && profile.bazi_cache) {
      app.globalData.currentBazi = profile.bazi_cache
    }
    wx.navigateTo({ url: '/pages/chart/chart' })
  },

  // AI 解读
  goChat(e) {
    const profile = e.currentTarget.dataset.profile
    app.globalData.currentProfile = profile
    if (profile && profile.bazi_cache) {
      app.globalData.currentBazi = profile.bazi_cache
    }
    wx.switchTab({ url: '/pages/chat/chat' })
  },

  // 查看命盘
  viewChart(e) {
    const profile = e.currentTarget.dataset.profile
    app.globalData.currentProfile = profile
    if (profile && profile.bazi_cache) {
      app.globalData.currentBazi = profile.bazi_cache
      wx.navigateTo({ url: '/pages/chart/chart' })
    } else {
      wx.showToast({ title: '该档案暂无命盘数据', icon: 'none' })
    }
  },

  // 创建档案
  goCreate() {
    wx.navigateTo({ url: '/pages/index/index' })
  },

  // 确认删除
  confirmDelete(e) {
    const profile = e.currentTarget.dataset.profile
    this.setData({
      deletingProfile: profile,
      showDeleteModal: true
    })
  },

  // 隐藏删除弹窗
  hideDeleteModal() {
    this.setData({
      showDeleteModal: false,
      deletingProfile: null
    })
  },

  stopPropagation() {},

  // 执行删除
  async doDelete() {
    const profile = this.data.deletingProfile
    if (!profile) return

    try {
      await api.deleteProfile(profile.id)

      const profiles = this.data.profiles.filter(p => p.id !== profile.id)
      this.setData({
        profiles,
        showDeleteModal: false,
        deletingProfile: null
      })

      if (app.globalData.currentProfile && app.globalData.currentProfile.id === profile.id) {
        app.globalData.currentProfile = null
        app.globalData.currentBazi = null
      }

      wx.showToast({ title: '删除成功', icon: 'success' })
    } catch (e) {
      wx.showToast({ title: '删除失败', icon: 'none' })
    }
  }
})