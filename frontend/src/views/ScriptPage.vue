<template>
  <div class="page-container script-page">
    <h2 class="section-title">文案创作</h2>

    <div class="script-layout">
      <!-- 左侧：提取区 -->
      <div class="left-panel">
        <el-card class="extract-card">
          <template #header>
            <div class="card-header">
              <el-icon><Link /></el-icon>
              <span>提取文案</span>
            </div>
          </template>
          <el-input
            v-model="urlInput"
            placeholder="输入抖音/小红书链接"
            clearable
            size="large"
          >
            <template #prepend>URL</template>
          </el-input>
          <el-button
            type="primary"
            :loading="scriptStore.extracting"
            @click="handleExtract"
            style="width: 100%; margin-top: 12px"
            size="large"
          >
            <el-icon><Download /></el-icon>
            提取文案
          </el-button>

          <!-- 提取结果显示 -->
          <div v-if="scriptStore.originalText" class="extract-result">
            <div class="result-header">
              <span>原文文案</span>
              <el-button text size="small" @click="copyText(scriptStore.originalText)">
                <el-icon><CopyDocument /></el-icon> 复制
              </el-button>
            </div>
            <div class="result-content">
              {{ scriptStore.originalText }}
            </div>
          </div>
        </el-card>
      </div>

      <!-- 右侧：改写 + 标题生成 -->
      <div class="right-panel">
        <!-- 改写面板 -->
        <el-card class="rewrite-card">
          <template #header>
            <div class="card-header">
              <el-icon><EditPen /></el-icon>
              <span>AI改写</span>
            </div>
          </template>

          <div class="rewrite-options">
            <div class="option-row">
              <span class="option-label">改写风格</span>
              <el-radio-group v-model="scriptStore.rewriteStyle">
                <el-radio-button value="悬疑风">🔮 悬疑风</el-radio-button>
                <el-radio-button value="知识科普风">📚 知识科普风</el-radio-button>
                <el-radio-button value="情感共鸣风">💖 情感共鸣风</el-radio-button>
              </el-radio-group>
            </div>

            <div class="option-row">
              <span class="option-label">模型选择</span>
              <el-radio-group v-model="scriptStore.model">
                <template v-if="appStore.mode === 'cloud'">
                  <el-radio-button value="openai">OpenAI</el-radio-button>
                  <el-radio-button value="claude">Claude</el-radio-button>
                </template>
                <template v-else>
                  <el-radio-button value="ollama">Ollama</el-radio-button>
                </template>
              </el-radio-group>
            </div>
          </div>

          <el-button
            type="primary"
            :loading="scriptStore.rewriting"
            :disabled="!scriptStore.originalText"
            @click="handleRewrite"
            style="width: 100%"
            size="large"
          >
            <el-icon><MagicStick /></el-icon>
            AI改写
          </el-button>

          <!-- 改写结果对比 -->
          <div v-if="scriptStore.rewrittenText" class="rewrite-result">
            <div class="compare-grid">
              <div class="compare-col">
                <div class="compare-label">原文</div>
                <div class="compare-content original">{{ scriptStore.originalText }}</div>
              </div>
              <div class="compare-divider">
                <el-icon><Right /></el-icon>
              </div>
              <div class="compare-col">
                <div class="compare-label">改写</div>
                <div class="compare-content rewritten">{{ scriptStore.rewrittenText }}</div>
              </div>
            </div>
            <div class="result-actions">
              <el-button text size="small" @click="copyText(scriptStore.rewrittenText)">
                <el-icon><CopyDocument /></el-icon> 复制改写结果
              </el-button>
              <el-button text size="small" type="primary" @click="sendToVoice">
                <el-icon><Headset /></el-icon> 发送到声音工坊
              </el-button>
            </div>
          </div>
        </el-card>

        <!-- 标题生成面板 -->
        <el-card class="title-card">
          <template #header>
            <div class="card-header">
              <el-icon><Ticket /></el-icon>
              <span>标题生成</span>
            </div>
          </template>

          <el-button
            type="primary"
            :loading="scriptStore.generatingTitle"
            :disabled="!scriptStore.originalText && !scriptStore.rewrittenText"
            @click="handleGenerateTitle"
            style="width: 100%"
          >
            <el-icon><MagicStick /></el-icon>
            生成标题
          </el-button>

          <!-- 标题结果 -->
          <div v-if="scriptStore.generatedTitle" class="title-result">
            <div class="title-main">
              <el-icon color="#1a73e8"><Star /></el-icon>
              <span>{{ scriptStore.generatedTitle }}</span>
            </div>
            <div v-if="scriptStore.keywords.length" class="title-tags">
              <span class="tag-label">关键词：</span>
              <el-tag
                v-for="kw in scriptStore.keywords"
                :key="kw"
                size="small"
                type="info"
                style="margin-right: 6px"
              >{{ kw }}</el-tag>
            </div>
            <div v-if="scriptStore.emotionWords.length" class="title-tags">
              <span class="tag-label">情绪词：</span>
              <el-tag
                v-for="ew in scriptStore.emotionWords"
                :key="ew"
                size="small"
                type="warning"
                style="margin-right: 6px"
              >{{ ew }}</el-tag>
            </div>
            <div v-if="scriptStore.hookText" class="hook-text">
              <span class="tag-label">互动钩子：</span>
              <span>{{ scriptStore.hookText }}</span>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../stores/app'
