<template>
  <div class="page-container monitor-page">
    <h2 class="section-title">监控台</h2>

    <!-- 顶部统计卡片 -->
    <div class="stats-grid">
      <div class="stat-card total">
        <div class="stat-value">{{ models.length }}</div>
        <div class="stat-label">模型总数</div>
      </div>
      <div class="stat-card running">
        <div class="stat-value">{{ runningCount }}</div>
        <div class="stat-label">运行中</div>
      </div>
      <div class="stat-card error">
        <div class="stat-value">{{ errorCount }}</div>
        <div class="stat-label">异常</div>
      </div>
    </div>

    <!-- 模型状态卡片网格 -->
    <div class="models-grid">
      <div
        v-for="model in models"
        :key="model.id"
        class="model-card"
        :class="model.status"
      >
        <div class="model-header">
          <span class="status-dot" :class="model.status"></span>
          <span class="model-name">{{ model.name }}</span>
        </div>
        <div class="model-info">
          <div class="info-row">
            <span class="info-label">状态</span>
            <span class="info-value" :class="model.status">{{ statusText(model.status) }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">延迟</span>
            <span class="info-value">{{ model.latency }}ms</span>
          </div>
          <div class="info-row">
            <span class="info-label">最后检测</span>
            <span class="info-value">{{ model.lastCheck }}</span>
          </div>
        </div>
        <el-button
          v-if="model.status === 'error'"
          type="danger"
          size="small"
          @click="handleRestart(model.id)"
          :loading="model.restarting"
          style="width: 100%; margin-top: 12px"
        >
          <el-icon><RefreshRight /></el-icon>
          重启
        </el-button>
      </div>
    </div>

    <!-- 实时日志 -->
    <div class="log-section">
      <div class="log-header">
        <h3 class="section-title">实时日志</h3>
        <el-button size="small" @click="fetchLogs">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      <div class="terminal-log" ref="logContainer">
        <div v-for="(log, idx) in logs" :key="idx" class="log-line">
          <span class="log-time">[{{ log.time }}]</span>
          <span class="log-level" :class="log.level">{{ log.level.toUpperCase() }}</span>
          <span class="log-msg">{{ log.message }}</span>
        </div>
        <div v-if="logs.length === 0" class="log-empty">等待日志...</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { ElMessage } from 'element-plus'
import { getModelStatus, restartModel, getLogs } from '../api'

// 模型接口
interface ModelItem {
  id: string
  name: string
  status: 'online' | 'error' | 'offline'
  latency: number
  lastCheck: string
  restarting?: boolean
}

// 日志接口
interface LogItem {
  time: string
  level: 'info' | 'warn' | 'error' | 'debug'
  message: string
}

const models = ref<ModelItem[]>([])
const logs = ref<LogItem[]>([])
const logContainer = ref<HTMLElement | null>(null)

let pollTimer: ReturnType<typeof setInterval> | null = null

// 统计
const runningCount = computed(() => models.value.filter(m => m.status === 'online').length)
const errorCount = computed(() => models.value.filter(m => m.status === 'error').length)

function statusText(status: string): string {
  const map: Record<string, string> = {
    online: '运行中',
    error: '异常',
    offline: '离线',
  }
  return map[status] || status
}

// 获取模型状态
async function fetchModelStatus() {
  try {
    const res: any = await getModelStatus()
    const data = res.models || res.data?.models || []
    models.value = data.map((m: any) => ({
      id: m.id,
      name: m.name,
      status: m.status || 'offline',
      latency: m.latency || 0,
      lastCheck: m.last_check || '--',
    }))
  } catch {
    // 加载默认数据用于演示
    models.value = [
      { id: '1', name: 'OpenAI GPT-4', status: 'online', latency: 320, lastCheck: '刚刚' },
      { id: '2', name: 'Claude 3.5', status: 'online', latency: 280, lastCheck: '刚刚' },
      { id: '3', name: 'Ollama (本地)', status: 'offline', latency: 0, lastCheck: '5分钟前' },
      { id: '4', name: 'ElevenLabs', status: 'online', latency: 450, lastCheck: '刚刚' },
      { id: '5', name: 'RVC (本地)', status: 'error', latency: 0, lastCheck: '2分钟前' },
      { id: '6', name: 'Wav2Lip (本地)', status: 'offline', latency: 0, lastCheck: '10分钟前' },
      { id: '7', name: 'Runway API', status: 'online', latency: 1200, lastCheck: '刚刚' },
      { id: '8', name: 'Edge-TTS', status: 'online', latency: 150, lastCheck: '刚刚' },
      { id: '9', name: 'CosyVoice', status: 'offline', latency: 0, lastCheck: '30分钟前' },
      { id: '10', name: 'Pexels API', status: 'online', latency: 200, lastCheck: '刚刚' },
      { id: '11', name: '飞影 API', status: 'error', latency: 0, lastCheck: '1分钟前' },
    ]
  }
}

// 获取日志
async function fetchLogs() {
  try {
    const res: any = await getLogs(50)
    logs.value = res.logs || res.data?.logs || []
  } catch {
    // 演示日志
    logs.value = [
      { time: '14:32:01', level: 'info', message: '系统启动完成，所有服务就绪' },
      { time: '14:32:05', level: 'info', message: 'OpenAI GPT-4 健康检查通过，延迟: 320ms' },
      { time: '14:32:05', level: 'info', message: 'Claude 3.5 健康检查通过，延迟: 280ms' },
      { time: '14:32:06', level: 'warn', message: 'RVC (本地) 响应超时，尝试重连...' },
      { time: '14:32:10', level: 'error', message: 'RVC (本地) 连接失败: Connection refused' },
      { time: '14:32:10', level: 'error', message: '飞影 API 返回 503 Service Unavailable' },
      { time: '14:32:15', level: 'info', message: 'Edge-TTS 健康检查通过，延迟: 150ms' },
      { time: '14:32:16', level: 'debug', message: '定时任务: 5秒健康检查轮询执行中' },
    ]
  }
  // 自动滚动到底部
  setTimeout(() => {
    if (logContainer.value) {
      logContainer.value.scrollTop = logContainer.value.scrollHeight
    }
  }, 100)
}

// 重启模型
async function handleRestart(modelId: string) {
  const model = models.value.find(m => m.id === modelId)
  if (model) model.restarting = true
  try {
    await restartModel(modelId)
    ElMessage.success('重启命令已发送')
    // 3秒后刷新状态
    setTimeout(() => fetchModelStatus(), 3000)
  } catch {
    ElMessage.error('重启失败')
  } finally {
    if (model) model.restarting = false
  }
}

// 启动自动轮询
onMounted(() => {
  fetchModelStatus()
  fetchLogs()
  // 每5秒刷新
  pollTimer = setInterval(() => {
    fetchModelStatus()
    fetchLogs()
  }, 5000)
})

onBeforeUnmount(() => {
  if (pollTimer) {
    clearInterval(pollTimer)
    pollTimer = null
  }
})
</script>

<style scoped>
.monitor-page {
  max-width: 1200px;
  margin: 0 auto;
}

/* 统计卡片 */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  padding: 24px;
  border-radius: 12px;
  text-align: center;
  border: 1px solid var(--border-color);
}

