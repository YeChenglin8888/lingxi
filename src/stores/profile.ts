import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getProfiles, createProfile, deleteProfile, Profile, ProfileCreate, BaziResult } from '../api'

export const useProfileStore = defineStore('profile', () => {
  const profiles = ref<Profile[]>([])
  const currentProfile = ref<Profile | null>(null)
  const currentBazi = ref<BaziResult | null>(null)
  const loading = ref(false)

  // 加载档案列表
  async function loadProfiles() {
    loading.value = true
    try {
      profiles.value = await getProfiles()
    } catch (e) {
      console.error('加载档案列表失败', e)
    } finally {
      loading.value = false
    }
  }

  // 选择当前档案
  function selectProfile(profile: Profile) {
    currentProfile.value = profile
    if (profile.bazi_cache) {
      currentBazi.value = profile.bazi_cache
    }
  }

  // 创建新档案
  async function addProfile(data: ProfileCreate): Promise<Profile> {
    const profile = await createProfile(data)
    profiles.value.unshift(profile)
    return profile
  }

  // 删除档案
  async function removeProfile(profileId: number) {
    await deleteProfile(profileId)
    profiles.value = profiles.value.filter(p => p.id !== profileId)
    if (currentProfile.value?.id === profileId) {
      currentProfile.value = null
      currentBazi.value = null
    }
  }

  // 设置八字结果
  function setBaziResult(result: BaziResult) {
    currentBazi.value = result
  }

  // 清除当前选择
  function clearCurrent() {
    currentProfile.value = null
    currentBazi.value = null
  }

  return {
    profiles,
    currentProfile,
    currentBazi,
    loading,
    loadProfiles,
    selectProfile,
    addProfile,
    removeProfile,
    setBaziResult,
    clearCurrent
  }
})