<template>
  <div class="page-container video-edit-page">
    <h2 class="section-title">视频混剪</h2>

    <!-- 步骤条 -->
    <el-steps :active="currentStep" finish-status="success" align-center class="edit-steps">
      <el-step title="选择文案" />
      <el-step title="数字人视频" />
      <el-step title="选择风格" />
      <el-step title="背景素材" />
      <el-step title="背景音乐" />
      <el-step title="字幕设置" />
    </el-steps>

    <div class="step-content">
      <!-- 步骤1：选择文案 -->
      <div v-show="currentStep === 0" class="step-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><Document /></el-icon>
              <span>选择文案</span>
            </div>
          </template>
          <el-radio-group v-model="scriptSource" style="margin-bottom: 16px">
            <el-radio value="from-module">从文案模块导入</el-radio>
            <el-radio value="manual">手动输入</el-radio>
          </el-radio-group>

          <div v-if="scriptSource === 'from-module'">
            <el-input
              v-model="scriptText"
              type="textarea"
              :rows="6"
              :disabled="!scriptSource"
              placeholder="从文案模块导入的文案"
            />
          </div>
          <div v-else>
            <el-input
              v-model="scriptText"
              type="textarea"
              :rows="6"
              placeholder="手动输入文案内容"
            />
          </div>
        </el-card>
      </div>

      <!-- 步骤2：选择数字人视频 -->
      <div v-show="currentStep === 1" class="step-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><UserFilled /></el-icon>
              <span>选择数字人视频</span>
            </div>
          </template>
          <el-select v-model="selectedDhVideoId" placeholder="选择数字人模块生成的视频" style="width: 100%">
            <el-option
              v-for="v in appStore.digitalHumanVideos"
              :key="v.id"
              :label="`${v.engine} - ${formatTime(v.createdAt)}`"
              :value="v.id"
            />
          </el-select>
          <div v-if="selectedDhVideoUrl" class="video-preview">
            <VideoPlayer :src="selectedDhVideoUrl" />
          </div>
        </el-card>
      </div>

      <!-- 步骤3：选择风格 -->
      <div v-show="currentStep === 2" class="step-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><Brush /></el-icon>
              <span>选择风格</span>
            </div>
          </template>
          <div class="style-grid">
            <div
              v-for="s in styles"
              :key="s.value"
              class="style-card"
              :class="{ active: selectedStyle === s.value }"
              @click="selectedStyle = s.value"
            >
              <div class="style-icon" :style="{ background: s.gradient }">
                {{ s.emoji }}
              </div>
              <span class="style-name">{{ s.label }}</span>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 步骤4：背景素材 -->
      <div v-show="currentStep === 3" class="step-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><PictureFilled /></el-icon>
              <span>背景素材</span>
            </div>
          </template>
          <el-radio-group v-model="bgSource" style="margin-bottom: 16px">
            <el-radio value="pexels">自动搜索Pexels匹配</el-radio>
            <el-radio value="upload">手动上传</el-radio>
          </el-radio-group>

          <div v-if="bgSource === 'pexels'">
            <el-input
              v-model="pexelsQuery"
              placeholder="输入搜索关键词"
              style="margin-bottom: 12px"
            >
              <template #append>
                <el-button @click="handleSearchPexels" :loading="searchingPexels">
                  搜索
                </el-button>
              </template>
            </el-input>
            <div v-if="pexelsResults.length" class="pexels-grid">
              <div
                v-for="item in pexelsResults"
                :key="item.url"
                class="pexels-item"
                :class="{ active: selectedBgUrl === item.url }"
                @click="selectedBgUrl = item.url"
              >
                <img :src="item.thumbnail" :alt="item.description" />
              </div>
            </div>
          </div>

          <div v-else>
            <el-upload
              :auto-upload="false"
              :limit="1"
              accept="image/*,video/*"
              :on-change="onBgFileChange"
              drag
            >
              <el-icon :size="40" color="#6c6c80"><UploadFilled /></el-icon>
              <div class="el-upload__text">拖拽素材到此处，或<em>点击上传</em></div>
            </el-upload>
          </div>
        </el-card>
      </div>

      <!-- 步骤5：背景音乐 -->
      <div v-show="currentStep === 4" class="step-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><Headset /></el-icon>
              <span>背景音乐</span>
            </div>
          </template>
          <div class="music-category">
            <el-radio-group v-model="musicCategory" style="margin-bottom: 16px">
              <el-radio-button value="科技感">科技感</el-radio-button>
              <el-radio-button value="情感">情感</el-radio-button>
              <el-radio-button value="悬疑">悬疑</el-radio-button>
            </el-radio-group>
          </div>
          <div class="music-list">
            <div
              v-for="m in musicList"
              :key="m.url"
              class="music-item"
              :class="{ active: selectedBgMusic === m.url }"
              @click="selectedBgMusic = m.url"
            >
              <el-icon><VideoPlay /></el-icon>
              <span class="music-name">{{ m.name }}</span>
              <span class="music-duration">{{ m.duration }}</span>
            </div>
            <div v-if="musicList.length === 0" class="empty-tip">暂无音乐，请选择分类</div>
          </div>
        </el-card>
      </div>

      <!-- 步骤6：字幕设置 -->
      <div v-show="currentStep === 5" class="step-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><EditPen /></el-icon>
              <span>字幕设置</span>
            </div>
          </template>
          <div class="subtitle-form">
            <div class="form-row">
              <span class="form-label">字体</span>
              <el-select v-model="subtitleConfig.font" style="width: 200px">
                <el-option label="思源黑体" value="NotoSansSC" />
                <el-option label="思源宋体" value="NotoSerifSC" />
                <el-option label="阿里巴巴普惠体" value="AlibabaPuHuiTi" />
              </el-select>
            </div>
            <div class="form-row">
              <span class="form-label">大小</span>
              <el-slider v-model="subtitleConfig.size" :min="20" :max="72" :step="2" style="width: 300px" />
              <span class="size-value">{{ subtitleConfig.size }}px</span>
            </div>
            <div class="form-row">
              <span class="form-label">颜色</span>
              <el-color-picker v-model="subtitleConfig.color" />
            </div>
            <div class="form-row">
              <span class="form-label">位置</span>
              <el-radio-group v-model="subtitleConfig.position">
                <el-radio-button value="top">顶部</el-radio-button>
                <el-radio-button value="center">居中</el-radio-button>
                <el-radio-button value="bottom">底部</el-radio-button>
              </el-radio-group>
            </div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 底部操作栏 -->
    <div class="step-actions">
      <el-button v-if="currentStep > 0" @click="currentStep--">
        <el-icon><ArrowLeft /></el-icon> 上一步
      </el-button>
      <el-button v-if="currentStep < 5" type="primary" @click="currentStep++">
        下一步 <el-icon><ArrowRight /></el-icon>
      </el-button>
      <el-button
        v-if="currentStep === 5"
        type="success"
        :loading="composing"
        @click="handleCompose"
        size="large"
      >
        <el-icon><Film /></el-icon> 开始合成
      </el-button>
    </div>

    <!-- 合成进度 + 结果 -->
    <div v-if="composing || composeProgress > 0" class="compose-section">
      <el-card>
        <div class="progress-section">
          <span class="progress-label">视频合成进度</span>
          <el-progress
            :percentage="composeProgress"
            :stroke-width="12"
            :format="() => composeProgressText"
            striped
            striped-flow
          />
        </div>
      </el-card>
    </div>

    <div v-if="composeResultUrl" class="result-section">
      <el-card>
        <template #header>
          <div class="card-header">
            <el-icon><Film /></el-icon>
            <span>成品视频</span>
          </div>
        </template>
        <VideoPlayer :src="composeResultUrl" :downloadable="true" />
        <div class="result-actions">
          <el-button type="primary" @click="goToPublish">
            <el-icon><Promotion /></el-icon> 去发布
          </el-button>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../stores/app'
