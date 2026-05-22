// utils/api.js - API 请求封装

// API 基础地址
const API_BASE_URL = 'http://localhost:8000/api'

// 获取 token（延迟调用 getApp，避免模块加载过早）
function getToken() {
  const app = getApp()
  return (app && app.globalData && app.globalData.token) || wx.getStorageSync('token') || ''
}

// 设置 token
function setToken(token) {
  const app = getApp()
  if (app) app.setToken(token)
}

// 清除 token
function clearToken() {
  const app = getApp()
  if (app) app.clearToken()
}

// 通用请求函数
function request(url, method, data) {
  const token = getToken()

  return new Promise((resolve, reject) => {
    wx.request({
      url: `${API_BASE_URL}${url}`,
      method: method || 'GET',
      data: data,
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else if (res.statusCode === 401) {
          clearToken()
          wx.showToast({ title: '请先登录', icon: 'none' })
          reject(new Error('未授权'))
        } else {
          const errMsg = res.data?.detail || '请求失败'
          wx.showToast({ title: errMsg, icon: 'none' })
          reject(new Error(errMsg))
        }
      },
      fail: (err) => {
        wx.showToast({ title: '网络错误', icon: 'none' })
        reject(err)
      }
    })
  })
}

// ==================== 认证接口 ====================

// 开发环境登录
function devLogin() {
  return request('/auth/login/dev', 'POST').then(result => {
    setToken(result.access_token)
    return result
  })
}

// 微信登录
function wechatLogin(code, nickname, avatar_url) {
  return request('/auth/login/wechat', 'POST', {
    code,
    nickname,
    avatar_url
  }).then(result => {
    setToken(result.access_token)
    return result
  })
}

// 获取用户信息
function getUserInfo() {
  return request('/auth/me', 'GET')
}

// ==================== 档案接口 ====================

// 获取档案列表
function getProfiles() {
  return request('/profiles', 'GET')
}

// 创建档案
function createProfile(data) {
  return request('/profiles', 'POST', data)
}

// 删除档案
function deleteProfile(profileId) {
  return request(`/profiles/${profileId}`, 'DELETE')
}

// ==================== 八字接口 ====================

// 计算八字
function calculateBazi(data) {
  return request('/bazi/calculate', 'POST', data)
}

// ==================== 对话接口 ====================

// 创建会话
function createChatSession(profileId) {
  let url = '/chat/sessions'
  if (profileId) {
    url += `?profile_id=${profileId}`
  }
  return request(url, 'POST')
}

// 获取历史消息
function getChatHistory(sessionId) {
  return request(`/chat/history/${sessionId}`, 'GET')
}

// 普通对话
function chat(data) {
  return request('/chat', 'POST', data)
}

// 流式对话（微信小程不支持 SSE，使用普通请求模拟流式效果）
function streamChat(data, onContent, onToolStatus, onDone, onError) {
  const token = getToken()

  return wx.request({
    url: `${API_BASE_URL}/chat`,
    method: 'POST',
    header: {
      'Content-Type': 'application/json',
      'Authorization': token ? `Bearer ${token}` : ''
    },
    data: data,
    success: (res) => {
      if (res.statusCode === 200 && res.data && res.data.response) {
        // 模拟逐字显示效果
        const fullText = res.data.response
        let idx = 0
        const chunkSize = 3
        const interval = setInterval(() => {
          if (idx < fullText.length) {
            const chunk = fullText.substring(idx, idx + chunkSize)
            idx += chunkSize
            onContent && onContent(chunk)
          } else {
            clearInterval(interval)
            onDone && onDone()
          }
        }, 30)
      } else {
        onError && onError('服务异常')
      }
    },
    fail: (err) => {
      onError && onError('网络错误')
    }
  })
}

module.exports = {
  getToken,
  setToken,
  clearToken,
  request,
  devLogin,
  wechatLogin,
  getUserInfo,
  getProfiles,
  createProfile,
  deleteProfile,
  calculateBazi,
  createChatSession,
  getChatHistory,
  chat,
  streamChat
}