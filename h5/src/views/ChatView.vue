<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useChatStore } from '../stores/chat'
import { useProfileStore } from '../stores/profile'
import { useUserStore } from '../stores/user'
import { marked } from 'marked'
import type { Profile } from '../api'

const router = useRouter()
const chatStore = useChatStore()
const profileStore = useProfileStore()
const userStore = useUserStore()

const inputText = ref('')
const toolStatus = ref('')
const msgContainer = ref<HTMLElement|null>(null)
const showProfileSelector = ref(false)
const selectedProfileId = ref<number|null>(null)

const quickQuestions = ['请分析我的事业发展', '我的财运如何？', '感情婚姻方面如何？']
const quickTags = ['事业','财运','姻缘','健康','学业','性格']

const canSend = computed(() => inputText.value.trim() && !chatStore.streaming)

function formatContent(c: string): string {
  if (!c) return ''
  try { return marked.parse(c) as string } catch { return c.replace(/\n/g,'<br/>') }
}
function formatTime(t: string): string { const d=new Date(t); return `${d.getHours().toString().padStart(2,'0')}:${d.getMinutes().toString().padStart(2,'0')}` }

async function sendMessage() {
  if (!canSend.value) return
  const q = inputText.value.trim()
  inputText.value = ''
  if (!chatStore.sessionId) await chatStore.newSession(selectedProfileId.value || undefined)
  chatStore.sendStreamMessage(q, selectedProfileId.value||undefined,
    () => scrollToBottom(),
    (s) => { toolStatus.value = s },
    () => { toolStatus.value = '' },
    (e) => { alert(e) }
  )
}
function sendQuickQuestion(q:string) { inputText.value=q; sendMessage() }
function appendQuestion(t:string) { inputText.value = inputText.value ? inputText.value+'，'+t : '请分析我的'+t+'方面' }
function selectProfile(p:Profile) { selectedProfileId.value=p.id; profileStore.selectProfile(p); showProfileSelector.value=false }
function scrollToBottom() { nextTick(()=>{ if(msgContainer.value) msgContainer.value.scrollTop=msgContainer.value.scrollHeight }) }
function goBack() { router.push('/') }

onMounted(async () => {
  if (!userStore.isLoggedIn) { try { await userStore.loginDev() } catch(e) { console.error(e); return } }
  if (userStore.isLoggedIn) { try { await profileStore.loadProfiles() } catch(e) { console.error(e) } }
  if (profileStore.currentProfile) selectedProfileId.value = profileStore.currentProfile.id
  try { await chatStore.newSession(selectedProfileId.value||undefined) } catch(e) { console.error(e) }
})
</script>

<template>
  <div class="page">
    <!-- Header -->
    <div class="chat-header glass" style="animation: stagger-in 0.4s var(--ease-ink) backwards">
      <span class="hdr-back" @click="goBack">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20"><path d="M15 18l-6-6 6-6"/></svg>
      </span>
      <span class="hdr-title">解惑</span>
      <span class="hdr-action" @click="showProfileSelector=true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="18" height="18"><rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/></svg>
      </span>
    </div>

    <!-- Messages -->
    <div class="msg-list" ref="msgContainer">
      <div class="welcome" v-if="chatStore.messages.length===0">
        <div class="welcome-seal">卦</div>
        <h2 class="w-title">灵犀古籍</h2>
        <p class="w-desc">请问您想了解哪方面的命理问题？</p>
        <div class="w-quick">
          <button class="q-btn" v-for="(q,i) in quickQuestions" :key="q" @click="sendQuickQuestion(q)"
            :style="{ animationDelay: `${0.3 + i*0.08}s` }"
          >{{ q }}</button>
        </div>
      </div>

      <TransitionGroup name="msg-list">
        <div class="msg" :class="m.role" v-for="(m,idx) in chatStore.messages" :key="m.id">
          <div class="msg-avatar">
            <svg v-if="m.role==='user'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="16" height="16"><circle cx="12" cy="8" r="4"/><path d="M4 21v-1a6 6 0 0112 0v1"/></svg>
            <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="16" height="16"><path d="M12 2a7 7 0 017 7c0 3-2 5.5-4 7l-3 3-3-3c-2-1.5-4-4-4-7a7 7 0 017-7z"/></svg>
          </div>
          <div class="msg-body">
            <div class="msg-bubble" :class="m.role">
              <div v-if="m.role==='assistant'" class="ai-content" v-html="formatContent(m.content)"></div>
              <template v-else>{{ m.content }}</template>
            </div>
            <span class="msg-time">{{ formatTime(m.created_at) }}</span>
          </div>
        </div>
      </TransitionGroup>

      <!-- Typing -->
      <div class="msg assistant" v-if="chatStore.streaming && !chatStore.messages.length">
        <div class="msg-avatar"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="16" height="16"><path d="M12 2a7 7 0 017 7c0 3-2 5.5-4 7l-3 3-3-3c-2-1.5-4-4-4-7a7 7 0 017-7z"/></svg></div>
        <div class="msg-body"><div class="msg-bubble assistant typing"><span></span><span></span><span></span></div></div>
      </div>
    </div>

    <!-- Tool Status -->
    <div class="tool-bar" v-if="toolStatus">
      <div class="tool-dot"></div>
      <span>{{ toolStatus }}</span>
    </div>

    <!-- Input -->
    <div class="input-area glass">
      <div class="tags-row">
        <button class="tag" v-for="t in quickTags" :key="t" @click="appendQuestion(t)">{{ t }}</button>
      </div>
      <div class="input-row">
        <input class="input-field chat-input" v-model="inputText" placeholder="请输入问题..." @keydown.enter="sendMessage" />
        <button class="send-btn" :class="{off:!canSend}" @click="sendMessage">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="20" height="20"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/></svg>
        </button>
      </div>
    </div>

    <!-- Profile Selector Modal -->
    <Transition name="modal">
      <div class="modal-bg" v-if="showProfileSelector" @click.self="showProfileSelector=false">
        <div class="modal-sheet glass">
          <div class="sheet-hdr">
            <span class="sheet-title">选择命盘</span>
            <span class="sheet-close" @click="showProfileSelector=false">✕</span>
          </div>
          <div class="sheet-body">
            <div class="sheet-item" v-for="p in profileStore.profiles" :key="p.id"
              :class="{active:selectedProfileId===p.id}" @click="selectProfile(p)"
            >
              <span class="si-name">{{ p.name || '未命名' }}</span>
              <span class="si-info">{{ p.birth_year }}年{{ p.birth_month }}月{{ p.birth_day }}日</span>
            </div>
            <div class="sheet-item" v-if="!profileStore.profiles.length">
              <span class="si-name" style="color:var(--ink-light)">暂无排盘记录</span>
            </div>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.page { min-height: 100vh; display: flex; flex-direction: column; z-index: 2; position: relative; }

