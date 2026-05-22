<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useProfileStore } from '../stores/profile'
import type { BaziResult, PillarData } from '../api'

const router = useRouter()
const profileStore = useProfileStore()
const baziResult = computed<BaziResult | null>(() => profileStore.currentBazi)

const pillars = computed<PillarData[]>(() => {
  if (!baziResult.value) return []
  return [baziResult.value.four_pillars.year, baziResult.value.four_pillars.month, baziResult.value.four_pillars.day, baziResult.value.four_pillars.hour]
})
const pillarLabels: Record<string,string> = { year:'年柱', month:'月柱', day:'日柱', hour:'时柱' }
const wuxingOrder = ['金','木','水','火','土']
const wxColors: Record<string,string> = { '金':'var(--wx-metal)','木':'var(--wx-wood)','水':'var(--wx-water)','火':'var(--wx-fire)','土':'var(--wx-earth)' }
function getWxColor(w:string) { return wxColors[w]||'var(--ink-deep)' }
function getBarWidth(w:string) { if(!baziResult.value) return '0%'; return `${((baziResult.value.wuxing_count[w]||0)/8)*100}%` }
function goChat() { router.push('/chat') }
function goBack() { router.push('/') }
</script>

<template>
  <div class="page">
    <div class="empty" v-if="!baziResult">
      <div class="empty-seal">空</div>
      <p class="empty-text">暂无命盘数据</p>
      <button class="btn-primary" @click="goBack">开始排盘</button>
    </div>

    <div class="content" v-if="baziResult">
      <!-- ═══ Four Pillars ═══ -->
      <div class="glass card-pillars" style="animation: stagger-in 0.5s var(--ease-ink) 0.05s backwards">
        <div class="card-title">四柱八字</div>
        <div class="pillars-grid">
          <div class="pillar-col" v-for="(label,idx) in ['年柱','月柱','日柱','时柱']" :key="label"
            :style="{ animationDelay: `${0.1 + idx*0.08}s` }"
          >
            <div class="pillar-label">{{ label }}</div>
            <div class="pillar-char gan" :style="{ color: getWxColor(pillars[idx].wuxing.gan) }">{{ pillars[idx].gan }}</div>
            <div class="pillar-divider"></div>
            <div class="pillar-char zhi" :style="{ color: getWxColor(pillars[idx].wuxing.zhi) }">{{ pillars[idx].zhi }}</div>
            <div class="canggan">{{ pillars[idx].canggan.join(' ') }}</div>
          </div>
        </div>
      </div>

      <!-- ═══ Day Master ═══ -->
      <div class="glass card-dm" style="animation: stagger-in 0.5s var(--ease-ink) 0.15s backwards">
        <div class="card-title">日主</div>
        <div class="dm-visual">
          <div class="dm-ink-wash" :style="{ background: `radial-gradient(circle, ${getWxColor(baziResult.day_master.wuxing)}10 0%, transparent 70%)` }"></div>
          <span class="dm-gan" :style="{ color: getWxColor(baziResult.day_master.wuxing) }">{{ baziResult.day_master.gan }}</span>
          <span class="dm-label">{{ baziResult.day_master.wuxing }}命</span>
        </div>
      </div>

      <!-- ═══ ShiShen ═══ -->
      <div class="glass" style="padding:20px; margin-bottom:14px; animation: stagger-in 0.5s var(--ease-ink) 0.25s backwards">
        <div class="card-title">十神配置</div>
        <div class="ss-grid">
          <div class="ss-cell" v-for="(s,key) in baziResult.shishen" :key="key">
            <span class="ss-label">{{ pillarLabels[key as string] || key }}</span>
            <span class="ss-val">{{ s }}</span>
          </div>
        </div>
      </div>

      <!-- ═══ WuXing ═══ -->
      <div class="glass" style="padding:20px; margin-bottom:14px; animation: stagger-in 0.5s var(--ease-ink) 0.35s backwards">
        <div class="card-title">五行分布</div>
        <div class="wx-bars">
          <div class="wx-bar" v-for="(w,i) in wuxingOrder" :key="w" :style="{ animationDelay: `${0.4+i*0.06}s` }">
            <div class="wx-meta">
              <span class="wx-name" :style="{ color: getWxColor(w) }">{{ w }}</span>
              <span class="wx-cnt">{{ baziResult.wuxing_count[w]||0 }}</span>
            </div>
            <div class="bar-track">
              <div class="bar-fill" :style="{ width: getBarWidth(w), background: getWxColor(w) }"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- ═══ DaYun ═══ -->
      <div class="glass" style="padding:20px; margin-bottom:14px; animation: stagger-in 0.5s var(--ease-ink) 0.45s backwards" v-if="baziResult.dayun?.length">
        <div class="card-title">大运流年</div>
        <div class="dayun-track">
          <div class="track-line"></div>
          <div class="dayun-node" v-for="(dy,i) in baziResult.dayun" :key="i">
            <div class="node-gz">{{ dy.gan_zhi }}</div>
            <div class="node-dot" :class="{ first: i===0 }"></div>
            <div class="node-age">{{ dy.start_age }}岁</div>
          </div>
        </div>
      </div>

      <!-- ═══ Actions ═══ -->
      <div class="actions">
        <button class="btn-primary act-chat" @click="goChat">求解疑惑</button>
        <button class="btn-secondary" @click="goBack">重新排盘</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page { min-height: 100vh; padding: 16px 16px 120px; overflow-y: auto; z-index: 2; position: relative; }

