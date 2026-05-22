<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useProfileStore } from '../stores/profile'
import type { Profile, BaziResult } from '../api'

const router = useRouter()
const userStore = useUserStore()
const profileStore = useProfileStore()
const showDeleteModal = ref(false)
const deletingProfile = ref<Profile|null>(null)

function formatDate(p:Profile) { return `${p.birth_year}年${p.birth_month}月${p.birth_day}日 (${p.is_lunar?'农历':'公历'})` }
function formatTime(p:Profile) { return `${p.birth_hour.toString().padStart(2,'0')}:${p.birth_minute.toString().padStart(2,'0')}` }
function formatBazi(b:BaziResult) { const p=b.four_pillars; return `${p.year.gan_zhi} ${p.month.gan_zhi} ${p.day.gan_zhi} ${p.hour.gan_zhi}` }

async function handleLogin() { try { await userStore.loginDev(); await profileStore.loadProfiles() } catch{ alert('登录失败') } }
function selectProfile(p:Profile) { profileStore.selectProfile(p) }
function viewChart(p:Profile) { profileStore.selectProfile(p); router.push('/chart') }
function goCreate() { router.push('/') }
function confirmDelete(p:Profile) { deletingProfile.value=p; showDeleteModal.value=true }
async function doDelete() {
  if(!deletingProfile.value) return
  try { await profileStore.removeProfile(deletingProfile.value.id); showDeleteModal.value=false; deletingProfile.value=null }
  catch{ alert('删除失败') }
}

onMounted(async()=>{ userStore.checkLogin(); if(userStore.isLoggedIn) await profileStore.loadProfiles() })
</script>

<template>
  <div class="page">
    <div class="login-required" v-if="!userStore.isLoggedIn">
      <div class="lr-seal">卦</div>
      <h2 class="lr-title">请先登录</h2>
      <p class="lr-desc">登录后可保存和管理档案</p>
      <button class="btn-primary" @click="handleLogin">登录</button>
    </div>

    <div class="content" v-if="userStore.isLoggedIn">
      <div class="header" style="animation: stagger-in 0.4s var(--ease-ink) backwards">
        <h1 class="page-title">我的档案</h1>
        <span class="count">共 {{ profileStore.profiles.length }} 条</span>
      </div>

      <div class="loading" v-if="profileStore.loading">
        <div class="ld-spinner"></div>
        <span class="ld-text">加载中</span>
      </div>

      <div class="empty" v-if="!profileStore.loading && profileStore.profiles.length===0">
        <div class="empty-seal">空</div>
        <p>暂无档案</p>
        <button class="btn-primary" @click="goCreate">创建档案</button>
      </div>

      <div class="card-list" v-if="!profileStore.loading && profileStore.profiles.length>0">
        <div
          v-for="(p,idx) in profileStore.profiles" :key="p.id"
          class="glass profile-card"
          :style="{ animationDelay: `${idx*0.1}s` }"
          @click="selectProfile(p)"
        >
          <div class="pc-header">
            <span class="pc-name">{{ p.name||'未命名' }}</span>
            <span class="pc-gender">{{ p.gender }}</span>
          </div>
          <div class="pc-body">
            <div class="pc-row"><span class="pc-label">出生日期</span><span>{{ formatDate(p) }}</span></div>
            <div class="pc-row"><span class="pc-label">出生时间</span><span>{{ formatTime(p) }}</span></div>
            <div class="pc-row" v-if="p.birth_place"><span class="pc-label">出生地点</span><span>{{ p.birth_place }}</span></div>
            <div class="pc-row" v-if="p.bazi_cache"><span class="pc-label">八字</span><span class="pc-bazi">{{ formatBazi(p.bazi_cache) }}</span></div>
          </div>
          <div class="pc-footer">
            <button class="pc-btn view" @click.stop="viewChart(p)">查看命盘</button>
            <button class="pc-btn del" @click.stop="confirmDelete(p)">删除</button>
          </div>
        </div>
      </div>

      <div class="create-card" @click="goCreate" style="animation: stagger-in 0.5s var(--ease-ink) 0.3s backwards">
        <div class="create-plus">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="20" height="20"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
        </div>
        <span>创建新档案</span>
      </div>
    </div>

    <!-- Delete Modal -->
    <Transition name="modal">
      <div class="modal-bg" v-if="showDeleteModal" @click.self="showDeleteModal=false">
        <div class="modal-box glass" @click.stop>
          <h3 class="mb-title">确认删除</h3>
          <p class="mb-desc">删除后无法恢复，是否确认？</p>
          <div class="mb-btns">
            <button class="btn-secondary" @click="showDeleteModal=false">取消</button>
            <button class="btn-primary" @click="doDelete" style="padding:12px 24px;font-size:14px">确认删除</button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.page { min-height:100vh; padding:16px 16px 120px; position:relative; z-index:2; overflow-y:auto; }