/* ═══ Header ═══ */
.chat-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 12px 16px; margin: 8px; border-radius: var(--r-lg);
  position: sticky; top: 0; z-index: 10;
}
.hdr-back, .hdr-action { cursor: pointer; color: var(--ink-light); transition: color 0.2s; display: flex; }
.hdr-back:hover, .hdr-action:hover { color: var(--ink-deep); }
.hdr-title { font-family: var(--font-brush); font-size: 18px; letter-spacing: 4px; color: var(--ink-deep); transform: scaleY(1.1); transform-origin: center; }

/* ═══ Messages ═══ */
.msg-list { flex: 1; overflow-y: auto; padding: 12px 16px 8px; }

.welcome { text-align: center; padding: 60px 20px 20px; }
.welcome-seal {
  width: 64px; height: 64px; margin: 0 auto 16px;
  border: 2px solid var(--cinnabar); display: flex; align-items: center; justify-content: center;
  font-family: var(--font-seal); font-size: 28px; color: var(--cinnabar);
  animation: seal-stamp 0.6s var(--ease-ink) forwards;
}
.w-title { font-family: var(--font-brush); font-size: 28px; transform: scaleY(1.1); transform-origin: center; color: var(--ink-deep); letter-spacing: 8px; }
.w-desc { font-family: var(--font-body); font-size: 14px; color: var(--ink-light); margin: 8px 0 24px; }
.w-quick { display: flex; flex-direction: column; gap: 8px; }
.q-btn {
  background: rgba(0,0,0,0.02); border: 1px solid rgba(0,0,0,0.06);
  border-radius: var(--r-lg); padding: 14px 20px;
  color: var(--ink-heavy); font-family: var(--font-body); font-size: 14px;
  cursor: pointer; transition: all 0.3s var(--ease-ink);
  animation: stagger-in 0.4s var(--ease-ink) backwards; text-align: left;
}
.q-btn:hover { background: rgba(0,0,0,0.04); border-color: rgba(0,0,0,0.12); transform: translateY(-1px); box-shadow: var(--shadow-card); }

/* ═══ Message Bubbles ═══ */
.msg { display: flex; margin-bottom: 16px; animation: stagger-in 0.3s var(--ease-ink) backwards; }
.msg.user { flex-direction: row-reverse; }

.msg-avatar {
  width: 36px; height: 36px; border-radius: var(--r-md);
  background: rgba(0,0,0,0.03); border: 1px solid rgba(0,0,0,0.06);
  display: flex; align-items: center; justify-content: center;
  color: var(--ink-light); flex-shrink: 0;
}
.msg-body { max-width: 72%; margin: 0 10px; }

.msg-bubble {
  padding: 12px 16px; border-radius: var(--r-lg);
  font-size: 14px; line-height: 1.8; word-break: break-word;
  font-family: var(--font-body);
}
.msg-bubble.user {
  background: var(--ink-deep); color: var(--paper);
  border-top-right-radius: 4px;
}
.msg-bubble.assistant {
  background: rgba(255,255,255,0.7); border: 1px solid rgba(0,0,0,0.06);
  border-top-left-radius: 4px;
}
.msg-time { font-size: 10px; color: var(--ink-wash); margin-top: 4px; display: block; font-family: var(--font-body); }
.msg.user .msg-time { text-align: right; }

