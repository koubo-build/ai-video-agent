import { defineStore } from 'pinia'
import { ref } from 'vue'

/**
 * 全局应用状态
 */
export const useAppStore = defineStore('app', () => {
  // 模式：cloud=云端 / local=本地
  const mode = ref<'cloud' | 'local'>('cloud')

  // 切换模式
  function toggleMode() {
    mode.value = mode.value === 'cloud' ? 'local' : 'cloud'
  }

  // 设置模式
  function setMode(newMode: 'cloud' | 'local') {
    mode.value = newMode
  }

  // API配置
  const apiBase = ref('http://localhost:8000')

  // 最近创作记录
  interface RecentItem {
    id: string
    title: string
    type: string
    time: string
  }

  const recentItems = ref<RecentItem[]>([
    { id: '1', title: '爆款文案-科技感版', type: '文案', time: '2分钟前' },
    { id: '2', title: '磁性男声配音', type: '语音', time: '15分钟前' },
    { id: '3', title: '数字人播报视频', type: '数字人', time: '1小时前' },
    { id: '4', title: '悬疑风格混剪', type: '视频', time: '3小时前' },
  ])

  // 已克隆声音列表
  interface ClonedVoice {
    id: string
    name: string
    engine: string
    audioUrl: string
    createdAt: string
  }

  const clonedVoices = ref<ClonedVoice[]>([])

  // 已合成音频列表
  interface SynthesizedAudio {
    id: string
    text: string
    voiceName: string
    engine: string
    audioUrl: string
    createdAt: string
  }

  const synthesizedAudios = ref<SynthesizedAudio[]>([])

  // 已生成数字人视频列表
  interface DigitalHumanVideo {
    id: string
    imageUrl: string
    audioUrl: string
    engine: string
    videoUrl: string
    createdAt: string
  }

  const digitalHumanVideos = ref<DigitalHumanVideo[]>([])

  // 已混剪视频列表
  interface EditedVideo {
    id: string
    title: string
    videoUrl: string
    createdAt: string
  }

  const editedVideos = ref<EditedVideo[]>([])

  return {
    mode,
    toggleMode,
    setMode,
    apiBase,
    recentItems,
    clonedVoices,
    synthesizedAudios,
    digitalHumanVideos,
    editedVideos,
  }
})
