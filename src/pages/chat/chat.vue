<template>
  <view class="page">
    <!-- 消息列表 -->
    <scroll-view
      class="message-list"
      scroll-y
      :scroll-top="scrollTop"
      @scrolltoupper="loadMoreHistory"
    >
      <!-- 无消息提示 -->
      <view class="welcome" v-if="chatStore.messages.length === 0">
        <text class="welcome-title">灵犀古籍 AI</text>
        <text class="welcome-desc">请问您想了解哪方面的命理问题？</text>
        <view class="quick-questions">
          <view
            class="quick-item"
            v-for="q in quickQuestions"
            :key="q"
            @tap="sendQuickQuestion(q)"
          >
            <text>{{ q }}</text>
          </view>
        </view>
      </view>

      <!-- 消息项 -->
      <view
        class="message-item"
        :class="msg.role"
        v-for="msg in chatStore.messages"
        :key="msg.id"
      >
        <view class="avatar">
          <text v-if="msg.role === 'user'">👤</text>
          <text v-else>🤖</text>
        </view>
        <view class="message-content">
          <view class="bubble">
            <text class="text" v-if="msg.role === 'user'">{{ msg.content }}</text>
            <view v-else class="assistant-content">
              <mp-html
                :content="formatContent(msg.content)"
                :lazy-load="true"
              />
              <text
                v-if="chatStore.streaming && msg.id === chatStore.messages[chatStore.messages.length - 1]?.id && msg.role === 'assistant'"
                class="cursor"
              >|</text>
            </view>
          </view>
          <text class="time">{{ formatTime(msg.created_at) }}</text>
        </view>
      </view>

      <!-- 工具状态提示 -->
      <view class="tool-status" v-if="toolStatus">
        <text class="tool-text">{{ toolStatus }}</text>
      </view>

      <!-- 流式加载指示器 -->
      <view class="typing-indicator" v-if="chatStore.streaming && chatStore.messages.length > 0">
        <view class="typing-dots">
          <view class="dot" />
          <view class="dot" />
          <view class="dot" />
        </view>
        <text class="typing-text">AI 正在回答</text>
      </view>

      <!-- 加载更多 -->
      <view class="loading-more" v-if="loadingHistory">
        <text>加载中...</text>
      </view>
    </scroll-view>

    <!-- 输入区域 -->
    <view class="input-area">
      <!-- 快捷标签 -->
      <scroll-view class="quick-tags" scroll-x>
        <view class="tag-list">
          <view
            class="tag-item"
            v-for="tag in quickTags"
            :key="tag"
            @tap="appendQuestion(tag)"
          >
            <text>{{ tag }}</text>
          </view>
        </view>
      </scroll-view>

      <!-- 输入框 -->
      <view class="input-row">
        <input
          class="input-field"
          v-model="inputText"
          placeholder="请输入您的问题..."
          :disabled="chatStore.streaming"
          @confirm="sendMessage"
        />
        <button
          v-if="chatStore.streaming"
          class="send-btn cancel-btn"
          @tap="handleAbort"
        >
          <text>停止</text>
        </button>
        <button
          v-else
          class="send-btn"
          :class="{ disabled: !canSend }"
          @tap="sendMessage"
        >
          <text>发送</text>
        </button>
      </view>
    </view>

    <!-- 档案选择 -->
    <view class="profile-selector" v-if="showProfileSelector" @tap="showProfileSelector = false">
      <view class="selector-content" @tap.stop>
        <view class="selector-header">
          <text>选择档案</text>
          <text class="close" @tap="showProfileSelector = false">×</text>
        </view>
        <view class="profile-list">
          <view
            class="profile-item"
            v-for="p in profileStore.profiles"
            :key="p.id"
            @tap="selectProfile(p)"
          >
            <text class="profile-name">{{ p.name || '未命名' }}</text>
            <text class="profile-info">{{ p.birth_year }}年 / {{ p.gender }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { useChatStore } from '../../stores/chat'
import { useProfileStore } from '../../stores/profile'
import { useUserStore } from '../../stores/user'
import type { Profile } from '../../api'

const chatStore = useChatStore()
const profileStore = useProfileStore()
const userStore = useUserStore()

const inputText = ref('')
const toolStatus = ref('')
const scrollTop = ref(0)
const loadingHistory = ref(false)
const showProfileSelector = ref(false)
const selectedProfileId = ref<number | null>(null)

const quickQuestions = [
  '请分析我的事业发展',
  '我的财运如何？',
  '感情婚姻方面如何？'
]

const quickTags = ['事业', '财运', '姻缘', '健康', '学业', '性格']

const canSend = computed(() => {
  return inputText.value.trim() && !chatStore.streaming
})

// 格式化内容（简单的 Markdown 转换）
function formatContent(content: string): string {
  if (!content) return ''
  return content
    .replace(/\n/g, '<br/>')
    .replace(/【([^】]+)】/g, '<strong>【$1】</strong>')
}

// 格式化时间
function formatTime(timeStr: string): string {
  const date = new Date(timeStr)
  const h = date.getHours().toString().padStart(2, '0')
  const m = date.getMinutes().toString().padStart(2, '0')
  return `${h}:${m}`
}

// 发送消息
async function sendMessage() {
  if (!canSend.value) return

  const query = inputText.value.trim()
  inputText.value = ''

  // 创建新会话（如果没有）
  if (!chatStore.sessionId) {
    await chatStore.newSession(selectedProfileId.value || undefined)
  }

  // 发送流式消息
  chatStore.sendStreamMessage(
    query,
    selectedProfileId.value || undefined,
    (text) => {
      // 滚动到底部
      scrollToBottom()
    },
    (status) => {
      toolStatus.value = status
    },
    () => {
      toolStatus.value = ''
    },
    (error) => {
      uni.showToast({ title: error, icon: 'none' })
    }
  )
}

// 停止生成
function handleAbort() {
  chatStore.abortStreaming()
  toolStatus.value = ''
  uni.showToast({ title: '已停止生成', icon: 'none' })
}

// 发送快捷问题
function sendQuickQuestion(q: string) {
  inputText.value = q
  sendMessage()
}

// 追加问题
function appendQuestion(tag: string) {
  if (inputText.value) {
    inputText.value += '，' + tag
  } else {
    inputText.value = '请分析我的' + tag + '方面'
  }
}

// 选择档案
function selectProfile(p: Profile) {
  selectedProfileId.value = p.id
  profileStore.selectProfile(p)
  showProfileSelector.value = false
}

// 滚动到底部
function scrollToBottom() {
  nextTick(() => {
    scrollTop.value = 999999
  })
}

// 加载更多历史
async function loadMoreHistory() {
  // TODO: 实现分页加载
}

onMounted(async () => {
  // 检查登录
  if (!userStore.isLoggedIn) {
    // 开发环境自动登录
    try {
      await userStore.loginDev()
    } catch (e) {
      console.error('登录失败', e)
      uni.showToast({ title: '登录失败，请检查后端服务', icon: 'none' })
      return // 登录失败后不再继续请求
    }
  }

  // 加载档案列表
  if (userStore.isLoggedIn) {
    try {
      await profileStore.loadProfiles()
    } catch (e) {
      console.error('加载档案失败', e)
    }
  }

  // 如果有当前档案，使用其 ID
  if (profileStore.currentProfile) {
    selectedProfileId.value = profileStore.currentProfile.id
  }

  // 创建新会话
  try {
    await chatStore.newSession(selectedProfileId.value || undefined)
  } catch (e) {
    console.error('创建会话失败', e)
  }
})
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  height: 100vh;
  background: #121212;
}

