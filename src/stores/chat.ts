import { defineStore } from 'pinia'
import { ref } from 'vue'
import { createChatSession, getChatHistory, chat, streamChat, ChatMessage, ToolCallEvent } from '../api'

export const useChatStore = defineStore('chat', () => {
  const sessionId = ref<string>('')
  const messages = ref<ChatMessage[]>([])
  const loading = ref(false)
  const streaming = ref(false)
  const abortController = ref<AbortController | UniApp.RequestTask | null>(null)

  // 反馈状态：up | down | null
  const messageFeedback = ref<Map<number, 'up' | 'down'>>(new Map())

  // 当前助手消息的 toolCalls（用于可视化）
  const currentToolCalls = ref<ToolCallEvent[]>([])

  // 创建新会话
  async function newSession(profileId?: number) {
    const result = await createChatSession(profileId)
    sessionId.value = result.session_id
    messages.value = []
    currentToolCalls.value = []
    messageFeedback.value.clear()
    return result
  }

  // 加载历史消息
  async function loadHistory(sid: string) {
    loading.value = true
    try {
      sessionId.value = sid
      messages.value = await getChatHistory(sid)
    } catch (e) {
      console.error('加载历史消息失败', e)
    } finally {
      loading.value = false
    }
  }

  // 发送普通消息
  async function sendMessage(query: string, profileId?: number): Promise<string> {
    loading.value = true
    try {
      const result = await chat({
        query,
        profile_id: profileId,
        session_id: sessionId.value || undefined
      })
      sessionId.value = result.session_id

      // 添加消息到列表
      messages.value.push({
        id: Date.now(),
        role: 'user',
        content: query,
        references: null,
        created_at: new Date().toISOString()
      })
      messages.value.push({
        id: Date.now() + 1,
        role: 'assistant',
        content: result.response,
        references: null,
        created_at: new Date().toISOString()
      })

      return result.response
    } catch (e) {
      console.error('发送消息失败', e)
      throw e
    } finally {
      loading.value = false
    }
  }

  // 发送流式消息
  function sendStreamMessage(
    query: string,
    profileId?: number,
    onContent?: (text: string) => void,
    onToolEventCb?: (evt: ToolCallEvent) => void,
    onDone?: () => void,
    onError?: (error: string) => void
  ) {
    streaming.value = true
    currentToolCalls.value = []

    // 添加用户消息
    messages.value.push({
      id: Date.now(),
      role: 'user',
      content: query,
      references: null,
      created_at: new Date().toISOString()
    })

    // 添加空的助手消息占位
    const assistantMsgId = Date.now() + 1
    messages.value.push({
      id: assistantMsgId,
      role: 'assistant',
      content: '',
      references: null,
      created_at: new Date().toISOString(),
      toolCalls: []
    })

    const task = streamChat(
      {
        query,
        profile_id: profileId,
        session_id: sessionId.value || undefined
      },
      (text) => {
        // 更新助手消息内容
        const msg = messages.value.find(m => m.id === assistantMsgId)
        if (msg) {
          msg.content += text
        }
        onContent?.(text)
      },
      (evt) => {
        // 收集 tool 事件
        currentToolCalls.value.push(evt)
        const msg = messages.value.find(m => m.id === assistantMsgId)
        if (msg) {
          if (!msg.toolCalls) msg.toolCalls = []
          msg.toolCalls.push(evt)
        }
        onToolEventCb?.(evt)
      },
      () => {
        streaming.value = false
        abortController.value = null
        onDone?.()
      },
      (error) => {
        streaming.value = false
        abortController.value = null
        onError?.(error)
      }
    )

    abortController.value = task
    return task
  }

  // 中断流式输出
  function abortStreaming() {
    if (abortController.value) {
      if (abortController.value instanceof AbortController) {
        abortController.value.abort()
      } else if (typeof (abortController.value as any).abort === 'function') {
        (abortController.value as any).abort()
      }
      abortController.value = null
      streaming.value = false
    }
  }

  // 重新生成消息（根据上一条用户消息重新请求）
  function regenerateMessage(assistantMsgId: number, profileId?: number) {
    // 找到助手消息的前一条用户消息
    const idx = messages.value.findIndex(m => m.id === assistantMsgId)
    if (idx <= 0) return

    const userMsg = messages.value[idx - 1]
    if (userMsg.role !== 'user') return

    // 删除当前助手消息
    messages.value.splice(idx, 1)

    // 重新发送流式请求
    sendStreamMessage(
      userMsg.content,
      profileId,
      undefined,  // onContent 由 typewriter 处理
      undefined,  // onToolEventCb
      undefined,  // onDone
      undefined   // onError
    )
  }

  // 设置反馈
  function setFeedback(msgId: number, type: 'up' | 'down') {
    const current = messageFeedback.value.get(msgId)
    if (current === type) {
      messageFeedback.value.delete(msgId) // 取消
    } else {
      messageFeedback.value.set(msgId, type)
    }
  }

  // 复制消息
  function copyMessage(msgId: number) {
    const msg = messages.value.find(m => m.id === msgId)
    if (msg && msg.content) {
      uni.setClipboardData({
        data: msg.content,
        success: () => {
          uni.showToast({ title: '已复制', icon: 'success', duration: 1500 })
        }
      })
    }
  }

  // 清除消息
  function clearMessages() {
    messages.value = []
    currentToolCalls.value = []
    messageFeedback.value.clear()
  }

  return {
    sessionId,
    messages,
    loading,
    streaming,
    currentToolCalls,
    messageFeedback,
    abortStreaming,
    newSession,
    loadHistory,
    sendMessage,
    sendStreamMessage,
    regenerateMessage,
    setFeedback,
    copyMessage,
    clearMessages
  }
})
