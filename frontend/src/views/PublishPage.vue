<template>
  <div class="page-container publish-page">
    <h2 class="section-title">一键发布</h2>

    <div class="publish-layout">
      <!-- 左侧：封面生成 + 视频选择 -->
      <div class="left-panel">
        <!-- 封面图生成 -->
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><PictureFilled /></el-icon>
              <span>封面图生成</span>
            </div>
          </template>
          <el-input
            v-model="coverTitle"
            placeholder="输入视频标题"
            style="margin-bottom: 12px"
          />
          <el-input
            v-model="coverKeywords"
            placeholder="输入关键词（逗号分隔）"
            style="margin-bottom: 12px"
          />
          <el-select v-model="coverStyle" placeholder="选择封面风格" style="width: 100%; margin-bottom: 12px">
            <el-option label="科技感" value="科技感" />
            <el-option label="情感" value="情感" />
            <el-option label="悬疑" value="悬疑" />
            <el-option label="简约" value="简约" />
            <el-option label="潮流" value="潮流" />
          </el-select>
          <el-button
            type="primary"
            :loading="generatingCover"
            :disabled="!coverTitle"
            @click="handleGenerateCover"
            style="width: 100%"
          >
            <el-icon><MagicStick /></el-icon>
            生成封面
          </el-button>

          <!-- 封面预览 -->
          <div v-if="coverUrl" class="cover-preview">
            <img :src="coverUrl" alt="封面预览" />
            <el-button size="small" @click="downloadCover" style="margin-top: 8px">
              <el-icon><Download /></el-icon> 下载封面
            </el-button>
          </div>
        </el-card>

        <!-- 选择视频 -->
        <el-card style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><Film /></el-icon>
              <span>选择视频</span>
            </div>
          </template>
          <el-select v-model="selectedVideoId" placeholder="从混剪模块选择视频" style="width: 100%">
            <el-option
              v-for="v in appStore.editedVideos"
              :key="v.id"
              :label="v.title"
              :value="v.id"
            />
          </el-select>
          <div v-if="selectedVideoUrl" class="video-preview">
            <VideoPlayer :src="selectedVideoUrl" />
          </div>
        </el-card>
      </div>

      <!-- 右侧：发布配置 -->
      <div class="right-panel">
        <el-card>
          <template #header>
            <div class="card-header">
              <el-icon><Promotion /></el-icon>
              <span>发布配置</span>
            </div>
          </template>

          <!-- 基本信息 -->
          <div class="publish-form">
            <div class="form-row">
              <span class="form-label">视频标题</span>
              <el-input v-model="publishTitle" placeholder="输入发布标题" />
            </div>

            <div class="form-row">
              <span class="form-label">视频描述</span>
              <el-input
                v-model="publishDesc"
                type="textarea"
                :rows="4"
                placeholder="输入视频描述"
              />
            </div>

            <div class="form-row">
              <span class="form-label">标签</span>
              <div class="tags-input">
                <el-tag
                  v-for="tag in publishTags"
                  :key="tag"
                  closable
                  @close="removeTag(tag)"
                  style="margin-right: 6px; margin-bottom: 4px"
                >{{ tag }}</el-tag>
                <el-input
                  v-if="tagInputVisible"
                  ref="tagInputRef"
                  v-model="tagInputValue"
                  size="small"
                  style="width: 120px"
                  @keyup.enter="addTag"
                  @blur="addTag"
                />
                <el-button v-else size="small" @click="showTagInput">
                  + 添加标签
                </el-button>
              </div>
            </div>

            <!-- 发布平台 -->
            <div class="form-row">
              <span class="form-label">发布平台</span>
              <el-checkbox-group v-model="selectedPlatforms">
                <el-checkbox value="douyin" border>
                  <span class="platform-name">📱 抖音</span>
                </el-checkbox>
                <el-checkbox value="xiaohongshu" border>
                  <span class="platform-name">📕 小红书</span>
                </el-checkbox>
                <el-checkbox value="bilibili" border>
                  <span class="platform-name">📺 B站</span>
                </el-checkbox>
              </el-checkbox-group>
            </div>

            <!-- 各平台单独配置 -->
            <div v-if="selectedPlatforms.length" class="platform-configs">
              <el-collapse v-model="expandedPlatforms">
                <el-collapse-item
                  v-for="p in selectedPlatforms"
                  :key="p"
                  :title="platformLabels[p]"
                  :name="p"
                >
                  <div class="platform-config-form">
                    <el-input
                      v-model="platformConfigs[p].title"
                      placeholder="平台标题（留空使用通用标题）"
                      style="margin-bottom: 8px"
                    />
                    <el-input
                      v-model="platformConfigs[p].desc"
                      type="textarea"
                      :rows="2"
                      placeholder="平台描述（留空使用通用描述）"
                    />
                  </div>
                </el-collapse-item>
              </el-collapse>
            </div>
          </div>

          <!-- 发布按钮 -->
          <el-button
            type="primary"
            size="large"
            :loading="publishing"
            :disabled="!selectedVideoId || selectedPlatforms.length === 0"
            @click="handlePublish"
            style="width: 100%; margin-top: 24px"
          >
            <el-icon><Promotion /></el-icon>
            一键发布
          </el-button>
        </el-card>

        <!-- 发布结果 -->
        <el-card v-if="publishResults.length" style="margin-top: 20px">
          <template #header>
            <div class="card-header">
              <el-icon><CircleCheck /></el-icon>
              <span>发布结果</span>
            </div>
          </template>
          <div class="result-list">
            <div
              v-for="r in publishResults"
              :key="r.platform"
              class="result-item"
              :class="{ success: r.success, failed: !r.success }"
            >
              <span class="result-platform">{{ platformLabels[r.platform] }}</span>
              <el-icon v-if="r.success" color="#52c41a"><CircleCheckFilled /></el-icon>
              <el-icon v-else color="#f5222d"><CircleCloseFilled /></el-icon>
              <span class="result-msg">{{ r.message }}</span>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { useAppStore } from '../stores/app'