.login-required { display:flex; flex-direction:column; align-items:center; justify-content:center; padding:100px 0; animation:fade-in 0.6s var(--ease-ink); }
.lr-seal {
  width: 72px; height: 72px; margin-bottom: 16px;
  border: 2px solid var(--cinnabar); display: flex; align-items: center; justify-content: center;
  font-family: var(--font-seal); font-size: 32px; color: var(--cinnabar);
  animation: seal-stamp 0.6s var(--ease-ink) forwards;
}
.lr-title { font-family: var(--font-brush); font-size: 22px; color: var(--ink-deep); letter-spacing: 4px; transform: scaleY(1.1); transform-origin: center; }
.lr-desc { font-family: var(--font-body); font-size: 14px; color: var(--ink-light); margin: 8px 0 20px; }

.header { display:flex; justify-content:space-between; align-items:center; margin-bottom:16px; }
.page-title { font-family: var(--font-brush); font-size: 22px; letter-spacing: 4px; color: var(--ink-deep); transform: scaleY(1.1); transform-origin: center; }
.count { font-family: var(--font-body); font-size: 12px; color: var(--ink-light); letter-spacing: 1px; }

.loading { display:flex; flex-direction:column; align-items:center; padding:60px; gap:12px; }
.ld-spinner {
  width: 24px; height: 24px; border: 2px solid rgba(0,0,0,0.08); border-top-color: var(--ink-heavy);
  border-radius: 50%; animation: spin-slow 0.8s linear infinite;
}
.ld-text { font-family: var(--font-body); font-size: 12px; color: var(--ink-light); animation: pulse-dot 2s infinite; }

.empty { display:flex; flex-direction:column; align-items:center; padding:50px 0; animation:fade-in 0.6s; }
.empty-seal {
  width: 64px; height: 64px; margin-bottom: 12px;
  border: 2px solid var(--ink-wash); display: flex; align-items: center; justify-content: center;
  font-family: var(--font-seal); font-size: 28px; color: var(--ink-wash);
}
.empty p { color: var(--ink-light); margin-bottom: 16px; font-family: var(--font-body); font-size: 14px; }

.card-list { display:flex; flex-direction:column; gap:10px; }
.profile-card {
  padding: 16px; cursor: pointer;
  will-change: transform; animation: stagger-in 0.5s var(--ease-ink) backwards;
}
.profile-card:hover { box-shadow: var(--shadow-float); }

.pc-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; position:relative; z-index:3; }
.pc-name { font-family: var(--font-body); font-size: 16px; font-weight: 500; color: var(--ink-deep); }
.pc-gender {
  font-family: var(--font-body); font-size: 11px; color: var(--ink-medium);
  background: rgba(0,0,0,0.04); padding: 3px 10px; border-radius: var(--r-xl);
}
.pc-body { position:relative; z-index:3; }
.pc-row { display:flex; justify-content:space-between; padding:3px 0; font-size:12px; font-family: var(--font-body); color: var(--ink-heavy); }
.pc-label { color: var(--ink-light); }
.pc-bazi { color: var(--ink-deep); font-weight: 600; letter-spacing: 1px; }

.pc-footer { display:flex; gap:8px; margin-top:12px; padding-top:12px; border-top:1px solid rgba(0,0,0,0.05); position:relative; z-index:3; }
.pc-btn {
  flex:1; background:rgba(0,0,0,0.02); color:var(--ink-medium);
  border:1px solid rgba(0,0,0,0.06); border-radius:var(--r-xl);
  padding:8px; font-size:12px; cursor:pointer; transition:all 0.2s;
  font-family: var(--font-body);
}
.pc-btn:hover { background:rgba(0,0,0,0.06); color:var(--ink-deep); transform:translateY(-1px); }
.pc-btn.del { color:var(--cinnabar); border-color: rgba(194,58,43,0.1); }
.pc-btn.del:hover { background:var(--cinnabar-wash); }

.create-card {
  display:flex; align-items:center; justify-content:center; gap:10px;
  margin-top:12px; padding:18px;
  border:1px dashed rgba(0,0,0,0.1); border-radius:var(--r-lg);
  color:var(--ink-light); font-size:14px; cursor:pointer;
  transition:all 0.3s var(--ease-ink);
  font-family: var(--font-body);
}
.create-card:hover { border-color:rgba(0,0,0,0.2); color:var(--ink-deep); background:rgba(0,0,0,0.02); }
.create-plus { color:var(--ink-medium); display:flex; }

.modal-bg { position:fixed; inset:0; background:rgba(0,0,0,0.2); backdrop-filter:blur(4px); z-index:200; display:flex; align-items:center; justify-content:center; }
.modal-box { padding:24px; width:85%; max-width:340px; text-align:center; }
.mb-title { font-family: var(--font-brush); font-size: 18px; margin-bottom: 8px; color: var(--ink-deep); letter-spacing: 2px; transform: scaleY(1.1); transform-origin: center; }
.mb-desc { font-family: var(--font-body); font-size: 14px; color: var(--ink-light); margin-bottom: 20px; }
.mb-btns { display:flex; gap:10px; }
.mb-btns .btn-secondary { flex:1; }
.mb-btns .btn-primary { flex:1; }

.modal-enter-active { transition:all 0.3s var(--ease-ink); }
.modal-leave-active { transition:all 0.2s ease-in; }
.modal-enter-from, .modal-leave-to { opacity:0; }
.modal-enter-from .modal-box { transform:scale(0.95) translateY(8px); }
.modal-leave-to .modal-box { transform:scale(0.98); }
</style>
