<template>
  <div class="page-container digital-human-page">
    <h2 class="section-title">数字人</h2>

    <div class="dh-layout">
      <!-- 左侧：配置区 -->
      <div class="left-panel">
        <!-- 上传人脸照片 -->
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><UserFilled /></el-icon>
              <span>上传人脸照片</span>
            </div>
          </template>
          <el-upload
            ref="faceUploadRef"
            :auto-upload="false"
            :limit="1"
            accept=".jpg,.jpeg,.png"
            :on-change="onFaceFileChange"
            :on-remove="onFaceFileRemove"
            drag
            list-type="picture"
          >
            <el-icon :size="40" color="#6c6c80"><UploadFilled /></el-icon>
            <div class="el-upload__text">
              拖拽照片到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="upload-tip">支持 jpg/png 格式，正面人脸效果最佳</div>
            </template>
          </el-upload>
          <!-- 预览 -->
          <div v-if="facePreviewUrl" class="face-preview">
            <img :src="facePreviewUrl" alt="人脸预览" />
          </div>
        </el-card>

        <!-- 选择音频 -->
        <el-card style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><Headset /></el-icon>
              <span>选择音频</span>
            </div>
          </template>
          <el-select v-model="selectedAudioId" placeholder="从声音工坊选择合成音频" style="width: 100%">
            <el-option
              v-for="audio in appStore.synthesizedAudios"
              :key="audio.id"
              :label="`${audio.voiceName} - ${audio.text.slice(0, 20)}...`"
              :value="audio.id"
            />
          </el-select>
          <div v-if="selectedAudioId" class="audio-preview">
            <AudioPlayer
              :src="appStore.synthesizedAudios.find(a => a.id === selectedAudioId)?.audioUrl || ''"
            />
          </div>
        </el-card>

        <!-- 引擎选择 -->
        <el-card style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><Cpu /></el-icon>
              <span>生成引擎</span>
            </div>
          </template>
          <el-radio-group v-model="engine" class="engine-group">
            <el-radio-button value="wav2lip">Wav2Lip本地</el-radio-button>
            <el-radio-button value="runway">Runway API</el-radio-button>
            <el-radio-button value="feiyin">飞影API</el-radio-button>
          </el-radio-group>

          <el-button
            type="primary"
            :loading="generating"
            :disabled="!faceFile || !selectedAudioId"
            @click="handleGenerate"
            style="width: 100%; margin-top: 20px"
            size="large"
          >
            <el-icon><VideoCameraFilled /></el-icon>
            生成数字人视频
          </el-button>
        </el-card>
      </div>

      <!-- 右侧：生成结果区 -->
      <div class="right-panel">
        <!-- 进度条 -->
        <el-card v-if="generating || progress > 0">
          <div class="progress-section">
            <span class="progress-label">生成进度</span>
            <el-progress
              :percentage="progress"
              :stroke-width="12"
              :format="() => progressText"
              striped
              striped-flow
            />
          </div>
        </el-card>

        <!-- 视频预览 -->
        <el-card style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><Film /></el-icon>
              <span>生成结果</span>
            </div>
          </template>
          <VideoPlayer :src="resultVideoUrl" :downloadable="true" />
        </el-card>

        <!-- 历史记录 -->
        <el-card style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><Clock /></el-icon>
              <span>历史生成</span>
            </div>
          </template>
          <div v-if="appStore.digitalHumanVideos.length === 0" class="empty-tip">
            暂无生成记录
          </div>
          <div
            v-for="video in appStore.digitalHumanVideos"
            :key="video.id"
            class="video-item"
          >
            <div class="video-info">
              <el-tag size="small">{{ video.engine }}</el-tag>
              <span class="video-time">{{ formatTime(video.createdAt) }}</span>
            </div>
            <VideoPlayer :src="video.videoUrl" :downloadable="true" />
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onBeforeUnmount } from 'vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../stores/app'
import { generateDigitalHuman, getDigitalHumanStatus } from '../api'
import AudioPlayer from '../components/AudioPlayer.vue'
import VideoPlayer from '../components/VideoPlayer.vue'
import type { UploadFile } from 'element-plus'

