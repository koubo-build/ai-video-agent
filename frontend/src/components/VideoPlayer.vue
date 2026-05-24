<template>
  <div class="video-player">
    <div class="video-wrapper" v-if="src">
      <video
        ref="videoRef"
        :src="src"
        controls
        controlsList="nodownload"
        class="video-element"
        @ended="playing = false"
      />
    </div>
    <div class="video-placeholder" v-else>
      <el-icon :size="48" color="#6c6c80"><Film /></el-icon>
      <p>暂无视频</p>
    </div>
    <div class="video-actions" v-if="src && downloadable">
      <el-button type="primary" size="small" @click="onDownload">
        <el-icon><Download /></el-icon>
        下载视频
      </el-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { Film, Download } from '@element-plus/icons-vue'

const props = defineProps<{
  src: string
  downloadable?: boolean
}>()

const videoRef = ref<HTMLVideoElement | null>(null)
const playing = ref(false)

function onDownload() {
  if (props.src) {
    const a = document.createElement('a')
    a.href = props.src
    a.download = 'video.mp4'
    a.click()
  }
}
</script>

<style scoped>
.video-player {
  width: 100%;
}

.video-wrapper {
  width: 100%;
  border-radius: 8px;
  overflow: hidden;
  background-color: #000;
}

.video-element {
  width: 100%;
  display: block;
  max-height: 400px;
}

.video-placeholder {
  width: 100%;
  height: 200px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background-color: var(--bg-primary);
  border-radius: 8px;
  border: 2px dashed var(--border-color);
  color: var(--text-muted);
  gap: 8px;
}

.video-actions {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}
</style>
