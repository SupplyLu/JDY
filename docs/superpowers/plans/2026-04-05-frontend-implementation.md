# 前端全量页面与规范实现计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 基于 Vue 3 + Element Plus 实现充电站推荐系统前端全量页面，确立数据传递规范与业务流。

**Architecture:** 前端采用 Vue 3 + Pinia + Leaflet + Element Plus，后端接口契约驱动。

**Tech Stack:** Vue 3, Vite, Pinia, Axios, Leaflet, Element Plus, Chart.js.

---

### Chunk 1: 项目初始化与基础架子

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.js`
- Create: `frontend/src/main.js`
- Create: `frontend/src/App.vue`
- Create: `frontend/src/router/index.js`

- [ ] **Step 1: 创建 package.json 并安装依赖**

```json
{
  "name": "jdy-frontend",
  "version": "0.1.0",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "vue": "^3.3.4",
    "vue-router": "^4.2.4",
    "pinia": "^2.1.6",
    "axios": "^1.4.0",
    "element-plus": "^2.3.9",
    "@element-plus/icons-vue": "^2.1.0",
    "leaflet": "^1.9.4",
    "chart.js": "^4.3.3"
  },
  "devDependencies": {
    "@vitejs/plugin-vue": "^4.2.3",
    "vite": "^4.4.5"
  }
}
```

- [ ] **Step 2: 创建 vite.config.js**

```javascript
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true
      }
    }
  }
})
```

- [ ] **Step 3: 实现基础路由 `frontend/src/router/index.js`**

```javascript
import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'

const routes = [
  { path: '/', component: Home },
  { path: '/recommendation/:id', component: () => import('../views/Recommendation.vue') },
  { path: '/comparison', component: () => import('../views/Comparison.vue') },
  { path: '/experiments', component: () => import('../views/Experiments.vue') }
]

export const router = createRouter({
  history: createWebHistory(),
  routes
})
```

---

### Chunk 2: API 封装与状态管理 (数据传递规范)

**Files:**
- Create: `frontend/src/api/http.js`
- Create: `frontend/src/api/recommendation.js`
- Create: `frontend/src/stores/recommendation.js`

- [ ] **Step 1: 封装 Axios `frontend/src/api/http.js`**

```javascript
import axios from 'axios'
import { ElMessage } from 'element-plus'

const http = axios.create({
  baseURL: '/api/v1',
  timeout: 10000
})

http.interceptors.response.use(
  res => res.data,
  err => {
    ElMessage.error(err.response?.data?.detail || '网络错误')
    return Promise.reject(err)
  }
)

export default http
```

- [ ] **Step 2: 实现推荐接口封装 `frontend/src/api/recommendation.js`**

```javascript
import http from './http'

export const getRecommendations = (data, algorithm = 'nsga3') =>
  http.post(`/recommend?algorithm=${algorithm}`, data)

export const getStations = () => http.get('/stations')
```

- [ ] **Step 3: 实现推荐 Store `frontend/src/stores/recommendation.js`**

```javascript
import { defineStore } from 'pinia'
import { getRecommendations } from '../api/recommendation'

export const useRecommendationStore = defineStore('recommendation', {
  state: () => ({
    recommendations: [],
    currentQuery: null,
    loading: false
  }),
  actions: {
    async fetchRecommendations(payload) {
      this.loading = true
      try {
        const res = await getRecommendations(payload, payload.algorithm)
        this.recommendations = res.recommendations
        this.currentQuery = payload
      } finally {
        this.loading = false
      }
    }
  }
})
```

---

### Chunk 3: 核心页面与组件开发 (业务流落地)

**Files:**
- Create: `frontend/src/components/MapView.vue`
- Create: `frontend/src/views/Home.vue`

- [ ] **Step 1: 实现地图组件 `frontend/src/components/MapView.vue`**

使用 Leaflet 初始化地图，支持标记同步。

- [ ] **Step 2: 实现首页 `frontend/src/views/Home.vue`**

包含 Element Plus 表单和地图，展示推荐列表。

---

### Chunk 4: 实验对比与详情页

**Files:**
- Create: `frontend/src/views/Comparison.vue`
- Create: `frontend/src/views/Recommendation.vue`
- Create: `frontend/src/components/MetricsChart.vue`

- [ ] **Step 1: 实现指标图表组件 `frontend/src/components/MetricsChart.vue`**
- [ ] **Step 2: 实现算法对比页 `frontend/src/views/Comparison.vue`**
- [ ] **Step 3: 实现推荐详情页 `frontend/src/views/Recommendation.vue` (含反馈表单)**

---

### Chunk 5: 全量联调与验证

- [ ] **Step 1: 验证首页查询流程**
- [ ] **Step 2: 验证算法对比展示**
- [ ] **Step 3: 验证反馈提交流程**

---
**Plan Status:** Ready for execution | 2026-04-05