.stat-card.total {
  background: linear-gradient(135deg, rgba(26, 115, 232, 0.2), rgba(26, 115, 232, 0.05));
}

.stat-card.running {
  background: linear-gradient(135deg, rgba(82, 196, 26, 0.2), rgba(82, 196, 26, 0.05));
}

.stat-card.error {
  background: linear-gradient(135deg, rgba(245, 34, 45, 0.2), rgba(245, 34, 45, 0.05));
}

.stat-value {
  font-size: 36px;
  font-weight: 700;
  margin-bottom: 4px;
}

.stat-card.total .stat-value {
  color: var(--accent-light);
}

.stat-card.running .stat-value {
  color: var(--success);
}

.stat-card.error .stat-value {
  color: var(--danger);
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
}

/* 模型卡片网格 */
.models-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
  margin-bottom: 32px;
}

.model-card {
  padding: 20px;
  background-color: var(--bg-secondary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  transition: all 0.2s;
}

.model-card:hover {
  border-color: var(--accent);
}

.model-card.error {
  border-color: var(--danger);
}

.model-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 16px;
}

.model-name {
  font-weight: 600;
  font-size: 15px;
  color: var(--text-primary);
}

.model-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-label {
  font-size: 13px;
  color: var(--text-muted);
}

.info-value {
  font-size: 13px;
  color: var(--text-primary);
}

.info-value.online {
  color: var(--success);
}

.info-value.error {
  color: var(--danger);
}

.info-value.offline {
  color: var(--text-muted);
}

/* 日志区域 */
.log-section {
  margin-top: 8px;
}

.log-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.log-header .section-title {
  margin-bottom: 0;
}

.log-line {
  display: flex;
  gap: 12px;
  line-height: 1.8;
}

.log-time {
  color: #00cc66;
  opacity: 0.7;
}

.log-level {
  font-weight: 600;
  min-width: 48px;
}

.log-level.info {
  color: #00ff41;
}

.log-level.warn {
  color: #faad14;
}

.log-level.error {
  color: #ff4d4f;
}

.log-level.debug {
  color: #888;
}

.log-msg {
  color: #00ff41;
}

.log-empty {
  color: #555;
  font-style: italic;
}

/* 响应式 */
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
  }
  .stat-value {
    font-size: 24px;
  }
}
</style>
