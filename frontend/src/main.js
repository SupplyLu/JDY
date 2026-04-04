import { createApp } from 'vue'
import { createPinia } from 'pinia'
import { createRouter, createWebHistory } from 'vue-router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'

import App from './App.vue'

// 配置 routes
const routes = [
  {
    path: '/',
    component: () => import('./views/Home.vue'),
    name: 'Home'
  },
  {
    path: '/recommendation/:id',
    component: () => import('./views/Recommendation.vue'),
    name: 'Recommendation'
  },
  {
    path: '/comparison',
    component: () => import('./views/Comparison.vue'),
    name: 'Comparison'
  },
  {
    path: '/experiments',
    component: () => import('./views/Experiments.vue'),
    name: 'Experiments'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

const app = createApp(App)

// 注册所有 Element Plus 图标
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(createPinia())
app.use(router)
app.use(ElementPlus)

app.mount('#app')

// 调试: 挂载 Leaflet 到全局
window.L = L
console.log('[main.js] App mounted, Leaflet version:', L.version)