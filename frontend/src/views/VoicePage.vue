<template>
  <div class="page-container voice-page">
    <h2 class="section-title">声音工坊</h2>

    <div class="voice-layout">
      <!-- 左侧：声音克隆区 -->
      <div class="left-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><CopyDocument /></el-icon>
              <span>声音克隆</span>
            </div>
          </template>

          <!-- 上传音频 -->
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :limit="1"
            accept=".mp3,.wav,.m4a"
            :on-change="onFileChange"
            :on-remove="onFileRemove"
            drag
          >
            <el-icon :size="40" color="#6c6c80"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              拖拽音频到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="upload-tip">支持 mp3/wav/m4a 格式</div>
            </template>
          </el-upload>

          <div class="clone-options">
            <el-input
              v-model="voiceName"
              placeholder="输入声音名称"
              style="margin-bottom: 12px"
            />
            <div class="option-row">
              <span class="option-label">克隆引擎</span>
              <el-radio-group v-model="cloneEngine">
                <el-radio-button value="rvc">RVC本地</el-radio-button>
                <el-radio-button value="elevenlabs">ElevenLabs</el-radio-button>
              </el-radio-group>
            </div>
          </div>

          <el-button
            type="primary"
            :loading="cloning"
            :disabled="!uploadFile || !voiceName"
            @click="handleClone"
            style="width: 100%; margin-top: 16px"
          >
            <el-icon><Microphone /></el-icon>
            开始克隆
          </el-button>
        </el-card>

        <!-- 已克隆声音列表 -->
        <el-card style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><Headset /></el-icon>
              <span>已克隆声音</span>
            </div>
          </template>
          <div v-if="appStore.clonedVoices.length === 0" class="empty-tip">
            暂无克隆声音
          </div>
          <div
            v-for="voice in appStore.clonedVoices"
            :key="voice.id"
            class="voice-item"
          >
            <div class="voice-info">
              <el-icon color="#1a73e8"><Microphone /></el-icon>
              <span class="voice-name">{{ voice.name }}</span>
              <el-tag size="small" type="info">{{ voice.engine }}</el-tag>
            </div>
            <div class="voice-actions">
              <AudioPlayer :src="voice.audioUrl" />
              <el-button
                text
                type="danger"
                size="small"
                @click="handleDeleteVoice(voice.id)"
              >
                删除
              </el-button>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 右侧：语音合成区 -->
      <div class="right-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><VideoPlay /></el-icon>
              <span>语音合成</span>
            </div>
          </template>

          <!-- 文案输入 -->
          <el-input
            v-model="synthText"
            type="textarea"
            :rows="8"
            placeholder="输入需要合成的文案（可从文案页传入）"
            resize="vertical"
          />

          <div class="synth-options">
            <div class="option-row">
              <span class="option-label">选择声音</span>
              <el-select v-model="selectedVoice" placeholder="选择声音" style="flex: 1">
                <el-option-group label="已克隆声音">
                  <el-option
                    v-for="v in appStore.clonedVoices"
                    :key="v.id"
                    :label="v.name"
                    :value="v.id"
                  />
                </el-option-group>
                <el-option-group label="Edge-TTS预设">
                  <el-option
                    v-for="v in edgeTtsPresets"
                    :key="v.id"
                    :label="v.name"
                    :value="v.id"
                  />
                </el-option-group>
              </el-select>
            </div>

            <div class="option-row">
              <span class="option-label">合成引擎</span>
              <el-radio-group v-model="synthEngine">
                <el-radio-button value="edge-tts">Edge-TTS(免费)</el-radio-button>
                <el-radio-button value="elevenlabs">ElevenLabs</el-radio-button>
                <el-radio-button value="cosyvoice">CosyVoice</el-radio-button>
              </el-radio-group>
            </div>
          </div>

          <el-button
            type="primary"
            :loading="synthesizing"
            :disabled="!synthText || !selectedVoice"
            @click="handleSynthesize"
            style="width: 100%; margin-top: 16px"
            size="large"
          >
            <el-icon><MagicStick /></el-icon>
            开始合成
          </el-button>

          <!-- 合成结果播放器 -->
          <div v-if="synthResultUrl" class="synth-result">
            <div class="result-label">合成结果</div>
            <AudioPlayer :src="synthResultUrl" :downloadable="true" />
          </div>
        </el-card>

        <!-- 合成历史 -->
        <el-card style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><Clock /></el-icon>
              <span>合成历史</span>
            </div>
          </template>
          <div v-if="appStore.synthesizedAudios.length === 0" class="empty-tip">
            暂无合成记录
          </div>
          <div
            v-for="audio in appStore.synthesizedAudios"
            :key="audio.id"
            class="audio-item"
          >
            <div class="audio-info">
              <span class="audio-text">{{ audio.text.slice(0, 40) }}{{ audio.text.length > 40 ? '...' : '' }}</span>
              <el-tag size="small">{{ audio.voiceName }}</el-tag>
              <el-tag size="small" type="info">{{ audio.engine }}</el-tag>
            </div>
            <AudioPlayer :src="audio.audioUrl" :downloadable="true" />
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../stores/app'
import { useScriptStore } from '../stores/script'
import { cloneVoice, deleteClonedVoice, synthesizeVoice, getEdgeTtsVoices } from '../api'
import AudioPlayer from '../components/AudioPlayer.vue'
import type { UploadFile } from 'element-plus'

