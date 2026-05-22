<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { regions, type RegionNode } from '../data/regions'

const emit = defineEmits<{
  select: [city: { name: string; longitude: number; latitude: number }]
  close: []
}>()

const step = ref(0) // 0=省, 1=市, 2=区县
const selectedProvince = ref<RegionNode | null>(null)
const selectedCity = ref<RegionNode | null>(null)
const search = ref('')

const provinceList = computed(() => {
  if (!search.value) return regions
  return regions.filter(p => p.name.includes(search.value))
})

const cityList = computed(() => {
  if (!selectedProvince.value?.children) return []
  if (!search.value) return selectedProvince.value.children
  return selectedProvince.value.children.filter(c => c.name.includes(search.value))
})

const districtList = computed(() => {
  if (!selectedCity.value?.children) return []
  if (!search.value) return selectedCity.value.children
  return selectedCity.value.children.filter(d => d.name.includes(search.value))
})

function selectProvince(p: RegionNode) {
  selectedProvince.value = p
  search.value = ''
  if (p.children?.length) {
    step.value = 1
  } else {
    confirm(p)
  }
}

function selectCity(c: RegionNode) {
  selectedCity.value = c
  search.value = ''
  if (c.children?.length) {
    step.value = 2
  } else {
    confirm(c)
  }
}

function selectDistrict(d: RegionNode) {
  confirm(d)
}

function confirm(node: RegionNode) {
  const fullName = [selectedProvince.value?.name, selectedCity.value?.name, node.name !== selectedCity.value?.name ? node.name : ''].filter(Boolean).join(' ')
  emit('select', { name: fullName, longitude: node.lng, latitude: node.lat })
}

function goBack() {
  if (step.value === 2) {
    step.value = 1
    selectedCity.value = null
  } else if (step.value === 1) {
    step.value = 0
    selectedProvince.value = null
  } else {
    emit('close')
  }
  search.value = ''
}

const stepTitle = computed(() => {
  if (step.value === 0) return '选择省份'
  if (step.value === 1) return selectedProvince.value?.name || '选择城市'
  return selectedCity.value?.name || '选择区县'
})

const currentList = computed(() => {
  if (step.value === 0) return provinceList.value
  if (step.value === 1) return cityList.value
  return districtList.value
})

function selectItem(item: RegionNode) {
  if (step.value === 0) selectProvince(item)
  else if (step.value === 1) selectCity(item)
  else selectDistrict(item)
}
</script>

<template>
  <Transition name="sheet">
    <div class="picker-bg" @click="emit('close')">
      <div class="picker-sheet glass" @click.stop>
        <div class="sheet-handle"></div>

        <!-- Header -->
        <div class="sheet-header">
          <span class="sheet-back" @click="goBack">
            <svg v-if="step > 0" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="18" height="18"><path d="M15 18l-6-6 6-6"/></svg>
          </span>
          <span class="sheet-title">{{ stepTitle }}</span>
          <span class="sheet-close" @click="emit('close')">✕</span>
        </div>

        <!-- Breadcrumb -->
        <div class="breadcrumb" v-if="step > 0">
          <span class="bc-item" :class="{ active: step === 0 }" @click="step = 0; search = ''">{{ selectedProvince?.name }}</span>
          <template v-if="step > 1">
            <span class="bc-sep">›</span>
            <span class="bc-item" :class="{ active: step === 1 }" @click="step = 1; search = ''; selectedCity = null">{{ selectedCity?.name }}</span>
          </template>
        </div>

        <!-- Search -->
        <div class="sheet-search">
          <input class="input-field search-input" v-model="search" placeholder="搜索..." />
        </div>

        <!-- List -->
        <div class="sheet-list">
          <div
            class="list-item"
            v-for="(item, i) in currentList"
            :key="item.code"
            :style="{ animationDelay: `${i * 0.02}s` }"
            @click="selectItem(item)"
          >
            <span class="item-name">{{ item.name }}</span>
            <svg v-if="item.children?.length" class="item-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="14" height="14"><path d="M9 18l6-6-6-6"/></svg>
          </div>
          <div class="list-empty" v-if="!currentList.length">
            <span>无匹配结果</span>
          </div>
        </div>
      </div>
    </div>
  </Transition>
</template>

<style scoped>
.picker-bg {
  position: fixed; inset: 0; z-index: 300;
  background: rgba(0,0,0,0.15); backdrop-filter: blur(4px);
  display: flex; align-items: flex-end;
}
.picker-sheet {
  width: 100%; border-radius: var(--r-lg) var(--r-lg) 0 0;
  max-height: 75vh; overflow: hidden;
  display: flex; flex-direction: column;
}
.sheet-handle {
  width: 36px; height: 4px; border-radius: 2px;
  background: rgba(0,0,0,0.08); margin: 10px auto 0; flex-shrink: 0;
}

/* Header */
.sheet-header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 14px 20px 8px; flex-shrink: 0;
}
.sheet-back {
  width: 28px; height: 28px; display: flex; align-items: center; justify-content: center;
  color: var(--ink-light); cursor: pointer; transition: color 0.2s;
}
.sheet-back:hover { color: var(--ink-deep); }
.sheet-title {
  font-family: var(--font-brush); font-size: 16px; letter-spacing: 2px;
  color: var(--ink-deep); transform: scaleY(1.1); transform-origin: center;
}
.sheet-close {
  width: 28px; height: 28px; display: flex; align-items: center; justify-content: center;
  color: var(--ink-light); cursor: pointer; font-size: 14px; transition: color 0.2s;
}
.sheet-close:hover { color: var(--cinnabar); }

/* Breadcrumb */
.breadcrumb {
  display: flex; align-items: center; gap: 6px;
  padding: 0 20px 10px; font-size: 12px; flex-shrink: 0;
}
.bc-item {
  color: var(--ink-light); cursor: pointer; transition: color 0.2s;
  font-family: var(--font-body);
}
.bc-item.active { color: var(--ink-deep); }
.bc-item:hover { color: var(--cinnabar); }
.bc-sep { color: var(--ink-wash); }

/* Search */
.sheet-search { padding: 0 16px 8px; flex-shrink: 0; }
.search-input { border-radius: var(--r-xl); padding: 10px 16px; font-size: 14px; }

/* List */
.sheet-list {
  flex: 1; overflow-y: auto; padding: 0 12px 16px;
}
.list-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 14px 12px; border-radius: var(--r-md);
  cursor: pointer; transition: all 0.2s var(--ease-ink);
  animation: stagger-in 0.25s var(--ease-ink) backwards;
  font-family: var(--font-body);
}
.list-item:hover {
  background: rgba(0,0,0,0.03);
}
.list-item:active {
  background: rgba(0,0,0,0.06);
}
.item-name {
  font-size: 15px; color: var(--ink-deep);
}
.item-arrow {
  color: var(--ink-wash); flex-shrink: 0;
}
.list-empty {
  text-align: center; padding: 40px 0;
  color: var(--ink-wash); font-size: 14px;
  font-family: var(--font-body);
}

/* Sheet transition */
.sheet-enter-active { transition: all 0.4s var(--ease-ink); }
.sheet-leave-active { transition: all 0.25s ease-in; }
.sheet-enter-from, .sheet-leave-to { opacity: 0; }
.sheet-enter-from .picker-sheet, .sheet-leave-to .picker-sheet { transform: translateY(100%); }
</style>
