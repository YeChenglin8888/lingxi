// pages/chart/chart.js
const app = getApp()

// 五行颜色映射
const wuxingColors = {
  '金': '#C0C0C0',
  '木': '#4A7C59',
  '水': '#1A1A2E',
  '火': '#C34A36',
  '土': '#B8860B'
}

// 五行顺序
const wuxingOrder = ['金', '木', '水', '火', '土']
const wuxingIcons = {
  '金': '⚙',
  '木': '🌿',
  '水': '💧',
  '火': '🔥',
  '土': '⛰'
}

Page({
  data: {
    baziResult: null,
    pillars: [],
    pillarLabels: ['年柱', '月柱', '日柱', '时柱'],
    dayMasterColor: '#fff',
    shishenList: [],
    wuxingList: []
  },

  onLoad() {
    const baziResult = app.globalData.currentBazi
    if (!baziResult) {
      return
    }

    this.setData({ baziResult })

    // 处理四柱数据
    const pillars = [
      baziResult.four_pillars.year,
      baziResult.four_pillars.month,
      baziResult.four_pillars.day,
      baziResult.four_pillars.hour
    ].map(p => ({
      ...p,
      wuxingColor: {
        gan: wuxingColors[p.wuxing.gan] || '#fff',
        zhi: wuxingColors[p.wuxing.zhi] || '#fff'
      },
      cangganText: p.canggan.join(' ')
    }))

    // 处理十神数据
    const shishenList = [
      { label: '年柱', shishen: baziResult.shishen.year.gan_shishen, color: '#C0C0C0' },
      { label: '月柱', shishen: baziResult.shishen.month.gan_shishen, color: '#4A7C59' },
      { label: '日柱', shishen: baziResult.shishen.day.gan_shishen, color: '#C34A36' },
      { label: '时柱', shishen: baziResult.shishen.hour.gan_shishen, color: '#1A1A2E' }
    ]

    // 处理五行数据
    const wuxingList = wuxingOrder.map(name => ({
      name,
      icon: wuxingIcons[name] || '•',
      count: baziResult.wuxing_count[name] || 0,
      color: wuxingColors[name] || '#fff',
      percent: ((baziResult.wuxing_count[name] || 0) / 8) * 100
    }))

    // 日主颜色
    const dayMasterColor = wuxingColors[baziResult.day_master.wuxing] || '#fff'

    this.setData({
      pillars,
      shishenList,
      wuxingList,
      dayMasterColor
    })
  },

  goChat() {
    wx.navigateTo({ url: '/pages/chat/chat' })
  },

  goBack() {
    wx.navigateBack()
  }
})