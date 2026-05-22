<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useProfileStore } from '../stores/profile'
import { calculateBazi } from '../api'
import CityPicker from '../components/CityPicker.vue'

const router = useRouter()
const userStore = useUserStore()
const profileStore = useProfileStore()

const form = ref({
  name: '', gender: '男', isLunar: false,
  year: new Date().getFullYear(), month: new Date().getMonth() + 1, day: new Date().getDate(),
  hour: 12, minute: 0, birthPlace: '', longitude: '116.4074', latitude: '39.9042',
})
const dateStr = computed(() => `${form.value.year}-${String(form.value.month).padStart(2,'0')}-${String(form.value.day).padStart(2,'0')}`)
const timeStr = computed(() => `${String(form.value.hour).padStart(2,'0')}:${String(form.value.minute).padStart(2,'0')}`)
const showAdvanced = ref(false)
const showCityPicker = ref(false)
const submitting = ref(false)

function onDateChange(e: Event) { const v=(e.target as HTMLInputElement).value.split('-').map(Number); form.value.year=v[0]; form.value.month=v[1]; form.value.day=v[2]; }
function onTimeChange(e: Event) { const v=(e.target as HTMLInputElement).value.split(':').map(Number); form.value.hour=v[0]; form.value.minute=v[1]; }
function selectCity(c: {name:string;longitude:number;latitude:number}) {
  form.value.birthPlace = c.name
  form.value.longitude = String(c.longitude)
  form.value.latitude = String(c.latitude)
  showCityPicker.value = false
}

async function handleLogin() { try { await userStore.loginDev() } catch(e) { console.error(e) } }

async function handleSubmit() {
  if (!form.value.birthPlace) { alert('请选择出生地点'); return }
  submitting.value = true
  try {
    const result = await calculateBazi({
      year: form.value.year, month: form.value.month, day: form.value.day,
      hour: form.value.hour, minute: form.value.minute,
      longitude: parseFloat(form.value.longitude), latitude: parseFloat(form.value.latitude),
      gender: form.value.gender, is_lunar: form.value.isLunar,
    })
    profileStore.setBaziResult(result)
    if (userStore.isLoggedIn) {
      try {
        const p = await profileStore.addProfile({
          name: form.value.name || undefined, gender: form.value.gender,
          birth_year: form.value.year, birth_month: form.value.month, birth_day: form.value.day,
          birth_hour: form.value.hour, birth_minute: form.value.minute,
          birth_longitude: form.value.longitude, birth_latitude: form.value.latitude,
          birth_place: form.value.birthPlace, is_lunar: form.value.isLunar,
        })
        profileStore.selectProfile(p)
      } catch(e) { console.error(e) }
    }
    router.push('/chart')
  } catch(e) { console.error(e); alert('排盘失败，请重试') }
  finally { submitting.value = false }
}
</script>