/* ═══ Empty ═══ */
.empty { text-align: center; padding: 80px 20px; }
.empty-seal {
  width: 80px; height: 80px; margin: 0 auto 20px;
  border: 2px solid var(--ink-wash); display: flex; align-items: center; justify-content: center;
  font-family: var(--font-seal); font-size: 36px; color: var(--ink-wash);
}
.empty-text { color: var(--ink-light); margin-bottom: 24px; font-family: var(--font-body); }

/* ═══ Four Pillars ═══ */
.card-pillars { padding: 20px; margin-bottom: 14px; }
.pillars-grid { display: flex; justify-content: center; gap: 4px; position: relative; z-index: 3; }
.pillar-col {
  display: flex; flex-direction: column; align-items: center; gap: 4px;
  padding: 12px 8px; border-radius: var(--r-md);
  transition: all 0.3s var(--ease-ink);
  animation: stagger-in 0.5s var(--ease-ink) backwards;
}
.pillar-col:hover { background: rgba(0,0,0,0.02); transform: translateY(-2px); }
.pillar-label { font-family: var(--font-body); font-size: 11px; color: var(--ink-light); letter-spacing: 1px; }
.pillar-char {
  font-family: var(--font-brush); font-size: 42px; font-weight: bold; line-height: 1.2;
  transition: all 0.3s;
}
.pillar-char:hover { transform: scale(1.08); }
.pillar-divider {
  width: 24px; height: 1px;
  background: linear-gradient(90deg, transparent, var(--ink-wash), transparent);
}
.canggan { font-size: 10px; color: var(--ink-light); font-family: var(--font-body); margin-top: 2px; }

/* ═══ Day Master ═══ */
.card-dm { padding: 20px; margin-bottom: 14px; }
.dm-visual { display: flex; flex-direction: column; align-items: center; position: relative; padding: 20px 0; }
.dm-ink-wash {
  position: absolute; width: 120px; height: 120px; border-radius: 50%;
  animation: breathe 4s ease-in-out infinite;
}
.dm-gan {
  font-family: var(--font-brush); font-size: 64px; line-height: 1;
  position: relative; z-index: 2;
}
.dm-label { font-family: var(--font-body); font-size: 14px; color: var(--ink-light); letter-spacing: 3px; margin-top: 8px; z-index: 2; }

/* ═══ ShiShen ═══ */
.ss-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; position: relative; z-index: 3; }
.ss-cell {
  text-align: center; padding: 12px 4px;
  background: rgba(0,0,0,0.02); border: 1px solid rgba(0,0,0,0.04);
  border-radius: var(--r-md); transition: all 0.3s var(--ease-ink);
}
.ss-cell:hover { background: rgba(0,0,0,0.04); transform: translateY(-2px); box-shadow: var(--shadow-card); }
.ss-label { display: block; font-size: 10px; color: var(--ink-light); font-family: var(--font-body); }
.ss-val { display: block; font-size: 13px; margin-top: 4px; color: var(--ink-deep); font-family: var(--font-body); }

/* ═══ WuXing Bars ═══ */
.wx-bars { display: flex; flex-direction: column; gap: 12px; position: relative; z-index: 3; }
.wx-bar { animation: stagger-in 0.4s var(--ease-ink) backwards; }
.wx-meta { display: flex; justify-content: space-between; margin-bottom: 5px; }
.wx-name { font-size: 13px; font-weight: 500; font-family: var(--font-body); }
.wx-cnt { font-size: 12px; color: var(--ink-light); font-family: var(--font-body); }
.bar-track { height: 4px; background: rgba(0,0,0,0.04); border-radius: 2px; overflow: hidden; }
.bar-fill {
  height: 100%; border-radius: 2px;
  transition: width 1.2s var(--ease-ink);
}

/* ═══ DaYun ═══ */
.dayun-track { position: relative; display: flex; gap: 14px; overflow-x: auto; padding: 20px 0 8px; }
.track-line { position: absolute; top: 44px; left: 0; right: 0; height: 1px; background: linear-gradient(90deg, var(--ink-wash), transparent); opacity: 0.3; }
.dayun-node { display: flex; flex-direction: column; align-items: center; gap: 5px; min-width: 54px; position: relative; z-index: 1; }
.node-dot {
  width: 6px; height: 6px; border-radius: 50%; background: var(--ink-light);
  transition: all 0.3s;
}
.node-dot.first { background: var(--cinnabar); box-shadow: 0 0 6px var(--cinnabar-glow); animation: pulse-dot 2s infinite; }
.node-gz { font-family: var(--font-brush); font-size: 16px; transform: scaleY(1.1); transform-origin: center; color: var(--ink-heavy); }
.node-age { font-family: var(--font-body); font-size: 10px; color: var(--ink-light); }

/* ═══ Actions ═══ */
.actions { margin-top: 24px; display: flex; gap: 10px; }
.act-chat { flex: 2; display: flex; align-items: center; justify-content: center; gap: 8px; }
.btn-secondary { flex: 1; }
</style>
