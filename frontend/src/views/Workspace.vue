<template>
  <div class="page-container workspace-page">
    <!-- 欢迎区 -->
    <div class="welcome-section">
      <h1 class="welcome-title">👋 欢迎回到工作台</h1>
      <p class="welcome-desc">选择一个模块开始你的短视频创作之旅</p>
    </div>

    <!-- 5大模块入口卡片 -->
    <div class="module-grid">
      <div
        v-for="mod in modules"
        :key="mod.path"
        class="module-card glow-card"
        @click="router.push(mod.path)"
      >
        <div class="card-icon" :style="{ background: mod.gradient }">
          <el-icon :size="32"><component :is="mod.icon" /></el-icon>
        </div>
        <div class="card-info">
          <h3 class="card-title">{{ mod.name }}</h3>
          <p class="card-desc">{{ mod.desc }}</p>
        </div>
        <el-icon class="card-arrow"><ArrowRight /></el-icon>
      </div>
    </div>

    <!-- 最近创作记录 -->
    <div class="recent-section">
      <h2 class="section-title">最近创作</h2>
      <el-table
        :data="appStore.recentItems"
        stripe
        style="width: 100%"
        :header-cell-style="{ background: 'var(--bg-card)', color: 'var(--text-secondary)' }"
      >
        <el-table-column prop="title" label="标题" />
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag size="small" :type="tagType(row.type)">{{ row.type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="time" label="时间" width="120" />
        <el-table-column label="操作" width="80">
          <template #default>
            <el-button text type="primary" size="small">查看</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useAppStore } from '../stores/app'
import {
  Document,
  Headset,
  UserFilled,
  Film,
  Promotion,
  ArrowRight,
} from '@element-plus/icons-vue'

const router = useRouter()
const appStore = useAppStore()

// 5大模块定义
const modules = [
  {
    name: '文案创作',
    desc: '提取爆款文案，AI智能改写，一键生成标题',
    path: '/script',
    icon: 'Document',
    gradient: 'linear-gradient(135deg, #667eea, #764ba2)',
  },
  {
    name: '声音工坊',
    desc: '声音克隆、语音合成、多引擎支持',
    path: '/voice',
    icon: 'Headset',
    gradient: 'linear-gradient(135deg, #f093fb, #f5576c)',
  },
  {
    name: '数字人',
    desc: '上传人脸照片，生成口播数字人视频',
    path: '/digital-human',
    icon: 'UserFilled',
    gradient: 'linear-gradient(135deg, #4facfe, #00f2fe)',
  },
  {
    name: '视频混剪',
    desc: '智能配背景、加字幕、配音乐，一键出片',
    path: '/video-edit',
    icon: 'Film',
    gradient: 'linear-gradient(135deg, #43e97b, #38f9d7)',
  },
  {
    name: '一键发布',
    desc: '多平台同步发布，封面自动生成',
    path: '/publish',
    icon: 'Promotion',
    gradient: 'linear-gradient(135deg, #fa709a, #fee140)',
  },
]

// 标签颜色映射
function tagType(type: string): '' | 'success' | 'warning' | 'danger' | 'info' {
  const map: Record<string, '' | 'success' | 'warning' | 'danger' | 'info'> = {
    文案: '',
    语音: 'success',
    数字人: 'info',
    视频: 'warning',
  }
  return map[type] || 'info'
}
</script>

<style scoped>
.workspace-page {
  max-width: 1200px;
  margin: 0 auto;
}

.welcome-section {
  margin-bottom: 32px;
}

.welcome-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.welcome-desc {
  font-size: 16px;
  color: var(--text-secondary);
}

.module-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.module-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  background-color: var(--bg-secondary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  transition: all 0.3s ease;
  cursor: pointer;
}

.module-card:hover {
  border-color: var(--accent);
  box-shadow: 0 0 20px var(--accent-glow);
  transform: translateY(-2px);
}

.card-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.card-info {
  flex: 1;
  min-width: 0;
}

.card-title {
  font-size: 17px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.card-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.card-arrow {
  color: var(--text-muted);
  flex-shrink: 0;
}

.recent-section {
  margin-top: 16px;
}
</style>
