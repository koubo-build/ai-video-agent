<template>
  <header class="app-header">
    <div class="header-left">
      <!-- Logo和应用名 -->
      <div class="logo-area" @click="router.push('/')">
        <el-icon :size="28" color="#1a73e8"><VideoCameraFilled /></el-icon>
        <span class="app-title">短视频AI智能体</span>
      </div>
      <!-- 导航菜单 -->
      <nav class="nav-menu">
        <router-link
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          :class="{ active: route.path === item.path }"
        >
          <el-icon><component :is="item.icon" /></el-icon>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>
    </div>
    <div class="header-right">
      <!-- 模式切换 -->
      <div class="mode-switch">
        <span class="mode-label" :class="{ active: appStore.mode === 'cloud' }">☁️ 云端</span>
        <el-switch
          v-model="isLocalMode"
          active-text=""
          inactive-text=""
          @change="onModeChange"
          style="--el-switch-on-color: #1a73e8"
        />
        <span class="mode-label" :class="{ active: appStore.mode === 'local' }">🖥️ 本地</span>
      </div>
      <!-- 设置按钮 -->
      <el-button
        text
        circle
        @click="router.push('/settings')"
        class="setting-btn"
      >
        <el-icon :size="20"><Setting /></el-icon>
      </el-button>
    </div>
  </header>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAppStore } from '../stores/app'
import {
  VideoCameraFilled,
  Setting,
  Document,
  Headset,
  UserFilled,
  Film,
  Promotion,
  Monitor,
} from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const appStore = useAppStore()

// 本地模式开关绑定
const isLocalMode = computed({
  get: () => appStore.mode === 'local',
  set: (val: boolean) => appStore.setMode(val ? 'local' : 'cloud'),
})

function onModeChange(val: boolean | string | number) {
  appStore.setMode(val ? 'local' : 'cloud')
}

// 导航项
const navItems = [
  { path: '/script', label: '文案', icon: 'Document' },
  { path: '/voice', label: '声音', icon: 'Headset' },
  { path: '/digital-human', label: '数字人', icon: 'UserFilled' },
  { path: '/video-edit', label: '混剪', icon: 'Film' },
  { path: '/publish', label: '发布', icon: 'Promotion' },
  { path: '/monitor', label: '监控', icon: 'Monitor' },
]
</script>

<style scoped>
.app-header {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  background-color: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.3);
  z-index: 100;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 32px;
}

.logo-area {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  user-select: none;
}

.app-title {
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, #1a73e8, #4a9eff);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.nav-menu {
  display: flex;
  align-items: center;
  gap: 4px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 14px;
  border-radius: 8px;
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 14px;
  transition: all 0.2s ease;
}

.nav-item:hover {
  color: var(--accent-light);
  background-color: var(--bg-hover);
}

.nav-item.active {
  color: var(--accent-light);
  background-color: rgba(26, 115, 232, 0.15);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.mode-switch {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mode-label {
  font-size: 13px;
  color: var(--text-muted);
  transition: color 0.2s;
}

.mode-label.active {
  color: var(--accent-light);
  font-weight: 600;
}

.setting-btn {
  color: var(--text-secondary) !important;
}

.setting-btn:hover {
  color: var(--accent-light) !important;
}

/* 响应式 */
@media (max-width: 900px) {
  .nav-item span {
    display: none;
  }
  .nav-menu {
    gap: 2px;
  }
  .nav-item {
    padding: 8px 10px;
  }
}
</style>