<template>
  <div class="page">
    <!-- Hero -->
    <header class="hero">
      <div class="hero-seal">
        <span class="seal-char">卦</span>
      </div>
      <h1 class="hero-title shoujin">灵犀古籍</h1>
      <div class="hero-sub">天行有常 · 周而复始</div>
      <div class="hero-divider">
        <span class="line"></span>
        <span class="dot">◆</span>
        <span class="line"></span>
      </div>
    </header>

    <!-- Form Card -->
    <div class="glass form-card">
      <div class="form-header">
        <span class="header-line"></span>
        <span class="header-text shoujin">八字排盘</span>
        <span class="header-line"></span>
      </div>
      <div class="form-grid">
        <div class="field" style="animation: stagger-in 0.5s var(--ease-ink) 0.1s backwards">
          <label class="field-label">称呼</label>
          <input class="input-field" v-model="form.name" placeholder="选填" />
        </div>
        <div class="field" style="animation: stagger-in 0.5s var(--ease-ink) 0.15s backwards">
          <label class="field-label">性别</label>
          <div class="toggle-group">
            <button class="tgl" :class="{on:form.gender==='男'}" @click="form.gender='男'">男</button>
            <button class="tgl" :class="{on:form.gender==='女'}" @click="form.gender='女'">女</button>
          </div>
        </div>
        <div class="field" style="animation: stagger-in 0.5s var(--ease-ink) 0.2s backwards">
          <label class="field-label">出生日期</label>
          <input class="input-field" type="date" :value="dateStr" @change="onDateChange" />
        </div>
        <div class="field" style="animation: stagger-in 0.5s var(--ease-ink) 0.25s backwards">
          <label class="field-label">出生时间</label>
          <input class="input-field" type="time" :value="timeStr" @change="onTimeChange" />
        </div>
        <div class="field" style="animation: stagger-in 0.5s var(--ease-ink) 0.3s backwards">
          <label class="field-label">出生地点</label>
          <div class="loc-trigger" @click="showCityPicker=true">
            <span :class="form.birthPlace ? 'loc-val' : 'loc-ph'">{{ form.birthPlace || '选择出生地点' }}</span>
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" width="16" height="16"><path d="M9 18l6-6-6-6"/></svg>
          </div>
        </div>

        <Transition name="expand">
          <div v-if="showAdvanced" class="adv-fields">
            <div class="field">
              <label class="field-label">经度</label>
              <input class="input-field" v-model="form.longitude" placeholder="116.4074" />
            </div>
            <div class="field">
              <label class="field-label">纬度</label>
              <input class="input-field" v-model="form.latitude" placeholder="39.9042" />
            </div>
            <div class="field">
              <label class="field-label">历法</label>
              <div class="toggle-group">
                <button class="tgl" :class="{on:!form.isLunar}" @click="form.isLunar=false">公历</button>
                <button class="tgl" :class="{on:form.isLunar}" @click="form.isLunar=true">农历</button>
              </div>
            </div>
          </div>
        </Transition>
      </div>
      <div class="adv-toggle" @click="showAdvanced=!showAdvanced">
        <span>{{ showAdvanced ? '收起' : '高级选项' }}</span>
        <span class="adv-icon">{{ showAdvanced ? '−' : '+' }}</span>
      </div>
    </div>

    <button class="btn-primary submit-btn" @click="handleSubmit" :disabled="submitting" style="animation: stagger-in 0.5s var(--ease-ink) 0.4s backwards">
      <span v-if="submitting" class="loading-dots">推演中<span class="dots">...</span></span>
      <span v-else>推 演</span>
    </button>

    <div class="login-tip" v-if="!userStore.isLoggedIn" style="animation: stagger-in 0.5s var(--ease-ink) 0.5s backwards">
      <span class="login-link" @click="handleLogin">登录以保存排盘记录</span>
    </div>

    <!-- City Picker -->
    <CityPicker v-if="showCityPicker" @select="selectCity" @close="showCityPicker=false" />
  </div>
</template>

<style scoped>
.page { min-height: 100vh; padding: 20px 16px 120px; position: relative; overflow-y: auto; z-index: 2; }

/* ═══ Hero ═══ */
.hero {
  text-align: center; padding: 24px 0 20px; position: relative; z-index: 3;
}
.hero-seal {
  width: 72px; height: 72px; margin: 0 auto 16px;
  border: 2px solid var(--cinnabar);
  display: flex; align-items: center; justify-content: center;
  animation: seal-stamp 0.6s var(--ease-ink) forwards;
  position: relative;
}
.hero-seal::before {
  content: '';
  position: absolute; inset: 3px;
  border: 1px solid var(--cinnabar-light);
  opacity: 0.4;
}
.seal-char {
  font-family: var(--font-seal); font-size: 36px;
  color: var(--cinnabar);
  line-height: 1;
}
.hero-title {
  font-family: var(--font-brush); font-size: 40px;
  color: var(--ink-deep); letter-spacing: 16px;
  margin-bottom: 8px;
}
.hero-sub {
  font-family: var(--font-seal); font-size: 13px;
  color: var(--ink-light); letter-spacing: 6px;
}
.hero-divider {
  display: flex; align-items: center; justify-content: center;
  gap: 12px; margin-top: 20px;
}
.hero-divider .line {
  width: 40px; height: 1px;
  background: linear-gradient(90deg, transparent, var(--ink-wash));
}
.hero-divider .dot {
  font-size: 6px; color: var(--ink-wash);
}
.hero-divider .line:last-child {
  background: linear-gradient(90deg, var(--ink-wash), transparent);
}

