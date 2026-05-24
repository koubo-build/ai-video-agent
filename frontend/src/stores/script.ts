import { defineStore } from 'pinia'
import { ref } from 'vue'

/**
 * 文案模块状态
 */
export const useScriptStore = defineStore('script', () => {
  // 提取的原始文案
  const originalText = ref('')
  // 改写风格
  const rewriteStyle = ref<'悬疑风' | '知识科普风' | '情感共鸣风'>('悬疑风')
  // 使用的模型
  const model = ref('openai')
  // 改写结果
  const rewrittenText = ref('')
  // 生成的标题
  const generatedTitle = ref('')
  // 关键词标签
  const keywords = ref<string[]>([])
  // 情绪词
  const emotionWords = ref<string[]>([])
  // 互动钩子
  const hookText = ref('')
  // 加载状态
  const extracting = ref(false)
  const rewriting = ref(false)
  const generatingTitle = ref(false)

  // 重置文案
  function resetScript() {
    originalText.value = ''
    rewrittenText.value = ''
    generatedTitle.value = ''
    keywords.value = []
    emotionWords.value = []
    hookText.value = ''
  }

  return {
    originalText,
    rewriteStyle,
    model,
    rewrittenText,
    generatedTitle,
    keywords,
    emotionWords,
    hookText,
    extracting,
    rewriting,
    generatingTitle,
    resetScript,
  }
})