/* 消息列表 */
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

/* 消息项 */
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
  max-width: 70%;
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

.time {
  font-size: 22rpx;
  color: #666;
  margin-top: 8rpx;
  display: block;
}

.message-item.user .time {
  text-align: right;
}

/* 工具状态 */
.tool-status {
  text-align: center;
  padding: 20rpx;
}

.tool-text {
  font-size: 24rpx;
  color: #999;
  background: rgba(255, 255, 255, 0.05);
  padding: 10rpx 24rpx;
  border-radius: 20rpx;
}

/* 输入区域 */
.input-area {
  background: #1a1a1a;
  padding: 20rpx;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.quick-tags {
  margin-bottom: 16rpx;
}

.tag-list {
  display: inline-flex;
  gap: 16rpx;
  white-space: nowrap;
}

.tag-item {
  background: rgba(255, 255, 255, 0.1);
  border-radius: 20rpx;
  padding: 10rpx 24rpx;
  font-size: 24rpx;
  color: #999;
}

.input-row {
  display: flex;
  gap: 16rpx;
  align-items: center;
}

.input-field {
  flex: 1;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 40rpx;
  padding: 20rpx 30rpx;
  font-size: 28rpx;
  color: #fff;
}

.send-btn {
  background: #C34A36;
  color: #fff;
  border-radius: 40rpx;
  padding: 20rpx 40rpx;
  font-size: 28rpx;
  border: none;
}

.send-btn.disabled {
  opacity: 0.5;
}

/* 档案选择器 */
.profile-selector {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  z-index: 100;
  display: flex;
  align-items: flex-end;
}

.selector-content {
  background: #1a1a1a;
  border-radius: 24rpx 24rpx 0 0;
  width: 100%;
  max-height: 60vh;
}

.selector-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 30rpx 40rpx;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.close {
  font-size: 48rpx;
  color: #999;
}

.profile-list {
  padding: 20rpx;
  max-height: 50vh;
  overflow-y: auto;
}

.profile-item {
  padding: 24rpx;
  border-radius: 12rpx;
  margin-bottom: 16rpx;
  background: rgba(255, 255, 255, 0.05);
}

.profile-name {
  font-size: 30rpx;
  color: #fff;
}

.profile-info {
  font-size: 24rpx;
  color: #999;
  margin-top: 8rpx;
}

/* 加载更多 */
.loading-more {
  text-align: center;
  padding: 20rpx;
  color: #999;
  font-size: 24rpx;
}

/* 取消按钮 */
.cancel-btn {
  background: #666;
}

/* 助手内容容器 */
.assistant-content {
  display: inline;
}

/* 闪烁光标 */
.cursor {
  animation: blink 1s step-end infinite;
  color: #C34A36;
  font-weight: bold;
  margin-left: 4rpx;
}

@keyframes blink {
  0%, 50% { opacity: 1; }
  51%, 100% { opacity: 0; }
}

/* 打字指示器 */
.typing-indicator {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12rpx;
  padding: 16rpx;
}

.typing-dots {
  display: flex;
  gap: 8rpx;
}

.dot {
  width: 12rpx;
  height: 12rpx;
  background: #C34A36;
  border-radius: 50%;
  animation: typing-bounce 1.4s infinite ease-in-out;
}

.dot:nth-child(1) { animation-delay: 0s; }
.dot:nth-child(2) { animation-delay: 0.2s; }
.dot:nth-child(3) { animation-delay: 0.4s; }

.typing-text {
  font-size: 24rpx;
  color: #999;
}

@keyframes typing-bounce {
  0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}
</style>