/* ═══ Form Card ═══ */
.form-card {
  padding: 24px 20px; margin-bottom: 24px; z-index: 3;
}
.form-header {
  display: flex; align-items: center; gap: 12px;
  margin-bottom: 20px;
}
.header-line {
  flex: 1; height: 1px;
  background: linear-gradient(90deg, transparent, rgba(0,0,0,0.08), transparent);
}
.header-text {
  font-family: var(--font-brush); font-size: 16px;
  color: var(--ink-heavy); letter-spacing: 4px;
  white-space: nowrap;
}
.form-grid { display: flex; flex-direction: column; gap: 16px; position: relative; z-index: 3; }

.field {}
.field-label {
  font-family: var(--font-body); font-size: 12px;
  color: var(--ink-light); letter-spacing: 2px;
  margin-bottom: 6px; display: block;
}

/* ═══ Toggle Buttons ═══ */
.toggle-group { display: flex; gap: 8px; }
.tgl {
  flex: 1; background: rgba(0,0,0,0.02);
  border: 1px solid rgba(0,0,0,0.06);
  border-radius: var(--r-md); padding: 12px;
  text-align: center;
  color: var(--ink-wash); font-family: var(--font-body); font-size: 14px;
  cursor: pointer; transition: all 0.3s var(--ease-ink);
}
.tgl.on {
  background: var(--ink-deep); border-color: var(--ink-deep);
  color: var(--paper);
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

/* ═══ Location Trigger ═══ */
.loc-trigger {
  display: flex; align-items: center; justify-content: space-between;
  background: rgba(0,0,0,0.02); border: 1px solid rgba(0,0,0,0.06);
  border-radius: var(--r-md); padding: 14px 18px; cursor: pointer;
  transition: all 0.3s var(--ease-ink);
}
.loc-trigger:hover { border-color: rgba(0,0,0,0.12); }
.loc-val { color: var(--ink-deep); }
.loc-ph { color: var(--ink-wash); }

/* ═══ Advanced ═══ */
.adv-fields { display: flex; flex-direction: column; gap: 16px; }
.adv-toggle {
  display: flex; align-items: center; justify-content: center; gap: 6px;
  margin-top: 16px; padding-top: 16px;
  border-top: 1px solid rgba(0,0,0,0.05);
  color: var(--ink-wash); font-size: 12px;
  cursor: pointer; transition: color 0.2s;
  font-family: var(--font-body);
}
.adv-toggle:hover { color: var(--ink-medium); }
.adv-icon { font-size: 14px; }

/* ═══ Expand Transition ═══ */
.expand-enter-active { transition: all 0.4s var(--ease-ink); }
.expand-leave-active { transition: all 0.25s ease-in; }
.expand-enter-from, .expand-leave-to { opacity: 0; max-height: 0; transform: translateY(-8px); }
.expand-enter-to, .expand-leave-from { opacity: 1; max-height: 400px; transform: translateY(0); }

/* ═══ Submit ═══ */
.submit-btn { width: 100%; position: relative; z-index: 3; }
.loading-dots .dots { animation: typing-cursor 1s step-end infinite; }

.login-tip { text-align: center; margin-top: 16px; position: relative; z-index: 3; }
.login-link {
  font-size: 13px; color: var(--ink-wash);
  cursor: pointer; transition: color 0.2s;
  font-family: var(--font-body);
}
.login-link:hover { color: var(--ink-medium); }
</style>
