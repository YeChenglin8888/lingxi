// pages/index/index.js
const app = getApp()
const api = require('../../utils/api')
const coordinates = require('../../utils/china-coordinates')

Page({
  data: {
    // 表单数据
    form: {
      name: '',
      gender: '男',
      isLunar: false,
      birthPlace: '',
      longitude: '116.4074',
      latitude: '39.9042'
    },
    dateStr: '',
    timeStr: '12:00',
    regionValue: [],
    submitting: false,
    isLoggedIn: false
  },

  onLoad() {
    // 设置默认日期为今天
    const now = new Date()
    const year = now.getFullYear()
    const month = (now.getMonth() + 1).toString().padStart(2, '0')
    const day = now.getDate().toString().padStart(2, '0')

    this.setData({
      dateStr: `${year}-${month}-${day}`,
      isLoggedIn: app.globalData.isLoggedIn
    })
  },

  onShow() {
    // 同步全局登录状态到页面
    const isLoggedIn = app.globalData.isLoggedIn || !!wx.getStorageSync('token')
    this.setData({ isLoggedIn })
  },

  // 输入称呼
  onNameInput(e) {
    this.setData({
      'form.name': e.detail.value
    })
  },

  // 选择性别
  onGenderSelect(e) {
    this.setData({
      'form.gender': e.currentTarget.dataset.gender
    })
  },

  // 选择日历类型
  onCalendarSelect(e) {
    this.setData({
      'form.isLunar': e.currentTarget.dataset.lunar
    })
  },

  // 选择日期
  onDateChange(e) {
    this.setData({
      dateStr: e.detail.value
    })
  },

  // 选择时间
  onTimeChange(e) {
    this.setData({
      timeStr: e.detail.value
    })
  },

  // 地区选择变化（微信原生 region picker，精确到区/县）
  onRegionChange(e) {
    const regionValue = e.detail.value
    this.setData({ regionValue })

    // 取最后一项（区/县）去查找坐标
    const key = regionValue[regionValue.length - 1]
    const coord = coordinates[key]
    if (coord) {
      this.setData({
        'form.birthPlace': regionValue.join(''),
        'form.longitude': String(coord.longitude),
        'form.latitude': String(coord.latitude)
      })
    } else {
      // 取前缀匹配（如 "朝阳区" 可能对应多个，取第一个）
      let matched = null
      for (const [name, c] of Object.entries(coordinates)) {
        if (name.includes(key) || key.includes(name)) {
          matched = c
          break
        }
      }
      this.setData({
        'form.birthPlace': regionValue.join(''),
        'form.longitude': matched ? String(matched.longitude) : this.data.form.longitude,
        'form.latitude': matched ? String(matched.latitude) : this.data.form.latitude
      })
    }
  },

  // 提交排盘
  async handleSubmit() {
    if (!this.data.form.birthPlace) {
      wx.showToast({ title: '请选择出生地点', icon: 'none' })
      return
    }

    // 未登录时自动开发环境登录
    if (!this.data.isLoggedIn) {
      try {
        const result = await api.devLogin()
        const userInfo = await api.getUserInfo()
        app.globalData.userInfo = userInfo
        wx.setStorageSync('userInfo', userInfo)
        this.setData({ isLoggedIn: true })
      } catch (e) {
        console.error('自动登录失败', e)
        wx.showToast({ title: '请先登录', icon: 'none' })
        return
      }
    }

    // 解析日期和时间
    const [year, month, day] = this.data.dateStr.split('-').map(Number)
    const [hour, minute] = this.data.timeStr.split(':').map(Number)

    this.setData({ submitting: true })

    try {
      // 计算八字
      const result = await api.calculateBazi({
        year,
        month,
        day,
        hour,
        minute,
        longitude: parseFloat(this.data.form.longitude),
        latitude: parseFloat(this.data.form.latitude),
        gender: this.data.form.gender,
        is_lunar: this.data.form.isLunar
      })

      // 保存结果到全局数据
      app.globalData.currentBazi = result

      // 如果已登录，创建档案
      if (this.data.isLoggedIn) {
        try {
          const profile = await api.createProfile({
            name: this.data.form.name || undefined,
            gender: this.data.form.gender,
            birth_year: year,
            birth_month: month,
            birth_day: day,
            birth_hour: hour,
            birth_minute: minute,
            birth_longitude: this.data.form.longitude,
            birth_latitude: this.data.form.latitude,
            birth_place: this.data.form.birthPlace,
            is_lunar: this.data.form.isLunar
          })
          app.globalData.currentProfile = profile
        } catch (e) {
          console.error('创建档案失败', e)
        }
      }

      // 跳转到命盘页
      wx.navigateTo({ url: '/pages/chart/chart' })

    } catch (e) {
      console.error('排盘失败', e)
      wx.showToast({ title: '排盘失败，请重试', icon: 'none' })
    } finally {
      this.setData({ submitting: false })
    }
  }
})