/* ═══ AI Content ═══ */
.ai-content :deep(p) { margin: 0 0 8px; }
.ai-content :deep(ul),.ai-content :deep(ol) { padding-left: 18px; margin: 0 0 8px; }
.ai-content :deep(blockquote) { border-left: 2px solid var(--ink-light); padding-left: 12px; margin: 8px 0; color: var(--ink-faint); }
.ai-content :deep(pre) { background: rgba(0,0,0,0.04); padding: 10px; border-radius: var(--r-md); overflow-x: auto; margin: 8px 0; }
.ai-content :deep(strong) { color: var(--ink-heavy); }

/* ═══ Typing Indicator ═══ */
.typing { display: flex; gap: 5px; padding: 4px 0; }
.typing span { width: 5px; height: 5px; border-radius: 50%; background: var(--ink-light); animation: typing-cursor 1.2s ease-in-out infinite; }
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }

/* ═══ Tool Status ═══ */
.tool-bar { display: flex; align-items: center; gap: 8px; justify-content: center; padding: 10px; animation: fade-in 0.3s; }
.tool-dot { width: 5px; height: 5px; border-radius: 50%; background: var(--gold-ink); animation: pulse-dot 1.5s infinite; }
.tool-bar span { font-size: 11px; color: var(--ink-light); font-family: var(--font-body); }

/* ═══ Input Area ═══ */
.input-area { padding: 10px 12px 14px; border-radius: var(--r-lg) var(--r-lg) 0 0; border-bottom: none; margin: 0 8px; }
.tags-row { display: flex; gap: 6px; overflow-x: auto; margin-bottom: 8px; padding-bottom: 4px; white-space: nowrap; }
.tag {
  background: rgba(0,0,0,0.02); border: 1px solid rgba(0,0,0,0.06);
  border-radius: var(--r-xl); padding: 4px 14px; font-size: 12px;
  color: var(--ink-light); cursor: pointer; flex-shrink: 0; transition: all 0.2s;
  font-family: var(--font-body);
}
.tag:hover { color: var(--ink-deep); border-color: rgba(0,0,0,0.15); background: rgba(0,0,0,0.04); }
.input-row { display: flex; gap: 8px; align-items: center; }
.chat-input { border-radius: var(--r-xl); padding: 12px 18px; }
.send-btn {
  width: 44px; height: 44px; border-radius: 50%; flex-shrink: 0;
  background: var(--ink-deep); color: var(--paper);
  border: none; cursor: pointer; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1); transition: all 0.3s var(--ease-ink);
}
.send-btn:hover { transform: scale(1.08); box-shadow: 0 4px 16px rgba(0,0,0,0.15); }
.send-btn.off { opacity: 0.25; cursor: not-allowed; transform: none; box-shadow: none; }

/* ═══ Modal ═══ */
.modal-bg { position: fixed; inset: 0; background: rgba(0,0,0,0.3); backdrop-filter: blur(4px); z-index: 200; display: flex; align-items: flex-end; }
.modal-sheet { width: 100%; border-radius: var(--r-lg) var(--r-lg) 0 0; max-height: 60vh; overflow: hidden; }
.sheet-hdr { display: flex; justify-content: space-between; align-items: center; padding: 16px 20px; border-bottom: 1px solid rgba(0,0,0,0.06); }
.sheet-title { font-family: var(--font-brush); font-size: 16px; letter-spacing: 2px; color: var(--ink-deep); transform: scaleY(1.1); transform-origin: center; }
.sheet-close { color: var(--ink-light); cursor: pointer; font-size: 16px; transition: color 0.2s; }
.sheet-close:hover { color: var(--cinnabar); }
.sheet-body { padding: 10px; max-height: 50vh; overflow-y: auto; }
.sheet-item {
  padding: 14px; border-radius: var(--r-md); margin-bottom: 6px; cursor: pointer;
  transition: all 0.2s; border: 1px solid transparent;
}
.sheet-item:hover { background: rgba(0,0,0,0.02); border-color: rgba(0,0,0,0.08); }
.sheet-item.active { background: rgba(0,0,0,0.04); border-color: rgba(0,0,0,0.12); }
.si-name { font-size: 15px; font-family: var(--font-body); }
.si-info { font-size: 12px; color: var(--ink-light); margin-top: 4px; display: block; font-family: var(--font-body); }

/* ═══ Transitions ═══ */
.modal-enter-active { transition: all 0.35s var(--ease-ink); }
.modal-leave-active { transition: all 0.25s ease-in; }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-from .modal-sheet, .modal-leave-to .modal-sheet { transform: translateY(100%); }

.msg-list-enter-active { transition: all 0.35s var(--ease-ink); }
.msg-list-leave-active { transition: all 0.2s ease-in; }
.msg-list-enter-from { opacity: 0; transform: translateY(12px); }
.msg-list-leave-to { opacity: 0; transform: translateX(-8px); }
</style>
