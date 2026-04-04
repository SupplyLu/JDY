# JDY 前端系统设计文档

> **版本**: v0.1.0 | **日期**: 2026-04-05 | **状态**: 已确认

## 1. 概述

本项目前端层旨在为“基于多源影响因数的充电站推荐系统”提供直观的可视化交互界面，支持地图展示、方案推荐、算法对比及实验分析。

## 2. 技术栈

| 类别 | 选型 | 理由 |
|------|------|------|
| 框架 | Vue 3 (Composition API) | 轻量、响应式、适合组件化 |
| 构建工具 | Vite | 极速启动与热更新 |
| UI 库 | Element Plus | 成熟的组件库，适合工具类系统 |
| 地图 | Leaflet | 开源、轻量、无需 API Key |
| 状态管理 | Pinia | Vue 3 官方推荐，类型友好 |
| 路由 | Vue Router 4 | 单页应用必备 |
| 通讯 | Axios | 灵活的 HTTP 客户端 |
| 图表 | Chart.js / ECharts | 强大的可视化能力 |

## 3. 目录结构规范

```text
frontend/
├── src/
│   ├── api/              # API 封装 (http.js, recommendation.js, stations.js, experiments.js)
│   ├── assets/           # 静态资源 (图片、全局样式)
│   ├── components/       # 公共业务组件 (MapView, StationCard, MetricsChart 等)
│   ├── composables/      # 组合式函数 (useMap, useRecommendation 等)
│   ├── router/           # 路由配置
│   ├── stores/           # Pinia 状态管理 (recommendation.js, experiments.js)
│   ├── views/            # 页面组件 (Home, Recommendation, Comparison, Experiments)
│   ├── App.vue           # 根组件
│   └── main.js           # 入口文件
├── public/               # 公共静态文件
├── index.html            # HTML 模板
├── vite.config.js        # Vite 配置
└── package.json          # 依赖管理
```

## 4. 数据传递规范

### 4.1 统一 API 响应包装 (Backend to Frontend)

前端 `api/http.js` 负责拦截处理后端原始响应：

```javascript
// 后端原始响应格式
{
  "user_id": "user_temp",
  "algorithm": "nsga3",
  "recommendations": [...]
}
```

### 4.2 核心数据模型 (Frontend Models)

#### StationItem
```typescript
interface StationItem {
  station_id: string;
  name: string;
  latitude: float;
  longitude: float;
  distance_km: float;
  system_cost: float;
  user_satisfaction: float;
  accessibility_rate: float;
  queue_count: int;
  available_piles: int;
  total_piles: int;
  score?: number; // 前端计算或展示评分
}
```

#### RecommendationPayload
```typescript
interface RecommendationPayload {
  origin_latitude: number;
  origin_longitude: number;
  destination_latitude?: number;
  destination_longitude?: number;
  battery_level: number;
  battery_capacity: number;
  expected_charge_ratio: number;
  time_preference: 'peak' | 'flat' | 'valley';
  price_sensitivity: number;
  algorithm: string;
}
```

## 5. 业务流规范

### 5.1 推荐主流程
1. **输入阶段**: 用户在 `Home.vue` 的 `QueryForm` 组件输入车辆状态。
2. **请求阶段**: 调用 `recommendationStore.fetchRecommendations(payload)`。
3. **展示阶段**:
   - `MapView.vue` 自动同步 `recommendationStore.recommendations` 为地图标记。
   - `RecommendationList.vue` 展示站点卡片。
4. **详情跳转**: 点击站点卡片跳转至 `/recommendation/:id`。

### 5.2 算法对比流程
1. **加载阶段**: `Comparison.vue` 调用 `experimentsStore.fetchComparison()`。
2. **可视化阶段**: `MetricsChart.vue` 接收多组算法指标数据，渲染 Pareto 前沿图和对比柱状图。

## 6. 组件契约 (Interface Contract)

### MapView.vue
- **Props**:
  - `center`: [number, number]
  - `markers`: Array<{lat, lng, title, type}>
- **Emits**:
  - `marker-click(id)`: 点击站点标记

### MetricsChart.vue
- **Props**:
  - `title`: string
  - `type`: 'bar' | 'scatter' | 'line'
  - `data`: ChartDataObject
  - `options`: ChartOptions

## 7. 错误处理规范
- 接口 4xx/5xx 统一由 `http.js` 拦截并使用 `ElMessage` 报错。
- 空状态处理：推荐列表为空时显示 `el-empty`。

---
**设计确认**: JDY | 2026-04-05