import { useScriptStore } from '../stores/script'
import { searchPexels, getBgMusic, composeVideo, getComposeStatus, uploadBackground } from '../api'
import VideoPlayer from '../components/VideoPlayer.vue'
import type { UploadFile } from 'element-plus'

const router = useRouter()
const appStore = useAppStore()
const scriptStore = useScriptStore()

const currentStep = ref(0)

// 步骤1：文案
const scriptSource = ref<'from-module' | 'manual'>('from-module')
const scriptText = ref('')

// 步骤2：数字人视频
const selectedDhVideoId = ref('')

// 步骤3：风格
const selectedStyle = ref<'科技感' | '情感' | '悬疑'>('科技感')
const styles = [
  { value: '科技感', label: '科技感', emoji: '🚀', gradient: 'linear-gradient(135deg, #667eea, #764ba2)' },
  { value: '情感', label: '情感', emoji: '💖', gradient: 'linear-gradient(135deg, #f093fb, #f5576c)' },
  { value: '悬疑', label: '悬疑', emoji: '🔮', gradient: 'linear-gradient(135deg, #0c3483, #a2b6df)' },
]

// 步骤4：背景
const bgSource = ref<'pexels' | 'upload'>('pexels')
const pexelsQuery = ref('')
const searchingPexels = ref(false)
const pexelsResults = ref<{ url: string; thumbnail: string; description: string }[]>([])
const selectedBgUrl = ref('')
const bgUploadFile = ref<File | null>(null)