import { generateCover, publishVideo } from '../api'
import VideoPlayer from '../components/VideoPlayer.vue'

const appStore = useAppStore()

// 封面
const coverTitle = ref('')
const coverKeywords = ref('')
const coverStyle = ref('科技感')
const generatingCover = ref(false)
const coverUrl = ref('')

// 视频选择
const selectedVideoId = ref('')
const selectedVideoUrl = computed(() => {
  const v = appStore.editedVideos.find(v => v.id === selectedVideoId.value)
  return v?.videoUrl || ''
})

// 发布配置
const publishTitle = ref('')
const publishDesc = ref('')
const publishTags = ref<string[]>([])
const tagInputVisible = ref(false)
const tagInputValue = ref('')
const tagInputRef = ref()
const selectedPlatforms = ref<string[]>([])
const expandedPlatforms = ref<string[]>([])

// 各平台单独配置
const platformConfigs = ref<Record<string, { title: string; desc: string }>>({
  douyin: { title: '', desc: '' },
  xiaohongshu: { title: '', desc: '' },
  bilibili: { title: '', desc: '' },
})

const platformLabels: Record<string, string> = {
  douyin: '📱 抖音',
  xiaohongshu: '📕 小红书',
  bilibili: '📺 B站',
}

// 发布状态
const publishing = ref(false)
const publishResults = ref<{ platform: string; success: boolean; message: string }[]>([])

// 生成封面
async function handleGenerateCover() {
  if (!coverTitle.value) return
  generatingCover.value = true
  try {
    const res: any = await generateCover({
      title: coverTitle.value,
      keywords: coverKeywords.value,
      style: coverStyle.value,
    })
    coverUrl.value = res.cover_url || res.data?.cover_url || ''
    ElMessage.success('封面生成完成')
  } catch {
    ElMessage.error('封面生成失败')
  } finally {
    generatingCover.value = false
  }
}

// 下载封面
function downloadCover() {
  if (coverUrl.value) {
    const a = document.createElement('a')
    a.href = coverUrl.value
    a.download = 'cover.png'
    a.click()
  }
}

// 标签输入
function showTagInput() {
  tagInputVisible.value = true
  nextTick(() => tagInputRef.value?.focus())
}

function addTag() {
  if (tagInputValue.value && !publishTags.value.includes(tagInputValue.value)) {
    publishTags.value.push(tagInputValue.value)
  }
  tagInputVisible.value = false
  tagInputValue.value = ''
}

function removeTag(tag: string) {
  publishTags.value = publishTags.value.filter(t => t !== tag)
}

// 一键发布
async function handlePublish() {
  if (!selectedVideoId.value || selectedPlatforms.value.length === 0) return
  publishing.value = true
  publishResults.value = []

  try {
    const res: any = await publishVideo({
      video_id: selectedVideoId.value,
      cover_url: coverUrl.value,
      title: publishTitle.value || coverTitle.value,
      description: publishDesc.value,
      tags: publishTags.value,
      platforms: selectedPlatforms.value,
      platform_configs: platformConfigs.value,
    })

    const results = res.results || res.data?.results || []
    publishResults.value = results.map((r: any) => ({
      platform: r.platform,
      success: r.success,
      message: r.message || (r.success ? '发布成功' : '发布失败'),
    }))
    ElMessage.success('发布流程已完成')
  } catch {
    ElMessage.error('发布请求失败')
  } finally {
    publishing.value = false
  }
}
</script>

<style scoped>
.publish-page {
  max-width: 1400px;
  margin: 0 auto;
}

.publish-layout {
  display: grid;
  grid-template-columns: 420px 1fr;
  gap: 24px;
}

@media (max-width: 1000px) {
  .publish-layout {
    grid-template-columns: 1fr;
  }
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.cover-preview {
  margin-top: 16px;
  text-align: center;
}

.cover-preview img {
  max-width: 100%;
  max-height: 200px;
  border-radius: 8px;
  object-fit: contain;
}

.video-preview {
  margin-top: 12px;
}

.publish-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 600;
}

.tags-input {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px;
}

.platform-name {
  font-size: 14px;
}

.platform-configs {
  margin-top: 8px;
}

.platform-config-form {
  padding: 8px 0;
}

/* 发布结果 */
.result-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.result-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 8px;
  background-color: var(--bg-primary);
}

.result-item.success {
  border-left: 3px solid var(--success);
}

.result-item.failed {
  border-left: 3px solid var(--danger);
}

.result-platform {
  font-weight: 600;
  min-width: 80px;
  color: var(--text-primary);
}

.result-msg {
  color: var(--text-secondary);
  font-size: 13px;
}
</style>