const appStore = useAppStore()
const scriptStore = useScriptStore()

// 克隆相关
const uploadRef = ref()
const uploadFile = ref<File | null>(null)
const voiceName = ref('')
const cloneEngine = ref<'rvc' | 'elevenlabs'>('rvc')
const cloning = ref(false)

// 合成相关
const synthText = ref('')
const selectedVoice = ref('')
const synthEngine = ref<'edge-tts' | 'elevenlabs' | 'cosyvoice'>('edge-tts')
const synthesizing = ref(false)
const synthResultUrl = ref('')

// Edge-TTS预设声音
const edgeTtsPresets = ref<{ id: string; name: string }[]>([
  { id: 'zh-CN-XiaoxiaoNeural', name: '晓晓（女声）' },
  { id: 'zh-CN-YunxiNeural', name: '云希（男声）' },
  { id: 'zh-CN-XiaoyiNeural', name: '晓依（女声）' },
  { id: 'zh-CN-YunjianNeural', name: '云健（男声）' },
  { id: 'zh-CN-XiaochenNeural', name: '晓辰（女声）' },
])

// 从文案页传入文案
onMounted(() => {
  if (scriptStore.rewrittenText) {
    synthText.value = scriptStore.rewrittenText
  } else if (scriptStore.originalText) {
    synthText.value = scriptStore.originalText
  }

  // 加载Edge-TTS预设
  loadEdgeTtsVoices()
})

async function loadEdgeTtsVoices() {
  try {
    const res: any = await getEdgeTtsVoices()
    if (res.voices || res.data?.voices) {
      edgeTtsPresets.value = res.voices || res.data?.voices
    }
  } catch {
    // 使用默认预设
  }
}

function onFileChange(file: UploadFile) {
  if (file.raw) {
    uploadFile.value = file.raw
  }
}

function onFileRemove() {
  uploadFile.value = null
}

// 声音克隆
async function handleClone() {
  if (!uploadFile.value || !voiceName.value) return
  cloning.value = true
  try {
    const formData = new FormData()
    formData.append('audio', uploadFile.value)
    formData.append('name', voiceName.value)
    formData.append('engine', cloneEngine.value)

    const res: any = await cloneVoice(formData)
    appStore.clonedVoices.push({
      id: res.id || res.data?.id || Date.now().toString(),
      name: voiceName.value,
      engine: cloneEngine.value,
      audioUrl: res.audio_url || res.data?.audio_url || '',
      createdAt: new Date().toISOString(),
    })
    ElMessage.success('声音克隆成功')
    voiceName.value = ''
    uploadFile.value = null
    uploadRef.value?.clearFiles()
  } catch {
    ElMessage.error('声音克隆失败')
  } finally {
    cloning.value = false
  }
}

// 删除克隆声音
async function handleDeleteVoice(id: string) {
  try {
    await deleteClonedVoice(id)
    appStore.clonedVoices = appStore.clonedVoices.filter(v => v.id !== id)
    ElMessage.success('已删除')
  } catch {
    ElMessage.error('删除失败')
  }
}

// 语音合成
async function handleSynthesize() {
  if (!synthText.value || !selectedVoice.value) return
  synthesizing.value = true
  try {
    const res: any = await synthesizeVoice({
      text: synthText.value,
      voice_id: selectedVoice.value,
      engine: synthEngine.value,
    })
    const audioUrl = res.audio_url || res.data?.audio_url || ''
    synthResultUrl.value = audioUrl

    const voiceObj = [...appStore.clonedVoices, ...edgeTtsPresets.value].find(
      v => v.id === selectedVoice.value
    )

    appStore.synthesizedAudios.push({
      id: res.id || res.data?.id || Date.now().toString(),
      text: synthText.value,
      voiceName: voiceObj?.name || selectedVoice.value,
      engine: synthEngine.value,
      audioUrl,
      createdAt: new Date().toISOString(),
    })
    ElMessage.success('语音合成完成')
  } catch {
    ElMessage.error('语音合成失败')
  } finally {
    synthesizing.value = false
  }
}
</script>

<style scoped>
.voice-page {
  max-width: 1400px;
  margin: 0 auto;
}

.voice-layout {
  display: grid;
  grid-template-columns: 420px 1fr;
  gap: 24px;
}

@media (max-width: 1000px) {
  .voice-layout {
    grid-template-columns: 1fr;
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.clone-options {
  margin-top: 16px;
}

.option-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.option-label {
  font-size: 14px;
  color: var(--text-secondary);
  min-width: 70px;
  white-space: nowrap;
}

.upload-tip {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.empty-tip {
  text-align: center;
  color: var(--text-muted);
  padding: 20px 0;
}

.voice-item {
  padding: 12px;
  background-color: var(--bg-primary);
  border-radius: 8px;
  margin-bottom: 8px;
}

.voice-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.voice-name {
  font-weight: 600;
  color: var(--text-primary);
}

.voice-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}

.synth-options {
  margin-top: 16px;
}

.synth-result {
  margin-top: 20px;
}

.result-label {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.audio-item {
  padding: 12px;
  background-color: var(--bg-primary);
  border-radius: 8px;
  margin-bottom: 8px;
}

.audio-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  flex-wrap: wrap;
}

.audio-text {
  color: var(--text-secondary);
  font-size: 13px;
}
</style>
