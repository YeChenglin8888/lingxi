<script setup lang="ts">
import { onMounted, onUnmounted, computed, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from './stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const activeTab = computed(() => route.path)

const tabs = [
  { path: '/', label: '排盘', icon: 'compass' },
  { path: '/chat', label: '解惑', icon: 'chat' },
  { path: '/profile', label: '档案', icon: 'grid' },
]

const rippleEffect = ref<{id:number;x:number;y:number}[]>([])
let rippleId = 0

function navigateTo(path: string, e: MouseEvent) {
  const rect = (e.currentTarget as HTMLElement).getBoundingClientRect()
  const x = e.clientX - rect.left
  const y = e.clientY - rect.top
  const id = rippleId++
  rippleEffect.value.push({ id, x, y })
  setTimeout(() => { rippleEffect.value = rippleEffect.value.filter(r => r.id !== id) }, 600)
  if (route.path !== path) router.push(path)
}

/* ═══════════════════════════════════════════
   Ink Particle Engine — 水墨粒子
   ═══════════════════════════════════════════ */
let animFrame = 0

interface Particle {
  x: number; y: number; vx: number; vy: number
  r: number; alpha: number; life: number; maxLife: number
  type: 'dot' | 'wash' | 'seal'
}

function initParticles() {
  const canvas = document.getElementById('ink-canvas') as HTMLCanvasElement
  if (!canvas) return
  const ctx = canvas.getContext('2d')!
  let W = 0, H = 0
  const particles: Particle[] = []
  const MAX = 35

  function resize() {
    W = canvas.width = window.innerWidth
    H = canvas.height = window.innerHeight
  }
  resize()
  window.addEventListener('resize', resize)

  function spawn(type: Particle['type'] = 'dot'): Particle {
    return {
      x: Math.random() * W,
      y: Math.random() * H,
      vx: (Math.random() - 0.5) * 0.15,
      vy: -(0.1 + Math.random() * 0.3),
      r: type === 'wash' ? 8 + Math.random() * 20 : 1 + Math.random() * 3,
      alpha: 0,
      life: 0,
      maxLife: 300 + Math.random() * 400,
      type,
    }
  }

  for (let i = 0; i < 15; i++) {
    const p = spawn(i % 6 === 0 ? 'wash' : 'dot')
    p.life = Math.random() * p.maxLife
    p.alpha = Math.random() * 0.3
    particles.push(p)
  }

  function draw() {
    ctx.clearRect(0, 0, W, H)

    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i]
      p.life++
      p.x += p.vx
      p.y += p.vy

      const progress = p.life / p.maxLife
      if (progress < 0.15) p.alpha = (progress / 0.15) * (p.type === 'wash' ? 0.04 : 0.15)
      else if (progress > 0.75) p.alpha = ((1 - progress) / 0.25) * (p.type === 'wash' ? 0.04 : 0.15)
      else p.alpha = p.type === 'wash' ? 0.04 : 0.15

      if (p.life > p.maxLife || p.y < -40 || p.x < -40 || p.x > W + 40) {
        particles.splice(i, 1)
        continue
      }

      ctx.save()
      ctx.globalAlpha = p.alpha

      if (p.type === 'dot') {
        // 墨点 — 柔和晕染
        const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r * 4)
        grad.addColorStop(0, 'rgba(26,26,26,0.6)')
        grad.addColorStop(0.5, 'rgba(26,26,26,0.2)')
        grad.addColorStop(1, 'transparent')
        ctx.fillStyle = grad
        ctx.beginPath()
        ctx.arc(p.x, p.y, p.r * 4, 0, Math.PI * 2)
        ctx.fill()
      } else if (p.type === 'wash') {
        // 水墨渲染 — 大面积淡墨
        const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, p.r)
        grad.addColorStop(0, 'rgba(26,26,26,0.06)')
        grad.addColorStop(0.6, 'rgba(26,26,26,0.02)')
        grad.addColorStop(1, 'transparent')
        ctx.fillStyle = grad
        ctx.beginPath()
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2)
        ctx.fill()
      }

      ctx.restore()
    }

    while (particles.length < MAX) {
      particles.push(spawn(Math.random() < 0.8 ? 'dot' : 'wash'))
    }

    animFrame = requestAnimationFrame(draw)
  }

  animFrame = requestAnimationFrame(draw)

  return () => {
    cancelAnimationFrame(animFrame)
    window.removeEventListener('resize', resize)
  }
}

let cleanup: (() => void) | undefined

onMounted(() => {
  userStore.checkLogin()
  cleanup = initParticles()
})

onUnmounted(() => {
  if (cleanup) cleanup()
})
</script>