import { useScriptStore } from '../stores/script'
import { extractScript, rewriteScript, generateTitle } from '../api'
import useClipboard from 'vue-clipboard3'

const router = useRouter()
const appStore = useAppStore()
const scriptStore = useScriptStore()
const { toClipboard } = useClipboard()

const urlInput = ref('')

// 提取文案
async function handleExtract() {
  if (!urlInput.value.trim()) {
    ElMessage.warning('请输入URL链接')
    return
  }
  scriptStore.extracting = true
  try {
    const res: any = await extractScript(urlInput.value)
    scriptStore.originalText = res.text || res.data?.text || ''
    ElMessage.success('文案提取成功')
  } catch (e) {
    ElMessage.error('文案提取失败，请检查链接')
  } finally {
    scriptStore.extracting = false
  }
}

// AI改写
async function handleRewrite() {
  if (!scriptStore.originalText) {
    ElMessage.warning('请先提取文案')
    return
  }
  scriptStore.rewriting = true
  try {
    const res: any = await rewriteScript({
      text: scriptStore.originalText,
      style: scriptStore.rewriteStyle,
      model: scriptStore.model,
      mode: appStore.mode,
    })
    scriptStore.rewrittenText = res.text || res.data?.text || ''
    ElMessage.success('改写完成')
  } catch (e) {
    ElMessage.error('改写失败，请稍后重试')
  } finally {
    scriptStore.rewriting = false
  }
}

// 生成标题
async function handleGenerateTitle() {
  const text = scriptStore.rewrittenText || scriptStore.originalText
  if (!text) {
    ElMessage.warning('请先提取或改写文案')
    return
  }
  scriptStore.generatingTitle = true
  try {
    const res: any = await generateTitle({
      text,
      style: scriptStore.rewriteStyle,
      model: scriptStore.model,
      mode: appStore.mode,
    })
    scriptStore.generatedTitle = res.title || res.data?.title || ''
    scriptStore.keywords = res.keywords || res.data?.keywords || []
    scriptStore.emotionWords = res.emotion_words || res.data?.emotion_words || []
    scriptStore.hookText = res.hook || res.data?.hook || ''
    ElMessage.success('标题生成完成')
  } catch (e) {
    ElMessage.error('标题生成失败')
  } finally {
    scriptStore.generatingTitle = false
  }
}

// 复制文本
async function copyText(text: string) {
  try {
    await toClipboard(text)
    ElMessage.success('已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败')
  }
}

// 发送到声音工坊
function sendToVoice() {
  router.push('/voice')
}
</script>

<style scoped>
.script-page {
  max-width: 1400px;
  margin: 0 auto;
}

.script-layout {
  display: grid;
  grid-template-columns: 400px 1fr;
  gap: 24px;
}

@media (max-width: 1000px) {
  .script-layout {
    grid-template-columns: 1fr;
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.extract-result {
  margin-top: 16px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  font-weight: 600;
  color: var(--text-primary);
}

.result-content {
  background-color: var(--bg-primary);
  border-radius: 8px;
  padding: 12px;
  font-size: 14px;
  line-height: 1.8;
  color: var(--text-secondary);
  max-height: 300px;
  overflow-y: auto;
}

.rewrite-options {
  display: flex;
  flex-direction: column;
  gap: 16px;
  margin-bottom: 16px;
}

.option-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.option-label {
  font-size: 14px;
  color: var(--text-secondary);
  min-width: 70px;
}

.rewrite-result {
  margin-top: 20px;
}

.compare-grid {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 12px;
}

.compare-label {
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 8px;
  color: var(--accent-light);
}

.compare-content {
  background-color: var(--bg-primary);
  border-radius: 8px;
  padding: 12px;
  font-size: 13px;
  line-height: 1.8;
  max-height: 200px;
  overflow-y: auto;
}

.compare-content.original {
  color: var(--text-muted);
}

.compare-content.rewritten {
  color: var(--text-primary);
}

.compare-divider {
  display: flex;
  align-items: center;
  color: var(--accent);
}

.result-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 12px;
}

.title-card {
  margin-top: 20px;
}

.title-result {
  margin-top: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.title-main {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 700;
  color: var(--accent-light);
}

.title-tags {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 4px;
}

.tag-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-right: 4px;
}

.hook-text {
  font-size: 14px;
  color: var(--text-primary);
}

.hook-text .tag-label {
  color: var(--warning);
}
</style>
