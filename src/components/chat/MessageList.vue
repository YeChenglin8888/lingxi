<template>
  <scroll-view
    class="message-list"
    scroll-y
    :scroll-top="scrollTopValue"
    :scroll-into-view="scrollIntoView"
    @scroll="onScroll"
    @scrolltoupper="loadMoreHistory"
    :upper-threshold="50"
  >
    <!-- 无消息提示 -->
    <view class="welcome" v-if="messages.length === 0">
      <text class="welcome-title">灵犀古籍 AI</text>
      <text class="welcome-desc">请问您想了解哪方面的命理问题？</text>
      <view class="quick-questions">
        <view
          class="quick-item"
          v-for="q in quickQuestions"
          :key="q"
          @tap="onQuickQuestion(q)"
        >
          <text>{{ q }}</text>
        </view>
      </view>
    </view>

    <!-- 消息项 -->
    <MessageItem
      v-for="(msg, index) in messages"
      :key="msg.id"
      :message="msg"
      :is-streaming="isStreaming"
      :is-latest-message="index === messages.length - 1 && msg.role === 'assistant'"
      :is-last-assistant="isLastAssistantMessage(msg.id)"
      :display-content="getTypewriterContent(msg)"
      :feedback="getFeedback(msg.id)"
      @copy="onCopy"
      @regenerate="onRegenerate"
      @feedback="onFeedback"
    />

    <!-- 加载更多 -->
    <view class="loading-more" v-if="loadingHistory">
      <text>加载中...</text>
    </view>
  </scroll-view>
</template>

<script setup lang="ts">
import { ref, computed, nextTick } from 'vue'
import type { ChatMessage } from '../../api'
import MessageItem from './MessageItem.vue'

const props = defineProps<{
  messages: ChatMessage[]
  isStreaming: boolean
  typewriterMap: Map<number, { displayedText: string }>  // msgId -> typewriter state
  feedbackMap: Map<number, 'up' | 'down'>
}>()

const emit = defineEmits<{
  quickQuestion: [question: string]
  regenerate: [msgId: number]
  copy: [msgId: number]
  feedback: [msgId: number, type: 'up' | 'down']
  loadMore: []
}>()

const scrollTopValue = ref(0)
const scrollIntoView = ref('')
const userScrolledAway = ref(false)
let scrollTimer: number | null = null

const quickQuestions = [
  '请分析我的事业发展',
  '我的财运如何？',
  '感情婚姻方面如何？'
]

function isLastAssistantMessage(msgId: number): boolean {
  if (props.messages.length === 0) return false
  const lastAssistant = [...props.messages].reverse().find(m => m.role === 'assistant')
  return lastAssistant?.id === msgId
}

function getTypewriterContent(msg: ChatMessage): string {
  // 使用打字机控制的内容
  const tw = props.typewriterMap.get(msg.id)
  if (tw) return tw.displayedText
  return msg.content
}

function getFeedback(msgId: number): 'up' | 'down' | null {
  return props.feedbackMap.get(msgId) || null
}

function onScroll(e: any) {
  // 检测用户是否手动滚动了
  const { scrollTop, scrollHeight, clientHeight } = e.detail
  const distanceFromBottom = scrollHeight - scrollTop - clientHeight

  // 如果用户滚动离开底部超过 100rpx，标记为离开底部
  if (distanceFromBottom > 100) {
    userScrolledAway.value = true
  } else {
    userScrolledAway.value = false
  }
}

// 节流滚动到底部
function scrollToBottom() {
  if (userScrolledAway.value) return

  // 节流：100ms 内只执行一次
  if (scrollTimer !== null) return

  scrollTimer = setTimeout(() => {
    scrollTimer = null
    nextTick(() => {
      scrollTopValue.value = Date.now()
    })
  }, 100) as unknown as number
}

function loadMoreHistory() {
  emit('loadMore')
}

function onQuickQuestion(q: string) {
  emit('quickQuestion', q)
}

function onCopy(msgId: number) {
  emit('copy', msgId)
}

function onRegenerate(msgId: number) {
  emit('regenerate', msgId)
}

function onFeedback(msgId: number, type: 'up' | 'down') {
  emit('feedback', msgId, type)
}

// 暴露方法给父组件
defineExpose({
  scrollToBottom,
  userScrolledAway
})
</script>

<style scoped>
.message-list {
  flex: 1;
  padding: 20rpx;
  overflow-y: auto;
}

/* 欢迎页 */
.welcome {
  text-align: center;
  padding: 100rpx 40rpx;
}

.welcome-title {
  font-size: 48rpx;
  font-weight: bold;
  color: #C34A36;
  display: block;
  letter-spacing: 8rpx;
}

.welcome-desc {
  font-size: 28rpx;
  color: #999;
  margin-top: 20rpx;
  display: block;
}

.quick-questions {
  margin-top: 60rpx;
}

.quick-item {
  display: inline-block;
  background: rgba(195, 74, 54, 0.2);
  border: 1px solid rgba(195, 74, 54, 0.4);
  border-radius: 40rpx;
  padding: 16rpx 32rpx;
  margin: 10rpx;
  font-size: 26rpx;
  color: #fff;
}

/* 加载更多 */
.loading-more {
  text-align: center;
  padding: 20rpx;
  color: #999;
  font-size: 24rpx;
}
</style>
