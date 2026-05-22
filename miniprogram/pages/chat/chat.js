// pages/chat/chat.js
const app = getApp()
const api = require('../../utils/api')

// 格式化内容（简单的 Markdown 转换）
function formatContent(content) {
  if (!content) return ''
  return content
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br/>')
    .replace(/【([^】]+)】/g, '<strong>【$1】</strong>')
}

// 格式化时间
function formatTime(timeStr) {
  try {
    const date = new Date(timeStr)
    const h = date.getHours().toString().padStart(2, '0')
    const m = date.getMinutes().toString().padStart(2, '0')
    return `${h}:${m}`
  } catch (e) {
    return ''
  }
}

Page({
  data: {
    messages: [],
    inputText: '',
    streaming: false,
    canSend: false,
    scrollTop: 0,
    toolStatus: '',
    loadingHistory: false,
    showProfileSelector: false,
    profiles: [],
    selectedProfileId: null,
    sessionId: '',
    quickQuestions: [
      '请分析我的事业发展',
      '我的财运如何？',
      '感情婚姻方面如何？'
    ],
    quickTags: ['事业', '财运', '姻缘', '健康', '学业', '性格']
  },

  _initialized: false,

  async onLoad() {
    this._initialized = true
    await this._init()
  },

  async onShow() {
    // tabBar 页面每次切换都会触发 onShow
    // 如果 onLoad 的初始化还没完成，跳过（onLoad 会处理首次初始化）
    if (!this._initialized) return

    // 重新加载档案列表，确保当前档案是最新的
    const token = wx.getStorageSync('token')
    if (!token || !app.globalData.isLoggedIn) {
      try {
        await api.devLogin()
      } catch (e) {
        console.error('登录失败', e)
      }
    }

    try {
      const profiles = await api.getProfiles()
      this.setData({ profiles })

      if (app.globalData.currentProfile) {
        this.setData({
          selectedProfileId: app.globalData.currentProfile.id
        })
      }
    } catch (e) {
      console.error('加载档案失败', e)
    }
  },

  // 初始化：登录 -> 加载档案 -> 创建会话
  async _init() {
    // 检查登录
    const token = wx.getStorageSync('token')
    if (!token || !app.globalData.isLoggedIn) {
      try {
        await api.devLogin()
      } catch (e) {
        console.error('登录失败', e)
        wx.showToast({ title: '登录失败，请检查后端服务', icon: 'none' })
        return
      }
    }

    // 加载档案列表
    try {
      const profiles = await api.getProfiles()
      this.setData({ profiles })

      if (app.globalData.currentProfile) {
        this.setData({
          selectedProfileId: app.globalData.currentProfile.id
        })
      }
    } catch (e) {
      if (e.message === '未授权' || e.message === 'Not authenticated') {
        app.clearToken()
        try {
          await api.devLogin()
          const profiles = await api.getProfiles()
          this.setData({ profiles })
        } catch (retryErr) {
          console.error('重新登录失败', retryErr)
          wx.showToast({ title: '重新登录失败', icon: 'none' })
        }
      } else {
        console.error('加载档案失败', e)
      }
    }

    // 创建新会话
    try {
      const result = await api.createChatSession(this.data.selectedProfileId || undefined)
      this.setData({ sessionId: result.session_id })
    } catch (e) {
      console.error('创建会话失败', e)
    }
  },

  // 输入变化
  onInputChange(e) {
    const inputText = e.detail.value
    this.setData({
      inputText,
      canSend: inputText.trim().length > 0 && !this.data.streaming
    })
  },

  // 发送消息
  async sendMessage() {
    if (!this.data.canSend) return

    const query = this.data.inputText.trim()
    this.setData({
      inputText: '',
      canSend: false,
      streaming: true
    })

    // 添加用户消息
    const userMsg = {
      id: Date.now(),
      role: 'user',
      content: query,
      formattedContent: '',
      timeText: this._getCurrentTime()
    }

    // 添加空的助手消息占位
    const assistantMsgId = Date.now() + 1
    const assistantMsg = {
      id: assistantMsgId,
      role: 'assistant',
      content: '',
      formattedContent: '',
      timeText: this._getCurrentTime()
    }

    const messages = this.data.messages.concat([userMsg, assistantMsg])
    this.setData({ messages })
    this._scrollToBottom()

    // 发送流式消息
    let currentContent = ''
    const that = this

    api.streamChat(
      {
        query,
        profile_id: that.data.selectedProfileId || undefined,
        session_id: that.data.sessionId || undefined
      },
      // onContent
      function (text) {
        currentContent += text
        const msgs = that.data.messages
        const idx = msgs.findIndex(m => m.id === assistantMsgId)
        if (idx !== -1) {
          msgs[idx] = {
            ...msgs[idx],
            content: currentContent,
            formattedContent: formatContent(currentContent)
          }
          that.setData({ messages: msgs })
          that._scrollToBottom()
        }
      },
      // onToolStatus
      function (status) {
        that.setData({ toolStatus: status })
      },
      // onDone
      function () {
        that.setData({
          streaming: false,
          toolStatus: '',
          canSend: that.data.inputText.trim().length > 0
        })
      },
      // onError
      function (error) {
        that.setData({
          streaming: false,
          toolStatus: ''
        })
        wx.showToast({ title: error, icon: 'none' })
      }
    )
  },

  // 发送快捷问题
  sendQuickQuestion(e) {
    const question = e.currentTarget.dataset.question
    this.setData({ inputText: question, canSend: true })
    this.sendMessage()
  },

  // 追加问题
  appendQuestion(e) {
    const tag = e.currentTarget.dataset.tag
    let inputText = this.data.inputText
    if (inputText) {
      inputText += '，' + tag
    } else {
      inputText = '请分析我的' + tag + '方面'
    }
    this.setData({
      inputText,
      canSend: inputText.trim().length > 0 && !this.data.streaming
    })
  },

  // 显示/隐藏档案选择器
  hideProfileSelector() {
    this.setData({ showProfileSelector: false })
  },

  stopPropagation() {},

  selectProfile(e) {
    const profile = e.currentTarget.dataset.profile
    this.setData({
      selectedProfileId: profile.id,
      showProfileSelector: false
    })
    app.globalData.currentProfile = profile
  },

  // 滚动到底部
  _scrollToBottom() {
    setTimeout(() => {
      this.setData({ scrollTop: 999999 })
    }, 100)
  },

  // 获取当前时间字符串
  _getCurrentTime() {
    const now = new Date()
    const h = now.getHours().toString().padStart(2, '0')
    const m = now.getMinutes().toString().padStart(2, '0')
    return `${h}:${m}`
  }
})