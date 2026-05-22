import { defineStore } from 'pinia'
import { ref } from 'vue'
import { createChatSession, getChatHistory, chat, streamChat, ChatMessage } from '../api'

export const useChatStore = defineStore('chat', () => {
  const sessionId = ref<string>('')
  const messages = ref<ChatMessage[]>([])
  const loading = ref(false)
  const streaming = ref(false)
  const currentContent = ref('')

  async function newSession(profileId?: number) {
    const result = await createChatSession(profileId)
    sessionId.value = result.session_id
    messages.value = []
    return result
  }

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

  async function sendMessage(query: string, profileId?: number): Promise<string> {
    loading.value = true
    try {
      const result = await chat({
        query,
        profile_id: profileId,
        session_id: sessionId.value || undefined,
      })
      sessionId.value = result.session_id

      messages.value.push({
        id: Date.now(),
        role: 'user',
        content: query,
        references: null,
        created_at: new Date().toISOString(),
      })
      messages.value.push({
        id: Date.now() + 1,
        role: 'assistant',
        content: result.response,
        references: null,
        created_at: new Date().toISOString(),
      })

      return result.response
    } catch (e) {
      console.error('发送消息失败', e)
      throw e
    } finally {
      loading.value = false
    }
  }

  function sendStreamMessage(
    query: string,
    profileId?: number,
    onContent?: (text: string) => void,
    onToolStatus?: (status: string) => void,
    onDone?: () => void,
    onError?: (error: string) => void
  ) {
    streaming.value = true
    currentContent.value = ''

    messages.value.push({
      id: Date.now(),
      role: 'user',
      content: query,
      references: null,
      created_at: new Date().toISOString(),
    })

    const assistantMsgId = Date.now() + 1
    messages.value.push({
      id: assistantMsgId,
      role: 'assistant',
      content: '',
      references: null,
      created_at: new Date().toISOString(),
    })

    const controller = streamChat(
      {
        query,
        profile_id: profileId,
        session_id: sessionId.value || undefined,
      },
      (text) => {
        currentContent.value += text
        const msg = messages.value.find((m) => m.id === assistantMsgId)
        if (msg) {
          msg.content = currentContent.value
        }
        onContent?.(text)
      },
      (status) => {
        onToolStatus?.(status)
      },
      () => {
        streaming.value = false
        onDone?.()
      },
      (error) => {
        streaming.value = false
        onError?.(error)
      }
    )

    return controller
  }

  function clearMessages() {
    messages.value = []
    currentContent.value = ''
  }

  return {
    sessionId,
    messages,
    loading,
    streaming,
    currentContent,
    newSession,
    loadHistory,
    sendMessage,
    sendStreamMessage,
    clearMessages,
  }
})
