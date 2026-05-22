/**
 * API 请求封装
 */

// API 基础地址 - 开发环境使用 /api (由 Vite proxy 转发)，生产环境通过环境变量配置
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

// 获取存储的 token
function getToken(): string {
  return uni.getStorageSync('token') || ''
}

// 设置 token
export function setToken(token: string) {
  uni.setStorageSync('token', token)
}

// 清除 token
export function clearToken() {
  uni.removeStorageSync('token')
  uni.removeStorageSync('userInfo')
}

// 通用请求函数
async function request<T>(
  url: string,
  method: 'GET' | 'POST' | 'PUT' | 'DELETE' = 'GET',
  data?: Record<string, unknown>
): Promise<T> {
  const token = getToken()

  return new Promise((resolve, reject) => {
    uni.request({
      url: `${API_BASE_URL}${url}`,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        'Authorization': token ? `Bearer ${token}` : ''
      },
      timeout: 30000,
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data as T)
        } else if (res.statusCode === 401) {
          // 未授权，清除登录状态
          clearToken()
          uni.showToast({
            title: '请先登录',
            icon: 'none'
          })
          reject(new Error('未授权'))
        } else if (res.statusCode === 429) {
          uni.showToast({
            title: '请求过于频繁，请稍后重试',
            icon: 'none'
          })
          reject(new Error('请求过于频繁'))
        } else if (res.statusCode && res.statusCode >= 500) {
          uni.showToast({
            title: '服务器错误，请稍后重试',
            icon: 'none'
          })
          reject(new Error('服务器错误'))
        } else {
          const errMsg = (res.data as { detail?: string })?.detail || '请求失败'
          uni.showToast({
            title: errMsg,
            icon: 'none'
          })
          reject(new Error(errMsg))
        }
      },
      fail: (err) => {
        console.error(`Request failed: ${method} ${url}`, err)
        uni.showToast({
          title: '网络错误，请检查网络连接',
          icon: 'none'
        })
        reject(err)
      }
    })
  })
}

// ==================== 认证接口 ====================

export interface LoginResponse {
  access_token: string
  token_type: string
  user_id: number
  nickname: string
}

export interface UserInfo {
  id: number
  openid: string
  nickname: string
  avatar_url: string
}

// 微信登录
export async function wechatLogin(code: string, nickname?: string, avatar_url?: string): Promise<LoginResponse> {
  const result = await request<LoginResponse>('/auth/login/wechat', 'POST', {
    code,
    nickname,
    avatar_url
  })
  setToken(result.access_token)
  return result
}

// 开发环境登录
export async function devLogin(): Promise<LoginResponse> {
  const result = await request<LoginResponse>('/auth/login/dev', 'POST')
  setToken(result.access_token)
  return result
}

// 获取当前用户信息
export async function getUserInfo(): Promise<UserInfo> {
  return request<UserInfo>('/auth/me', 'GET')
}

// ==================== 档案接口 ====================

export interface Profile {
  id: number
  user_id: number
  name: string | null
  gender: string
  birth_year: number
  birth_month: number
  birth_day: number
  birth_hour: number
  birth_minute: number
  birth_longitude: string
  birth_latitude: string
  birth_place: string | null
  is_lunar: boolean
  bazi_cache: BaziResult | null
}

export interface ProfileCreate {
  name?: string
  gender: string
  birth_year: number
  birth_month: number
  birth_day: number
  birth_hour: number
  birth_minute?: number
  birth_longitude: string
  birth_latitude: string
  birth_place?: string
  is_lunar?: boolean
  is_leap_month?: boolean
}

// 获取档案列表
export async function getProfiles(): Promise<Profile[]> {
  return request<Profile[]>('/profiles', 'GET')
}

// 创建档案
export async function createProfile(data: ProfileCreate): Promise<Profile> {
  return request<Profile>('/profiles', 'POST', data)
}

// 获取档案详情
export async function getProfile(profileId: number): Promise<Profile> {
  return request<Profile>(`/profiles/${profileId}`, 'GET')
}

// 更新档案
export async function updateProfile(profileId: number, data: Partial<ProfileCreate>): Promise<Profile> {
  return request<Profile>(`/profiles/${profileId}`, 'PUT', data)
}

// 删除档案
export async function deleteProfile(profileId: number): Promise<{ message: string }> {
  return request<{ message: string }>(`/profiles/${profileId}`, 'DELETE')
}

// ==================== 八字接口 ====================

export interface BaziResult {
  input: {
    year: number
    month: number
    day: number
    hour: number
    minute: number
    longitude: number
    latitude: number
    gender: string
    is_lunar: boolean
  }
  solar_time: {
    true_solar_time: string
    shichen: string
    day_offset: number
  }
  four_pillars: {
    year: PillarData
    month: PillarData
    day: PillarData
    hour: PillarData
  }
  day_master: {
    gan: string
    zhi: string
    wuxing: string
    shishen: string
  }
  shishen: {
    year: ShishenData
    month: ShishenData
    day: ShishenData
    hour: ShishenData
  }
  wuxing_count: {
    金: number
    木: number
    水: number
    火: number
    土: number
  }
  dayun?: DayunItem[]
  liunian?: LiunianItem[]
}

export interface PillarData {
  gan: string
  zhi: string
  gan_zhi: string
  wuxing: {
    gan: string
    zhi: string
  }
  canggan: string[]
}

export interface ShishenData {
  gan_shishen: string
  zhi_shishen: string
  canggan_shishen: string[]
}

export interface DayunItem {
  start_age: number
  end_age: number
  gan_zhi: string
  gan: string
  zhi: string
}

export interface LiunianItem {
  year: number
  gan_zhi: string
  gan: string
  zhi: string
}

