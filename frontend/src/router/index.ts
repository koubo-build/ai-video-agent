import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Workspace',
    component: () => import('../views/Workspace.vue'),
    meta: { title: '工作台' },
  },
  {
    path: '/script',
    name: 'Script',
    component: () => import('../views/ScriptPage.vue'),
    meta: { title: '文案创作' },
  },
  {
    path: '/voice',
    name: 'Voice',
    component: () => import('../views/VoicePage.vue'),
    meta: { title: '声音工坊' },
  },
  {
    path: '/digital-human',
    name: 'DigitalHuman',
    component: () => import('../views/DigitalHuman.vue'),
    meta: { title: '数字人' },
  },
  {
    path: '/video-edit',
    name: 'VideoEdit',
    component: () => import('../views/VideoEdit.vue'),
    meta: { title: '视频混剪' },
  },
  {
    path: '/publish',
    name: 'Publish',
    component: () => import('../views/PublishPage.vue'),
    meta: { title: '一键发布' },
  },
  {
    path: '/monitor',
    name: 'Monitor',
    component: () => import('../views/MonitorPage.vue'),
    meta: { title: '监控台' },
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('../views/SettingsPage.vue'),
    meta: { title: '设置' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