// 步骤5：音乐
const musicCategory = ref('科技感')
const musicList = ref<{ name: string; url: string; duration: string }[]>([])
const selectedBgMusic = ref('')

// 步骤6：字幕
const subtitleConfig = ref({
  font: 'NotoSansSC',
  size: 36,
  color: '#ffffff',
  position: 'bottom',
})

// 合成
const composing = ref(false)
const composeProgress = ref(0)
const composeProgressText = ref('准备中...')
const composeResultUrl = ref('')
const composeTaskId = ref('')
let composePollTimer: ReturnType<typeof setInterval> | null = null

// 从文案模块导入
onMounted(() => {
  if (scriptStore.rewrittenText) {
    scriptText.value = scriptStore.rewrittenText
  } else if (scriptStore.originalText) {
    scriptText.value = scriptStore.originalText
  }
  loadMusic()
})

// 选中数字人视频URL
const selectedDhVideoUrl = computed(() => {
  const v = appStore.digitalHumanVideos.find(v => v.id === selectedDhVideoId.value)
  return v?.videoUrl || ''
})

// 搜索Pexels
async function handleSearchPexels() {
  if (!pexelsQuery.value.trim()) return
  searchingPexels.value = true
  try {
    const res: any = await searchPexels(pexelsQuery.value, selectedStyle.value)
    pexelsResults.value = res.results || res.data?.results || []
  } catch {
    ElMessage.error('搜索素材失败')
  } finally {
    searchingPexels.value = false
  }
}

function onBgFileChange(file: UploadFile) {
  if (file.raw) bgUploadFile.value = file.raw
}

// 加载音乐
async function loadMusic() {
  try {
    const res: any = await getBgMusic(musicCategory.value)
    musicList.value = res.music || res.data?.music || []
  } catch {
    // 使用默认列表
    musicList.value = [
      { name: '科技未来01', url: '/music/tech01.mp3', duration: '2:30' },
      { name: '科技未来02', url: '/music/tech02.mp3', duration: '3:15' },
    ]
  }
}

// 合成视频
async function handleCompose() {
  composing.value = true
  composeProgress.value = 0
  composeProgressText.value = '正在提交合成任务...'

  try {
    let bgUrl = selectedBgUrl.value
    // 如果手动上传，先上传
    if (bgSource.value === 'upload' && bgUploadFile.value) {
      const formData = new FormData()
      formData.append('file', bgUploadFile.value)
      const uploadRes: any = await uploadBackground(formData)
      bgUrl = uploadRes.url || uploadRes.data?.url || ''
    }

    const res: any = await composeVideo({
      script_id: '',
      digital_human_video_id: selectedDhVideoId.value,
      style: selectedStyle.value,
      background_url: bgUrl,
      bg_music_url: selectedBgMusic.value,
      subtitle_config: subtitleConfig.value,
    })

    composeTaskId.value = res.task_id || res.data?.task_id || ''
    startComposePolling()
  } catch {
    ElMessage.error('提交合成任务失败')
    composing.value = false
  }
}