export interface BaziCalculateRequest {
  year: number
  month: number
  day: number
  hour: number
  minute?: number
  longitude?: number
  latitude?: number
  gender?: string
  is_lunar?: boolean
  is_leap_month?: boolean
}

// 计算八字
export async function calculateBazi(data: BaziCalculateRequest): Promise<BaziResult> {
  return request<BaziResult>('/bazi/calculate', 'POST', data)
}

// 根据档案计算八字
export async function calculateBaziByProfile(profileId: number): Promise<BaziResult> {
  return request<BaziResult>(`/bazi/calculate/profile/${profileId}`, 'POST')
}

// ==================== 对话接口 ====================

export interface ChatSession {
  session_id: string
  status: string
}

export interface ToolCallEvent {
  type: 'tool_start' | 'tool_end'
  data: string
  timestamp: number
}

export interface ChatMessage {
  id: number
  role: string
  content: string
  references: Array<Record<string, unknown>> | null
  created_at: string
  toolCalls?: ToolCallEvent[]
}

export interface ChatRequest {
  query: string
  profile_id?: number
  session_id?: string
}

export interface ChatResponse {
  response: string
  session_id: string
}

// 创建会话
export async function createChatSession(profileId?: number): Promise<ChatSession> {
  let url = '/chat/sessions'
  if (profileId) {
    url += `?profile_id=${profileId}`
  }
  return request<ChatSession>(url, 'POST')
}

// 获取历史消息
export async function getChatHistory(sessionId: string): Promise<ChatMessage[]> {
  return request<ChatMessage[]>(`/chat/history/${sessionId}`, 'GET')
}

// 普通对话
export async function chat(data: ChatRequest): Promise<ChatResponse> {
  return request<ChatResponse>('/chat', 'POST', data)
}
// 解析 SSE 文本块，提取 data 行中的 JSON 事件
function parseSSEChunk(
  text: string,
  onContent: (t: string) => void,
  onToolEvent: (evt: ToolCallEvent) => void,
  onDone: () => void,
  onError: (e: string) => void
) {
  const lines = text.split('\n')
  for (const line of lines) {
    if (!line.startsWith('data:')) continue
    const jsonStr = line.replace(/^data:\s*/, '').trim()
    if (!jsonStr) continue
    try {
      const evt = JSON.parse(jsonStr)
      switch (evt.type) {
        case 'tool_start':
        case 'tool_end':
          onToolEvent({
            type: evt.type,
            data: evt.data,
            timestamp: Date.now()
          })
          break
        case 'content':
          onContent(evt.data)
          break
        case 'done':
          onDone()
          break
        case 'error':
          onError(evt.data)
          break
      }
    } catch {
      // JSON 解析失败，跳过
    }
  }
}

// 流式对话 - H5 使用 fetch + ReadableStream，小程序使用 uni.request enableChunked
export function streamChat(
  data: ChatRequest,
  onContent: (text: string) => void,
  onToolEvent: (evt: ToolCallEvent) => void,
  onDone: () => void,
  onError: (error: string) => void
) {
  const token = getToken()

  // H5 环境：使用原生 fetch + ReadableStream 实现真正的 SSE 流式
  // @ts-ignore
  if (typeof window !== 'undefined' && typeof fetch !== 'undefined') {
    const controller = new AbortController()
    const headers: Record<string, string> = {
      'Content-Type': 'application/json',
    }
    if (token) headers['Authorization'] = `Bearer ${token}`

    // 防止 onDone 被重复调用（流结束 + done 事件都可能触发）
    let doneCalled = false
    const safeOnDone = () => {
      if (!doneCalled) {
        doneCalled = true
        onDone()
      }
    }

    fetch(`${API_BASE_URL}/chat/stream`, {
      method: 'POST',
      headers,
      body: JSON.stringify(data),
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.ok) {
          if (response.status === 401) {
            clearToken()
            onError('请先登录')
          } else {
            onError(`请求失败 (${response.status})`)
          }
          return
        }

        const reader = response.body!.getReader()
        const decoder = new TextDecoder()
        let buffer = ''

        while (true) {
          const { done, value } = await reader.read()
          if (done) {
            if (buffer) {
              parseSSEChunk(buffer, onContent, onToolEvent, safeOnDone, onError)
            }
            safeOnDone()
            return
          }
          buffer += decoder.decode(value, { stream: true })
          // SSE 事件以双换行分隔，按完整事件切分
          const parts = buffer.split('\n\n')
          buffer = parts.pop() || ''
          for (const part of parts) {
            parseSSEChunk(part, onContent, onToolEvent, safeOnDone, onError)
          }
        }
      })
      .catch((err) => {
        if (err.name === 'AbortError') return
        onError(err.message || '网络错误')
      })

    return controller
  }

  // 小程序环境：使用 uni.request enableChunked
  const requestTask = uni.request({
    url: `${API_BASE_URL}/chat/stream`,
    method: 'POST',
    header: {
      'Content-Type': 'application/json',
      'Authorization': token ? `Bearer ${token}` : ''
    },
    data,
    enableChunked: true,
    timeout: 120000,
  })

  let mpDoneCalled = false
  const mpSafeOnDone = () => {
    if (!mpDoneCalled) {
      mpDoneCalled = true
      onDone()
    }
  }

  requestTask.onChunkedResponse?.((res: { data: ArrayBuffer }) => {
    try {
      const decoder = new TextDecoder()
      const text = decoder.decode(res.data)
      parseSSEChunk(text, onContent, onToolEvent, mpSafeOnDone, onError)
    } catch (e) {
      console.error('解析流式数据失败', e)
    }
  })

  return requestTask
}
