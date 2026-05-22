<template>
  <view
    class="message-item"
    :class="message.role"
    :id="`msg-${message.id}`"
  >
    <view class="avatar">
      <text v-if="message.role === 'user'">&#128100;</text>
      <text v-else>&#129302;</text>
    </view>
    <view class="message-content">
      <view class="bubble" @longpress="handleLongPress">
        <!-- 用户消息 -->
        <text class="text" v-if="message.role === 'user'">{{ message.content }}</text>

        <!-- AI 消息 -->
        <view v-else class="assistant-content">
          <!-- 工具调用可视化 -->
          <ToolCallIndicator
            :tool-calls="message.toolCalls || []"
            :is-streaming="isStreaming"
            v-if="message.toolCalls && message.toolCalls.length > 0"
          />

          <!-- Markdown 渲染 -->
          <MarkdownRenderer
            :content="displayContent"
            v-if="displayContent"
          />

          <!-- 闪烁光标（流式输出中） -->
          <text
            class="cursor"
            v-if="isStreaming && isLatestMessage"
          >|</text>
        </view>
      </view>

      <!-- 时间戳 -->
      <text class="time">{{ formatTime(message.created_at) }}</text>

      <!-- 消息操作（仅 AI 消息，流结束后显示） -->
      <MessageActions
        v-if="message.role === 'assistant' && !isStreaming"
        :msg-id="message.id"
        :content="message.content"
        :feedback="feedback"
        :is-last-assistant="isLastAssistant"
        @copy="onCopy"
        @regenerate="onRegenerate"
        @feedback="onFeedback"
      />
    </view>
  </view>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import type { ChatMessage } from '../../api'
import ToolCallIndicator from './ToolCallIndicator.vue'
import MarkdownRenderer from './MarkdownRenderer.vue'
import MessageActions from './MessageActions.vue'

const props = defineProps<{
  message: ChatMessage
  isStreaming: boolean
  isLatestMessage: boolean
  isLastAssistant: boolean
  displayContent: string  // 由打字机控制的显示内容
  feedback?: 'up' | 'down' | null
}>()

const emit = defineEmits<{
  copy: [msgId: number]
  regenerate: [msgId: number]
  feedback: [msgId: number, type: 'up' | 'down']
}>()

function formatTime(timeStr: string): string {
  const date = new Date(timeStr)
  const h = date.getHours().toString().padStart(2, '0')
  const m = date.getMinutes().toString().padStart(2, '0')
  return `${h}:${m}`
}

function handleLongPress() {
  // 小程序长按弹出操作菜单
  if (props.message.role === 'assistant' && !props.isStreaming) {
    uni.showActionSheet({
      itemList: ['复制', '重新生成'],
      success: (res) => {
        if (res.tapIndex === 0) {
          emit('copy', props.message.id)
        } else if (res.tapIndex === 1 && props.isLastAssistant) {
          emit('regenerate', props.message.id)
        }
      }
    })
  }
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
</script>

<style scoped>
.message-item {
  display: flex;
  margin-bottom: 30rpx;
}

.message-item.user {
  flex-direction: row-reverse;
}

.avatar {
  width: 70rpx;
  height: 70rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32rpx;
  flex-shrink: 0;
}

.message-content {
  max-width: 75%;
  margin: 0 20rpx;
}

.bubble {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 16rpx;
  padding: 20rpx 24rpx;
}

.message-item.user .bubble {
  background: rgba(195, 74, 54, 0.3);
}

.text {
  font-size: 28rpx;
  line-height: 1.6;
  word-break: break-all;
}

.assistant-content {
  display: block;
}

.time {
  font-size: 22rpx;
  color: #666;
  margin-top: 8rpx;
  display: block;
}

.message-item.user .time {
  text-align: right;
}

/* 闪烁光标 */
.cursor {
  animation: blink 1s step-end infinite;
  color: #C34A36;
  font-weight: bold;
  margin-left: 4rpx;
  font-size: 28rpx;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}
</style>