function startComposePolling() {
  if (composePollTimer) clearInterval(composePollTimer)
  composePollTimer = setInterval(async () => {
    if (!composeTaskId.value) return
    try {
      const res: any = await getComposeStatus(composeTaskId.value)
      const status = res.status || res.data?.status || ''
      const p = res.progress || res.data?.progress || 0
      composeProgress.value = p

      if (status === 'completed') {
        const videoUrl = res.video_url || res.data?.video_url || ''
        composeResultUrl.value = videoUrl
        composeProgress.value = 100
        composeProgressText.value = '合成完成'
        composing.value = false
        stopComposePolling()

        appStore.editedVideos.push({
          id: composeTaskId.value,
          title: scriptText.value.slice(0, 20) + '...',
          videoUrl,
          createdAt: new Date().toISOString(),
        })
        ElMessage.success('视频合成完成')
      } else if (status === 'failed') {
        composeProgressText.value = '合成失败'
        composing.value = false
        stopComposePolling()
        ElMessage.error('视频合成失败')
      } else {
        composeProgressText.value = `合成中 ${p}%`
      }
    } catch {
      // 轮询失败不中断
    }
  }, 3000)
}

function stopComposePolling() {
  if (composePollTimer) {
    clearInterval(composePollTimer)
    composePollTimer = null
  }
}

function goToPublish() {
  router.push('/publish')
}

function formatTime(iso: string): string {
  return new Date(iso).toLocaleString('zh-CN')
}

onBeforeUnmount(() => {
  stopComposePolling()
})
</script>

<style scoped>
.video-edit-page {
  max-width: 1200px;
  margin: 0 auto;
}

.edit-steps {
  margin-bottom: 32px;
  padding: 16px 0;
}

.step-panel {
  min-height: 300px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

/* 风格卡片 */
.style-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.style-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 24px;
  background-color: var(--bg-primary);
  border-radius: 12px;
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.3s;
}

.style-card:hover {
  border-color: var(--accent);
}

.style-card.active {
  border-color: var(--accent);
  box-shadow: 0 0 16px var(--accent-glow);
}

.style-icon {
  width: 64px;
  height: 64px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.style-name {
  font-weight: 600;
  color: var(--text-primary);
}

/* Pexels网格 */
.pexels-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 12px;
  margin-top: 12px;
}

.pexels-item {
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid transparent;
  cursor: pointer;
  transition: border-color 0.2s;
}

.pexels-item:hover {
  border-color: var(--accent);
}

.pexels-item.active {
  border-color: var(--accent);
  box-shadow: 0 0 12px var(--accent-glow);
}

.pexels-item img {
  width: 100%;
  height: 100px;
  object-fit: cover;
  display: block;
}

/* 音乐列表 */
.music-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.music-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background-color: var(--bg-primary);
  border-radius: 8px;
  cursor: pointer;
  border: 1px solid transparent;
  transition: all 0.2s;
}

.music-item:hover {
  border-color: var(--accent);
}

.music-item.active {
  border-color: var(--accent);
  background-color: var(--bg-hover);
}

.music-name {
  flex: 1;
  color: var(--text-primary);
}

.music-duration {
  color: var(--text-muted);
  font-size: 13px;
}

/* 字幕表单 */
.subtitle-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: flex;
  align-items: center;
  gap: 16px;
}

.form-label {
  min-width: 50px;
  color: var(--text-secondary);
  font-size: 14px;
}

.size-value {
  color: var(--text-secondary);
  font-size: 13px;
  min-width: 45px;
}

/* 操作栏 */
.step-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 24px;
  padding: 20px 0;
  border-top: 1px solid var(--border-color);
}

.compose-section,
.result-section {
  margin-top: 24px;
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

.result-actions {
  margin-top: 16px;
  display: flex;
  justify-content: flex-end;
}

.empty-tip {
  text-align: center;
  color: var(--text-muted);
  padding: 20px 0;
}

.video-preview {
  margin-top: 12px;
}
</style>
