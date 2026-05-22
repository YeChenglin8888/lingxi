import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getProfiles, createProfile, deleteProfile, Profile, ProfileCreate, BaziResult } from '../api'

export const useProfileStore = defineStore('profile', () => {
  const profiles = ref<Profile[]>([])
  const currentProfile = ref<Profile | null>(null)
  const currentBazi = ref<BaziResult | null>(null)
  const loading = ref(false)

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

  function selectProfile(profile: Profile) {
    currentProfile.value = profile
    if (profile.bazi_cache) {
      currentBazi.value = profile.bazi_cache
    }
  }

  async function addProfile(data: ProfileCreate): Promise<Profile> {
    const profile = await createProfile(data)
    profiles.value.unshift(profile)
    return profile
  }

  async function removeProfile(profileId: number) {
    await deleteProfile(profileId)
    profiles.value = profiles.value.filter((p) => p.id !== profileId)
    if (currentProfile.value?.id === profileId) {
      currentProfile.value = null
      currentBazi.value = null
    }
  }

  function setBaziResult(result: BaziResult) {
    currentBazi.value = result
  }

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
    clearCurrent,
  }
})