<template>
  <div class="app-shell">
    <!-- ═══ Ink Background ═══ -->
    <canvas id="ink-canvas"></canvas>

    <!-- ═══ 宣纸底纹 ═══ -->
    <div class="paper-texture"></div>

    <!-- ═══ Main Content ═══ -->
    <router-view class="app-main" v-slot="{ Component }">
      <Transition name="page" mode="out-in">
        <component :is="Component" />
      </Transition>
    </router-view>

    <!-- ═══ Tab Bar ═══ -->
    <nav class="tab-bar">
      <div class="tab-bar__inner">
        <!-- Sliding indicator -->
        <div
          class="tab-indicator"
          :style="{ left: tabs.findIndex(t => t.path === activeTab) === -1 ? '0' : (tabs.findIndex(t => t.path === activeTab) * 33.33) + '%' }"
        ></div>

        <div
          v-for="tab in tabs" :key="tab.path"
          class="tab-item" :class="{ active: activeTab === tab.path }"
          @click="navigateTo(tab.path, $event)"
        >
          <!-- Ripples -->
          <div
            v-for="r in rippleEffect" :key="r.id"
            class="ripple-circle"
            :style="{ left: r.x + 'px', top: r.y + 'px' }"
          ></div>

          <div class="tab-icon">
            <svg v-if="tab.icon==='compass'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76" fill="currentColor" opacity="0.15"/>
            </svg>
            <svg v-else-if="tab.icon==='chat'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/>
            </svg>
            <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>
            </svg>
          </div>
          <span class="tab-label">{{ tab.label }}</span>
        </div>
      </div>
    </nav>
  </div>
</template>

<style scoped>
.app-shell { min-height: 100vh; display: flex; flex-direction: column; position: relative; }
.app-main { flex: 1; padding-bottom: 100px; position: relative; z-index: 2; overflow-y: auto; }

/* ═══ Page Transitions ═══ */
.page-enter-active { transition: all 0.5s var(--ease-ink); }
.page-leave-active { transition: all 0.3s ease-in; }
.page-enter-from { opacity: 0; transform: translateY(10px); }
.page-leave-to { opacity: 0; transform: translateY(-6px); }

/* ═══ 宣纸底纹 ═══ */
.paper-texture {
  position: fixed; inset: 0; z-index: 0; pointer-events: none;
  background:
    radial-gradient(ellipse 80% 50% at 20% 40%, rgba(139,115,85,0.04) 0%, transparent 50%),
    radial-gradient(ellipse 60% 60% at 80% 30%, rgba(0,0,0,0.02) 0%, transparent 50%),
    radial-gradient(ellipse 70% 40% at 50% 80%, rgba(139,115,85,0.03) 0%, transparent 50%);
}

/* ═══ Ink Canvas ═══ */
#ink-canvas {
  position: fixed; inset: 0; z-index: 1; pointer-events: none;
}

/* ═══ Tab Bar ═══ */
.tab-bar {
  position: fixed; bottom: 0; left: 0; right: 0; z-index: 100;
  padding: 0 16px 12px;
}
.tab-bar__inner {
  display: flex; position: relative;
  background: rgba(255,255,255,0.85);
  backdrop-filter: blur(30px) saturate(1.2);
  -webkit-backdrop-filter: blur(30px) saturate(1.2);
  border: 1px solid rgba(0,0,0,0.06);
  border-radius: 20px;
  padding: 4px;
  box-shadow: 0 -2px 20px rgba(0,0,0,0.05), 0 1px 3px rgba(0,0,0,0.04);
}

/* Sliding indicator */
.tab-indicator {
  position: absolute; top: 4px; bottom: 4px;
  width: calc(33.33% - 5px);
  background: rgba(0,0,0,0.04);
  border-radius: 16px;
  transition: left 0.4s var(--ease-ink);
  pointer-events: none; z-index: 0;
}

.tab-item {
  flex: 1;
  display: flex; flex-direction: column; align-items: center;
  gap: 3px; padding: 10px 0;
  border-radius: 16px;
  cursor: pointer;
  position: relative; overflow: hidden;
  transition: all 0.35s var(--ease-ink);
  z-index: 1;
}

.tab-icon {
  width: 24px; height: 24px;
  color: var(--ink-wash);
  transition: all 0.35s var(--ease-ink);
}
.tab-item.active .tab-icon {
  color: var(--ink-deep);
}

.tab-label {
  font-family: var(--font-brush); transform: scaleY(1.1); transform-origin: center;
  font-size: 12px; letter-spacing: 2px;
  color: var(--ink-wash);
  transition: all 0.35s var(--ease-ink);
}
.tab-item.active .tab-label {
  color: var(--ink-deep);
}

/* Active dot — 朱砂印 */
.tab-item.active::after {
  content: '';
  position: absolute; bottom: 4px; left: 50%;
  width: 5px; height: 5px;
  border-radius: 50%;
  background: var(--cinnabar);
  transform: translateX(-50%);
  box-shadow: 0 0 6px var(--cinnabar-glow);
  animation: pulse-dot 2s ease-in-out infinite;
}

/* Ripple */
.ripple-circle {
  position: absolute;
  width: 6px; height: 6px;
  border-radius: 50%;
  background: rgba(0,0,0,0.06);
  transform: translate(-50%, -50%);
  animation: ripple 0.6s ease-out forwards;
  pointer-events: none;
}
</style>
