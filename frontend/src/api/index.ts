import axios from 'axios'
import { useAppStore } from '../stores/app'

// 创建Axios实例
const request = axios.create({
  baseURL: '/api',
  timeout: 120000, // 2分钟超时（视频生成等耗时操作）
})

// 请求拦截器
request.interceptors.request.use(
  (config) => {
    // 可在此添加token等认证信息
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    console.error('API请求失败:', error)
    return Promise.reject(error)
  }
)

// ==========================================
// 文案相关API
// ==========================================

/** 从URL提取文案 */
export function extractScript(url: string) {
  return request.post('/script/extract', { url })
}

/** 改写文案 */
export function rewriteScript(data: {
  text: string
  style: string
  model: string
  mode: string
}) {
  return request.post('/script/rewrite', data)
}

/** 生成标题 */
export function generateTitle(data: {
  text: string
  style: string
  model: string
  mode: string
}) {
  return request.post('/script/generate-title', data)
}

// ==========================================
// 声音相关API
// ==========================================

/** 声音克隆 */
export function cloneVoice(data: FormData) {
  return request.post('/voice/clone', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 获取已克隆声音列表 */
export function getClonedVoices() {
  return request.get('/voice/cloned')
}

/** 删除已克隆声音 */
export function deleteClonedVoice(id: string) {
  return request.delete(`/voice/cloned/${id}`)
}

/** 语音合成 */
export function synthesizeVoice(data: {
  text: string
  voice_id: string
  engine: string
}) {
  return request.post('/voice/synthesize', data)
}

/** 获取Edge-TTS预设声音列表 */
export function getEdgeTtsVoices() {
  return request.get('/voice/edge-tts-voices')
}

// ==========================================
// 数字人相关API
// ==========================================

/** 生成数字人视频 */
export function generateDigitalHuman(data: FormData) {
  return request.post('/digital-human/generate', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 查询数字人视频生成状态 */
export function getDigitalHumanStatus(taskId: string) {
  return request.get(`/digital-human/status/${taskId}`)
}

// ==========================================
// 视频混剪相关API
// ==========================================

/** 搜索Pexels背景素材 */
export function searchPexels(query: string, style: string) {
  return request.get('/video-edit/search-pexels', { params: { query, style } })
}

/** 上传背景素材 */
export function uploadBackground(data: FormData) {
  return request.post('/video-edit/upload-background', data, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 获取背景音乐列表 */
export function getBgMusic(category: string) {
  return request.get('/video-edit/bg-music', { params: { category } })
}

/** 合成视频 */
export function composeVideo(data: {
  script_id: string
  digital_human_video_id: string
  style: string
  background_url: string
  bg_music_url: string
  subtitle_config: {
    font: string
    size: number
    color: string
    position: string
  }
}) {
  return request.post('/video-edit/compose', data)
}

/** 查询视频合成状态 */
export function getComposeStatus(taskId: string) {
  return request.get(`/video-edit/status/${taskId}`)
}

// ==========================================
// 一键发布相关API
// ==========================================

/** 生成封面图 */
export function generateCover(data: {
  title: string
  keywords: string
  style: string
}) {
  return request.post('/publish/generate-cover', data)
}

/** 发布视频 */
export function publishVideo(data: {
  video_id: string
  cover_url: string
  title: string
  description: string
  tags: string[]
  platforms: string[]
  platform_configs: Record<string, any>
}) {
  return request.post('/publish/publish', data)
}

// ==========================================
// 监控台相关API
// ==========================================

/** 获取所有模型状态 */
export function getModelStatus() {
  return request.get('/monitor/models')
}

/** 重启模型 */
export function restartModel(modelId: string) {
  return request.post(`/monitor/restart/${modelId}`)
}

/** 获取实时日志 */
export function getLogs(limit: number = 50) {
  return request.get('/monitor/logs', { params: { limit } })
}

// ==========================================
// 设置相关API
// ==========================================

/** 获取设置 */
export function getSettings() {
  return request.get('/settings')
}

/** 保存设置 */
export function saveSettings(data: Record<string, any>) {
  return request.post('/settings', data)
}

/** 清理缓存 */
export function clearCache() {
  return request.post('/settings/clear-cache')
}

/** 导出配置 */
export function exportConfig() {
  return request.get('/settings/export')
}

export default request