const appStore = useAppStore()

// 表单数据
const faceUploadRef = ref()
const faceFile = ref<File | null>(null)
const facePreviewUrl = ref('')
const selectedAudioId = ref('')
const engine = ref<'wav2lip' | 'runway' | 'feiyin'>('wav2lip')

// 生成状态
const generating = ref(false)
const progress = ref(0)
const progressText = ref('准备中...')
const resultVideoUrl = ref('')
const taskId = ref('')
let pollTimer: ReturnType<typeof setInterval> | null = null

function onFaceFileChange(file: UploadFile) {
  if (file.raw) {
    faceFile.value = file.raw
    facePreviewUrl.value = URL.createObjectURL(file.raw)
  }
}

function onFaceFileRemove() {
  faceFile.value = null
  facePreviewUrl.value = ''
}

// 生成数字人视频
async function handleGenerate() {
  if (!faceFile.value || !selectedAudioId) return
  generating.value = true
  progress.value = 0
  progressText.value = '正在提交任务...'

  try {
    const formData = new FormData()
    formData.append('face_image', faceFile.value)
    formData.append('audio_id', selectedAudioId.value)
    formData.append('engine', engine.value)

    const res: any = await generateDigitalHuman(formData)
    taskId.value = res.task_id || res.data?.task_id || ''
    progressText.value = '任务已提交，等待处理...'

    // 开始轮询状态
    startPolling()
  } catch {
    ElMessage.error('提交生成任务失败')
    generating.value = false
  }
}

// 轮询生成状态
function startPolling() {
  if (pollTimer) clearInterval(pollTimer)
  pollTimer = setInterval(async () => {
    if (!taskId.value) return
    try {
      const res: any = await getDigitalHumanStatus(taskId.value)
      const status = res.status || res.data?.status || ''
      const p = res.progress || res.data?.progress || 0

      progress.value = p

      if (status === 'completed') {
        const videoUrl = res.video_url || res.data?.video_url || ''
        resultVideoUrl.value = videoUrl
        appStore.digitalHumanVideos.push({
          id: taskId.value,
          imageUrl: facePreviewUrl.value,
          audioUrl: selectedAudioId.value,
          engine: engine.value,
          videoUrl,
          createdAt: new Date().toISOString(),
        })
        progress.value = 100
        progressText.value = '生成完成'
        generating.value = false
        stopPolling()
        ElMessage.success('数字人视频生成完成')
      } else if (status === 'failed') {
        progressText.value = '生成失败'
        generating.value = false
        stopPolling()
        ElMessage.error('数字人视频生成失败')
      } else {
        progressText.value = `处理中 ${p}%`
      }
    } catch {
      // 轮询失败不中断
    }
  }, 3000)
}

function stopPolling() {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
}

function formatTime(iso: string): string {
  return new Date(iso).toLocaleString('zh-CN')
}

onBeforeUnmount(() => {
  stopPolling()
})
</script>

<style scoped>
.digital-human-page {
  max-width: 1400px;
  margin: 0 auto;
}

.dh-layout {
  display: grid;
  grid-template-columns: 420px 1fr;
  gap: 24px;
}

@media (max-width: 1000px) {
  .dh-layout {
    grid-template-columns: 1fr;
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.upload-tip {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.face-preview {
  margin-top: 12px;
  border-radius: 8px;
  overflow: hidden;
  max-height: 200px;
}

.face-preview img {
  width: 100%;
  max-height: 200px;
  object-fit: contain;
  border-radius: 8px;
}

.audio-preview {
  margin-top: 12px;
}

.engine-group {
  width: 100%;
}

.engine-group .el-radio-button {
  flex: 1;
}

.progress-section {
  padding: 8px 0;
}

.progress-label {
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 12px;
  display: block;
}

.empty-tip {
  text-align: center;
  color: var(--text-muted);
  padding: 20px 0;
}

.video-item {
  padding: 12px;
  background-color: var(--bg-primary);
  border-radius: 8px;
  margin-bottom: 12px;
}

.video-info {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.video-time {
  font-size: 12px;
  color: var(--text-muted);
}
</style>
