/**
 * API 请求封装 — H5 版（fetch + localStorage）
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'

// Token 管理
function getToken(): string {
  return localStorage.getItem('token') || ''
}

export function setToken(token: string) {
  localStorage.setItem('token', token)
}

export function clearToken() {
  localStorage.removeItem('token')
  localStorage.removeItem('userInfo')
}

// 通用请求
async function request<T>(
  url: string,
  method: 'GET' | 'POST' | 'PUT' | 'DELETE' = 'GET',
  data?: Record<string, unknown>
): Promise<T> {
  const token = getToken()

  const init: RequestInit = {
    method,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
  }

  if (data && method !== 'GET') {
    init.body = JSON.stringify(data)
  }

  const res = await fetch(`${API_BASE_URL}${url}`, init)

  if (!res.ok) {
    if (res.status === 401) {
      clearToken()
      throw new Error('未授权')
    }
    if (res.status === 429) {
      throw new Error('请求过于频繁，请稍后重试')
    }
    if (res.status >= 500) {
      throw new Error('服务器错误，请稍后重试')
    }

    const body = await res.json().catch(() => ({}))
    throw new Error((body as { detail?: string }).detail || '请求失败')
  }

  return res.json() as Promise<T>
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

// 微信登录（H5 保留接口，实际用 devLogin）
export async function wechatLogin(code: string, nickname?: string, avatar_url?: string): Promise<LoginResponse> {
  const result = await request<LoginResponse>('/auth/login/wechat', 'POST', {
    code,
    nickname,
    avatar_url,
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

export async function getProfiles(): Promise<Profile[]> {
  return request<Profile[]>('/profiles', 'GET')
}

export async function createProfile(data: ProfileCreate): Promise<Profile> {
  return request<Profile>('/profiles', 'POST', data)
}

export async function getProfile(profileId: number): Promise<Profile> {
  return request<Profile>(`/profiles/${profileId}`, 'GET')
}

export async function updateProfile(profileId: number, data: Partial<ProfileCreate>): Promise<Profile> {
  return request<Profile>(`/profiles/${profileId}`, 'PUT', data)
}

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

export async function calculateBazi(data: BaziCalculateRequest): Promise<BaziResult> {
  return request<BaziResult>('/bazi/calculate', 'POST', data)
}

export async function calculateBaziByProfile(profileId: number): Promise<BaziResult> {
  return request<BaziResult>(`/bazi/calculate/profile/${profileId}`, 'POST')
}

// ==================== 对话接口 ====================

export interface ChatSession {
  session_id: string
  status: string
}

export interface ChatMessage {
  id: number
  role: string
  content: string
  references: Array<Record<string, unknown>> | null
  created_at: string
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

export async function createChatSession(profileId?: number): Promise<ChatSession> {
  let url = '/chat/sessions'
  if (profileId) {
    url += `?profile_id=${profileId}`
  }
  return request<ChatSession>(url, 'POST')
}

export async function getChatHistory(sessionId: string): Promise<ChatMessage[]> {
  return request<ChatMessage[]>(`/chat/history/${sessionId}`, 'GET')
}

export async function chat(data: ChatRequest): Promise<ChatResponse> {
  return request<ChatResponse>('/chat', 'POST', data)
}

// SSE 流式对话 — 使用 fetch + ReadableStream
export function streamChat(
  data: ChatRequest,
  onContent: (text: string) => void,
  onToolStatus: (status: string) => void,
  onDone: () => void,
  onError: (error: string) => void
) {
  const token = getToken()
  const controller = new AbortController()

  fetch(`${API_BASE_URL}/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: JSON.stringify(data),
    signal: controller.signal,
  })
    .then(async (res) => {
      if (!res.ok) {
        onError('请求失败')
        return
      }

      if (!res.body) {
        onError('响应体为空')
        return
      }

      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          const trimmed = line.trim()
          if (!trimmed || !trimmed.startsWith('data:')) continue

          try {
            const jsonStr = trimmed.replace(/^data:\s*/, '')
            const evt = JSON.parse(jsonStr)
            switch (evt.type) {
              case 'tool_start':
              case 'tool_end':
                onToolStatus(evt.data)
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
            // JSON 解析失败，忽略
          }
        }
      }
    })
    .catch((err) => {
      if (err.name === 'AbortError') return
      onError('网络错误')
    })

  return controller
}
