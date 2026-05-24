<template>
  <div class="page-container settings-page">
    <h2 class="section-title">设置</h2>

    <div class="settings-layout">
      <!-- API Key配置 -->
      <el-card>
        <template #header>
          <div class="card-header">
            <el-icon><Key /></el-icon>
            <span>API Key 配置</span>
          </div>
        </template>
        <div class="settings-form">
          <div class="form-row">
            <span class="form-label">OpenAI API Key</span>
            <el-input
              v-model="settings.openai_key"
              type="password"
              show-password
              placeholder="sk-..."
            />
          </div>
          <div class="form-row">
            <span class="form-label">Claude API Key</span>
            <el-input
              v-model="settings.claude_key"
              type="password"
              show-password
              placeholder="sk-ant-..."
            />
          </div>
          <div class="form-row">
            <span class="form-label">ElevenLabs API Key</span>
            <el-input
              v-model="settings.elevenlabs_key"
              type="password"
              show-password
              placeholder="..."
            />
          </div>
          <div class="form-row">
            <span class="form-label">Runway API Key</span>
            <el-input
              v-model="settings.runway_key"
              type="password"
              show-password
              placeholder="..."
            />
          </div>
          <div class="form-row">
            <span class="form-label">Pexels API Key</span>
            <el-input
              v-model="settings.pexels_key"
              type="password"
              show-password
              placeholder="..."
            />
          </div>
        </div>
      </el-card>

      <!-- 本地模型配置 -->
      <el-card style="margin-top: 20px">
        <template #header>
          <div class="card-header">
            <el-icon><Monitor /></el-icon>
            <span>本地模型配置</span>
          </div>
        </template>
        <div class="settings-form">
          <div class="form-row">
            <span class="form-label">Ollama 地址</span>
            <el-input v-model="settings.ollama_url" placeholder="http://localhost:11434" />
          </div>
          <div class="form-row">
            <span class="form-label">RVC 地址</span>
            <el-input v-model="settings.rvc_url" placeholder="http://localhost:7865" />
          </div>
          <div class="form-row">
            <span class="form-label">Wav2Lip 地址</span>
            <el-input v-model="settings.wav2lip_url" placeholder="http://localhost:7860" />
          </div>
        </div>
      </el-card>

      <!-- 平台账号绑定 -->
      <el-card style="margin-top: 20px">
        <template #header>
          <div class="card-header">
            <el-icon><Link /></el-icon>
            <span>平台账号绑定</span>
          </div>
        </template>
        <div class="settings-form">
          <div class="form-row">
            <span class="form-label">抖音 Cookie</span>
            <el-input
              v-model="settings.douyin_cookie"
              type="textarea"
              :rows="2"
              placeholder="粘贴抖音Cookie..."
            />
          </div>
          <div class="form-row">
            <span class="form-label">小红书 Cookie</span>
            <el-input
              v-model="settings.xiaohongshu_cookie"
              type="textarea"
              :rows="2"
              placeholder="粘贴小红书Cookie..."
            />
          </div>
          <div class="form-row">
            <span class="form-label">B站 Cookie</span>
            <el-input
              v-model="settings.bilibili_cookie"
              type="textarea"
              :rows="2"
              placeholder="粘贴B站Cookie..."
            />
          </div>
        </div>
      </el-card>

      <!-- 全局模式 -->
      <el-card style="margin-top: 20px">
        <template #header>
          <div class="card-header">
            <el-icon><Switch /></el-icon>
            <span>模型模式</span>
          </div>
        </template>
        <div class="mode-section">
          <p class="mode-desc">全局切换AI模型的运行模式</p>
          <el-radio-group v-model="globalMode" size="large" @change="onModeChange">
            <el-radio-button value="cloud">
              ☁️ 云端模式（使用在线API）
            </el-radio-button>
            <el-radio-button value="local">
              🖥️ 本地模式（使用本地模型）
            </el-radio-button>
          </el-radio-group>
        </div>
      </el-card>

      <!-- 存储管理 -->
      <el-card style="margin-top: 20px">
        <template #header>
          <div class="card-header">
            <el-icon><FolderOpened /></el-icon>
            <span>存储管理</span>
          </div>
        </template>
        <div class="storage-section">
          <el-button @click="handleClearCache" :loading="clearingCache">
            <el-icon><Delete /></el-icon>
            清理缓存
          </el-button>
          <el-button @click="handleExportConfig" :loading="exportingConfig">
            <el-icon><Download /></el-icon>
            导出配置
          </el-button>
          <el-button type="primary" @click="handleSaveSettings" :loading="saving">
            <el-icon><Check /></el-icon>
            保存所有设置
          </el-button>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../stores/app'
import { getSettings, saveSettings, clearCache, exportConfig } from '../api'

const appStore = useAppStore()

// 设置数据
const settings = ref({
  openai_key: '',
  claude_key: '',
  elevenlabs_key: '',
  runway_key: '',
  pexels_key: '',
  ollama_url: 'http://localhost:11434',
  rvc_url: 'http://localhost:7865',
  wav2lip_url: 'http://localhost:7860',
  douyin_cookie: '',
  xiaohongshu_cookie: '',
  bilibili_cookie: '',
})

const globalMode = ref<'cloud' | 'local'>('cloud')
const saving = ref(false)
const clearingCache = ref(false)
const exportingConfig = ref(false)

// 加载设置
onMounted(async () => {
  try {
    const res: any = await getSettings()
    const data = res.data || res
    if (data) {
      Object.assign(settings.value, data)
      if (data.mode) {
        globalMode.value = data.mode
      }
    }
  } catch {
    // 使用默认值
  }
  globalMode.value = appStore.mode
})

// 切换模式
function onModeChange(val: string | number | boolean) {
  appStore.setMode(val as 'cloud' | 'local')
}

// 保存设置
async function handleSaveSettings() {
  saving.value = true
  try {
    await saveSettings({
      ...settings.value,
      mode: globalMode.value,
    })
    ElMessage.success('设置已保存')
  } catch {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

// 清理缓存
async function handleClearCache() {
  clearingCache.value = true
  try {
    await clearCache()
    ElMessage.success('缓存已清理')
  } catch {
    ElMessage.error('清理失败')
  } finally {
    clearingCache.value = false
  }
}

// 导出配置
async function handleExportConfig() {
  exportingConfig.value = true
  try {
    const res: any = await exportConfig()
    // 创建下载
    const blob = new Blob([JSON.stringify(res, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'ai-agent-config.json'
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('配置已导出')
  } catch {
    ElMessage.error('导出失败')
  } finally {
    exportingConfig.value = false
  }
}
</script>

<style scoped>
.settings-page {
  max-width: 800px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.settings-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 600;
}

.mode-section {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.mode-desc {
  font-size: 14px;
  color: var(--text-secondary);
}

.storage-section {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}
</style>
