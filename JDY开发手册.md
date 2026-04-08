# JDY开发手册

> 基于多源影响因数的充电站推荐系统研究与实现
> 作者: JDY | 最后更新: 2026-04-08

---

## 目录

1. [依赖库清单](#1-依赖库清单)
2. [开发日志](#2-开发日志)
   - [当前业务状态快照](#当前业务状态快照)
3. [目录索引](#3-目录索引)
   - [关键组件位置](#关键组件位置)
   - [布局文件](#布局文件)
4. [改动纪律](#4-改动纪律)
5. [UI布局说明](#5-ui布局说明)
6. [业务逻辑关联图](#6-业务逻辑关联图)
   - [数据流](#数据流)
   - [关键依赖](#关键依赖)
7. [工程文件清单](#7-工程文件清单)
   - [快速启动](#快速启动从零运行完整系统)
8. [手册维护规则](#8-手册维护规则)

---

## 1. 依赖库清单

### 后端依赖

| 库名 | 版本 | 官方URL | 接口类型 | 使用部分 | 移除可能 | 推荐保留 | 环境要求 | 工程作用 | 示例代码 |
|------|------|---------|---------|---------|---------|---------|---------|---------|---------|
| fastapi | ^0.100.0 | https://fastapi.tiangolo.com | Python库 | 路由/依赖注入/自动文档 | 不可移除 | - | Python 3.8+ | API服务框架 | `from fastapi import FastAPI; app = FastAPI()` |
| uvicorn | ^0.23.0 | https://www.uvicorn.org | Python库 | ASGI服务器 | 不可移除 | - | Python 3.8+ | 运行FastAPI | `uvicorn app.main:app --reload` |
| pymoo | ^0.6.0 | https://pymoo.org | Python库 | NSGA-III/NSGA-II优化器 | 不可移除 | - | Python 3.8+ | 多目标优化核心 | `from pymoo.algorithms.moo.nsga3 import NSGA3` |
| pydantic | ^2.0.0 | https://pydantic-docs.helpmanual.io | Python库 | 数据验证/序列化 | 不可移除 | - | Python 3.8+ | API模型定义 | `from pydantic import BaseModel` |
| numpy | ^1.24.0 | https://numpy.org | Python库 | 数值计算/数组操作 | 不可移除 | - | Python 3.8+ | 算法数据处理 | `import numpy as np` |
| pandas | ^2.0.0 | https://pandas.pydata.org | Python库 | 数据表格处理 | 不可移除 | - | Python 3.8+ | 实验结果分析 | `import pandas as pd` |
| sqlite3 | 内置 | https://sqlite.org | Python标准库 | 数据库操作 | 不可移除 | - | Python 3.8+ | 轻量数据存储 | `import sqlite3` |

### 前端依赖

| 库名 | 版本 | 官方URL | 接口类型 | 使用部分 | 移除可能 | 推荐保留 | 环境要求 | 工程作用 | 示例代码 |
|------|------|---------|---------|---------|---------|---------|---------|---------|---------|
| vue | ^3.3.4 | https://vuejs.org | npm包 | 组件/响应式/组合式 API | 不可移除 | - | Node 16+ | 前端框架 | `import { ref } from 'vue'` |
| vue-router | ^4.2.4 | https://router.vuejs.org | npm包 | 页面路由 | 不可移除 | - | Node 16+ | 单页应用路由 | `import { createRouter } from 'vue-router'` |
| pinia | ^2.1.6 | https://pinia.vuejs.org | npm包 | 状态管理 store | 不可移除 | - | Node 16+ | 推荐/实验状态管理 | `defineStore('recommendation', ...)` |
| element-plus | ^2.3.9 | https://element-plus.org | npm包 | 表单/表格/布局/消息提示 | 不可移除 | - | Node 16+ | 前端 UI 组件库 | `<el-form><el-button /></el-form>` |
| @element-plus/icons-vue | ^2.1.0 | https://element-plus.org | npm包 | 页面图标组件 | 可移除(若不用图标) | 保留 | Node 16+ | UI 图标支持 | `import { Location } from '@element-plus/icons-vue'` |
| leaflet | ^1.9.4 | https://leafletjs.com | npm包 | 地图渲染/交互 | 不可移除 | - | Node 16+ | 地图可视化 | `import L from 'leaflet'` |
| axios | ^1.4.0 | https://axios-http.com | npm包 | HTTP请求 | 不可移除 | - | Node 16+ | API调用 | `import axios from 'axios'` |
| chart.js | ^4.3.3 | https://www.chartjs.org | npm包 | 图表绘制 | 不可移除 | - | Node 16+ | 算法对比图表 | `import { Chart } from 'chart.js'` |
| vite | ^4.4.5 | https://vite.dev | npm包 | 前端开发服务器/构建 | 不可移除 | - | Node 16+ | 前端构建工具 | `vite build` |
| @vitejs/plugin-vue | ^4.2.3 | https://vite.dev/plugins/ | npm包 | Vue SFC 构建支持 | 不可移除 | - | Node 16+ | Vue 文件编译 | `plugins: [vue()]` |
| vitest | ^0.34.6 | https://vitest.dev | npm包 | 前端测试运行器 | 可移除(若不测试) | 保留 | Node 16+ | 前端契约测试 | `npx vitest run src/tests/contracts.test.js` |

### 算法/数据依赖

| 库名 | 版本 | 官方URL | 接口类型 | 使用部分 | 移除可能 | 推荐保留 | 环境要求 | 工程作用 | 示例代码 |
|------|------|---------|---------|---------|---------|---------|---------|---------|---------|
| matplotlib | ^3.7.0 | https://matplotlib.org | Python库 | 绘图/可视化 | 不可移除 | - | Python 3.8+ | Pareto前沿可视化 | `import matplotlib.pyplot as plt` |
| scipy | ^1.10.0 | https://scipy.org | Python库 | 统计计算 | 可移除(未用) | 保留(扩展用) | Python 3.8+ | 高级数学运算 | `from scipy import stats` |

---

## 2. 开发日志

### [v0.3.4] - 2026-04-08

#### 已完成
- [x] 排查并修复“JDY 项目后端无法运行”问题，确认根因不是源码损坏，而是项目根目录 `.venv` 虚拟环境存在但依赖未安装完成，导致 `fastapi`、`uvicorn` 等模块缺失。
- [x] 在现有 `.venv` 中重新执行 `python -m pip install -r requirements.txt`，补齐后端依赖。
- [x] 完成运行验证：启动 `backend.app.main:app` 成功，访问 `http://127.0.0.1:8000/health` 返回 `{"status":"ok"}`，访问根路由返回欢迎信息。
- [x] 明确部署结论：Git 仓库仅保存源码与依赖清单，不保存已安装的虚拟环境内容；本次故障的直接原因是当前项目目录绑定的 `.venv` 为空环境/未完成安装，而非上传仓库导致源码不可运行。

#### 当前业务状态快照 (2026-04-08 后端运行环境修复完成)
- **后端运行状态**: 当前目录 `.venv` 已补齐 `requirements.txt` 依赖，FastAPI 后端可正常启动并响应健康检查。
- **问题定性**: 故障属于“本地虚拟环境未完成安装”而非“仓库代码损坏”或“上传 Git 后失效”。
- **验证结果**: `GET /health` 返回 `{"status":"ok"}`；`GET /` 返回欢迎消息，说明最小服务链路恢复正常。

### [v0.3.3] - 2026-04-08

#### 已完成
- [x] 新增 `install.py` 一键安装脚本：自动创建 `.venv`、安装 Python 依赖、检查 Node.js、安装前端依赖并生成启动脚本。
- [x] 新增 `scripts/paths.py` 统一动态路径入口，消除项目对固定物理目录和当前工作目录的隐式依赖。
- [x] 修改 `simulation/*.py`、`backend/app/main.py` 与 `tests/algorithm/*`，统一改为基于项目根目录的动态路径解析。
- [x] 新增跨平台启动脚本：`run_backend.*`、`run_frontend.*`、`run_all.*`，支持 Windows 与 Linux/macOS 一键启动。
- [x] 新增 `upload_to_github.py`，用于后续快速上传仓库到 GitHub。
- [x] 完成源码交付：生成离线压缩包 `JDY_Deploy.zip`，并推送远程仓库 `https://github.com/SupplyLu/JDY`。
- [x] 新增答辩材料 `JDY项目答辩全过程说明.txt`，按项目开发手册口径整理项目构建过程、难点问题、解决思路与答辩表达稿。

#### 当前业务状态快照 (2026-04-08 迁移部署整理完成)
- **部署状态**: 项目已具备“源码仓库 + 一键安装 + 跨平台启动 + 离线压缩包”四位一体交付能力。
- **路径状态**: 数据生成器、测试与后端静态目录均已改为动态路径解析，项目可迁移到任意磁盘目录。
- **交付状态**: 当前可通过 GitHub 仓库和 ZIP 压缩包两种方式交付，适合答辩展示与后续继续开发。
- **答辩状态**: 已补充专用答辩全过程说明 TXT，可直接用于答辩讲稿和项目复盘说明。

### [v0.3.2] - 2026-04-08

#### 已完成
- [x] 修复 `frontend/src/views/Home.vue` 移动端城市切换入口：保留桌面端 header 城市选择器，同时新增 `.mobile-city-switch`，确保 `<768px` 时仍可切换城市。
- [x] 修复 `backend/app/services/data_fusion.py` 多城市数据加载容错：按城市文件独立兜底，单个城市文件损坏不再导致所有站点数据清空。
- [x] 修复 `backend/app/routers/recommendation.py` 推荐城市归属：根据请求起终点坐标推断最匹配城市，优先只在该城市站点集合内推荐。
- [x] 新增回归测试：`frontend/src/tests/home-layout.test.js`、`tests/backend/test_data_fusion.py`、`tests/backend/test_recommendation.py::test_post_recommend_uses_city_matched_stations_for_shanghai_request`。
- [x] 回归验证通过：后端 `21/21` 通过；前端 `9/9` 通过；前端构建通过。

#### 当前业务状态快照 (2026-04-08 复核修复完成)
- **移动端链路**: 首页在手机端保留独立城市切换条，不再因 `.header-actions` 隐藏导致无法切换城市。
- **后端容错链路**: `DataFusionService` 对每个城市文件单独加载和降级，损坏文件只影响该城市，不影响其他城市数据可用性。
- **推荐归属链路**: `/api/v1/recommend` 会根据请求坐标优先推断城市并限制候选站点范围，避免上海请求回退到北京站点。
- **测试结果**: `pytest tests/backend -q` → `21 passed`；`cd frontend && npm test -- --run` → `9 passed`；`cd frontend && npm run build` 通过。

### [v0.3.0] - 2026-04-08

#### 已完成
- [x] **多城市站点数据支持**（task-03-multi-city-data 分支）：扩展 `station_generator.py` 支持 `CITY_CONFIGS` 字典与 `--city` CLI 参数，可生成北京/上海/广州/深圳四城市站点数据，每条数据含 `city`、`city_name` 字段。
- [x] 生成并提交 4 城市站点数据文件：`data/raw/stations_beijing.json`（240站）、`stations_shanghai.json`（200站）、`stations_guangzhou.json`（200站）、`stations_shenzhen.json`（200站）。
- [x] 修改 `backend/app/services/data_fusion.py` 加载所有城市文件，新增 `get_stations_by_city(city)`、`get_all_cities()` 方法。
- [x] 修改 `backend/app/routers/stations.py`：`GET /api/v1/stations` 支持 `city` 查询参数；新增 `GET /api/v1/cities`。
- [x] 修改 `frontend/src/utils/contracts.js` 新增静态 `CITY_OPTIONS`（4城市配置）；`DEFAULT_QUERY` 起终点坐标改为从北京配置动态导出。
- [x] 修改 `frontend/src/stores/recommendation.js` 新增 `selectedCity` 状态、`changeCity(cityValue)` action（重置坐标、清空结果、加载该城市站点）和 `currentCityConfig`、`mapCenter` getter。
- [x] 修改 `frontend/src/api/recommendation.js`：`getStations()` 支持 `city` 参数。
- [x] 修改 `frontend/src/views/Home.vue`：在 header 增加城市选择器（el-select），绑定 `store.selectedCity`，切换时调用 `store.changeCity()`。
- [x] 修改 `frontend/src/components/MapView.vue`：新增 `center` prop，`watch` 监听变化后调用 `setView` 动态切换地图中心。
- [x] 修改 `frontend/src/components/QueryForm.vue`：`watch` 监听 `initialValues` 变化自动同步表单坐标（城市切换时生效）。
- [x] 更新前端契约测试 `frontend/src/tests/contracts.test.js`：新增 CITY_OPTIONS 与城市切换行为测试。
- [x] 更新后端测试 `tests/backend/test_stations.py`：新增 `/stations?city=shanghai` 与 `/cities` 测试用例。
- [x] 更新数据层测试 `tests/simulation/test_station_generator.py`：新增多城市字段与 `--city` CLI 参数测试。

#### 当前业务状态快照 (2026-04-08 多城市支持完成)
- **当前阶段**: 多城市站点数据导入与地图动态切换功能已完成，覆盖北京/上海/广州/深圳四城。
- **当前可运行链路**:
  1. 用户在首页 header 选择城市
  2. `store.changeCity()` 重置查询坐标、清空旧结果、加载该城市站点数据
  3. 地图中心动态切换到对应城市
  4. `QueryForm.vue` 表单坐标自动同步
  5. 用户点击"获取推荐"发起请求，后端根据坐标返回该城市推荐结果
- **当前已落地能力**:
  - 4 城市站点数据生成器（`--city --count --output`）
  - 后端 `/api/v1/cities` 与 `/api/v1/stations?city=...`
  - 前端城市切换器 + 动态地图中心 + 表单坐标同步 + 结果清空
- **当前未完成**:
  - 根据用户输入坐标自动识别最近城市（可选增强）
  - 城市切换后自动刷新推荐（可选）
  - 地图 `fitBounds` 到城市边界框（可选）
- **验收标准对照**（必须完成项全部通过）:
  - [x] station_generator.py 支持 --city 参数，可生成上海/广州/深圳数据
  - [x] data/raw/ 下新增 3 个城市的站点数据文件
  - [x] 后端 DataFusionService 加载所有城市数据
  - [x] GET /api/v1/cities 返回城市列表
  - [x] GET /api/v1/stations?city=shanghai 可按城市筛选站点
  - [x] 前端首页有城市选择器
  - [x] 切换城市后，地图中心切换到对应城市
  - [x] 切换城市后，推荐结果不再固定是北京站点
  - [x] DEFAULT_QUERY 不再硬编码北京，而是随所选城市变化
- **测试结果**: 后端 6/6，通过；仿真 2/2，通过；前端 8/8，通过；前端构建通过。
- **下一步重点**:
  1. 合并到 main 或 master 前完成复核
  2. 继续后续任务开发

### [v0.2.3] - 2026-04-08

#### 已完成
- [x] 新增算法迭代历史捕获模块 `algorithm/core/iteration_history.py`，支持 NSGA-III/NSGA-II 每代 Pareto 前沿与 Hypervolume 记录
- [x] 优化器 `nsga3_optimizer.py` / `nsga2_optimizer.py` 集成迭代历史回调，暴露 `history` 属性
- [x] 实验运行器 `experiment_runner.py` 返回 `iteration_history` 字段
- [x] 后端实验接口 `/api/v1/experiments` 新增 `generations` 查询参数（范围 1-100）
- [x] 前端契约适配器 `contracts.js` 新增 `iterationHistory` 字段映射
- [x] 新增收敛曲线组件 `ConvergenceChart.vue` 与前沿演化动画组件 `PopulationAnimation.vue`
- [x] 算法对比页 `Comparison.vue` 集成收敛曲线与动画组件
- [x] 全量测试回归通过

#### 进行中
- [ ] 后端持久化代码的实际编码落地（反馈落库、实验历史化）
- [ ] 仓库标准化初始化（`.worktrees/`、分支/worktree 策略、并行开发基线）

#### 待办
- [ ] 答辩PPT材料准备

#### 备注
- 迭代历史数据结构：`{ generation: number, hypervolume: number, paretoFront: Point[] }`
- 动画组件播放间隔 600ms，支持到达末代自动停止
- 收敛曲线使用 Chart.js line 类型，X 轴为迭代代数，Y 轴为 Hypervolume
- 实验实时机制为单进程设计，适用于开发演示；生产环境需接入 Redis 或数据库做任务状态共享
- 进度百分比仅反映 NSGA-III 和 NSGA-II 的遗传算法迭代，基线算法（nearest/cheapest/weighted）不参与进度计算

---

### [v0.2.0] - 2026-04-05

#### 已完成
- [x] 初始化 `frontend/` Vite + Vue 3 工程入口（`package.json`, `vite.config.js`, `index.html`, `src/main.js`, `src/App.vue`）
- [x] 建立前端 API/状态/契约层（`frontend/src/api/*`, `frontend/src/stores/*`, `frontend/src/utils/contracts.js`）
- [x] 实现首页推荐链路（`Home.vue`, `QueryForm.vue`, `MapView.vue`, `RecommendationList.vue`）
- [x] 实现推荐详情链路（`Recommendation.vue`, `StationDetail.vue`, `FeedbackForm.vue`）
- [x] 实现算法对比与实验页面（`Comparison.vue`, `Experiments.vue`, `MetricsChart.vue`）
- [x] 新增前端契约测试 `frontend/src/tests/contracts.test.js`
- [x] 补充前端构建入口 `frontend/index.html`，`npm run build` 通过
- [x] 新增后端导入回归测试 `tests/backend/test_imports.py`
- [x] 修复 `backend/app/*` 包导入路径，支持从项目根目录启动 FastAPI
- [x] 验证后端 `/health` 与 `/api/v1/recommend` 接口可用
- [x] 统一 experiments 数据契约：`metrics.hv` 重命名为 `metrics.hv_mean`，`pareto_front` 改为对象数组（含 `system_cost`, `user_satisfaction`, `accessibility_rate`），空响应补全 `nsga2`
- [x] 修复反馈接口兼容性：`FeedbackRequest.user_id` 默认值为 `user_temp`，适配前端无 `user_id` 场景
- [x] 前端契约适配器同步更新：`adaptExperimentResponse()` 使用 `ALGORITHM_OPTIONS` 映射标签，`Comparison.vue` 移除 Pareto 字段 fallback 逻辑
- [x] 全量测试回归通过：后端 35/35 通过，前端构建通过
- [x] **高德地图接入**（2026-04-06）：新增 `frontend/src/api/amap.js` 封装地理编码，修改 `MapView.vue` 使用高德瓦片并降级到 OSM，修改 `QueryForm.vue` 增加地址搜索功能，新增 `frontend/.env` 配置高德 Key
- [x] 联调回归修复：`FeedbackForm.vue` 补齐 `user_id`，`QueryForm.vue` 时间段枚举对齐后端（peak/flat/valley），电量单位修正为百分比
- [x] **反馈持久化与实验记录历史化方案定稿**（2026-04-06）：已完成 SQLite 持久化与实验结果历史化的设计与实施拆解，明确按“SQLite 基础设施 → 反馈持久化 → 实验结果历史化与手动重算 → 前端实验页真实参数对接”的顺序推进。
- [x] **仓库基线同步与提交边界收敛**（2026-04-07）：补充 `.gitignore` 忽略规则，明确排除 `.claude/` worktree 痕迹、`高德API.txt` 敏感凭据与 `test_db.py` 临时脚本；保留 `tasks/` 任务拆分文档进入版本管理，作为并行 CLI 开发的任务入口。
- [x] **项目级 `.worktrees/` 并行开发框架初始化**（2026-04-07）：新增项目本地 `.worktrees/` 规范并写入 `.gitignore`，创建 3 个标准 worktree：`task/algorithm-visualization`、`task/realtime-experiment`、`task/multi-city-data`；每个 worktree 均完成后端导入测试与前端契约测试基线验证。

#### 进行中
- [ ] 后端持久化代码的实际编码落地
- [ ] 前端页面联调后的交互细节打磨
- [ ] 对比实验可视化细节优化

#### 待办
- [ ] 答辩PPT材料准备

#### 备注
- 前端路由当前直接定义在 `frontend/src/main.js`
- 后端统一从项目根目录启动：`python -m uvicorn backend.app.main:app --reload`
- 当前已形成可演示闭环：首页查询 → 推荐结果 → 详情反馈 → 算法对比/实验页

#### 当前业务状态快照 (2026-04-06 闭环设计完成阶段)
- **当前阶段**: 高德地图接入已落地，且后端反馈落库与实验历史化设计的方案已定，正进入 SQLite 基础设施搭建与重算接口对接的实际编码阶段。
- **当前可运行链路**:
  1. `frontend/src/views/Home.vue` 提交查询参数（支持地址搜索自动转坐标）
  2. `frontend/src/api/recommendation.js` 调用 `/api/v1/recommend`
  3. `frontend/src/stores/recommendation.js` 经 `frontend/src/utils/contracts.js` 适配数据
  4. `MapView.vue` 使用高德瓦片（失败自动降级 OSM）与 `RecommendationList.vue` 同步展示推荐结果
  5. `Recommendation.vue` 展示站点详情并提交反馈（即将接入 SQLite 持久化）
  6. `Comparison.vue` / `Experiments.vue` 展示算法对比（即将接入历史记录查询与手动重算机制）
- **当前已落地能力**:
  - 前端 4 个页面与 6 个核心组件已落地
  - 高德地图瓦片接入与降级策略已生效
  - 地址搜索功能已集成（`QueryForm.vue` 地址输入框 + `amap.js` 地理编码）
  - 前端生产构建通过，后端主链路测试通过
- **当前主要风险/待评审项**:
  - 当前风险主要集中在 SQLite 初始建表、实验结果最新记录读取逻辑，以及前端从静态参数卡片迁移到真实元数据展示的契约兼容。
- **接手第一步**:
  1. 第一条命令先跑：`python -m pytest tests/backend/test_experiments.py -q`，确认当前 `/feedback` 与 `/experiments` 基线行为。
  2. 第一优先任务：实现 `backend/app/services/db.py`，统一数据库路径、连接和建表入口，并以 `tests/backend/test_experiments.py` 中新增的 SQLite 落库断言作为首个失败用例起点。
  3. 对应文件：`backend/app/services/`、`backend/app/routers/experiments.py`、`tests/backend/test_experiments.py`。
  4. 完成标准：`POST /api/v1/feedback` 可真实落库；`GET /api/v1/experiments` 在无历史时 bootstrap 一条记录，在有历史时返回最近一条；`POST /api/v1/experiments/run` 可新增一条记录。
- **下一步重点**:
  1. 按业务流顺序落地 4 个实施块：SQLite 基础设施 → 反馈持久化 → 实验结果历史化与手动重算 → 前端实验页真实参数对接。
  2. 可视化细节优化（对比页图表、实验页摘要）
  3. 输出答辩演示场景与展示素材

### [v0.1.0] - 2026-04-04

#### 已完成
- [x] 初始化Git仓库
- [x] 创建JDY开发手册.md (8大章节)
- [x] 创建README.md
- [x] 创建.gitignore
- [x] 建立docs/设计思路/目录框架 (6个设计文档)
- [x] 创建algorithm/, backend/, frontend/, data/, simulation/, tests/, scripts/目录骨架
- [x] 编写docs/architecture.md系统架构文档
- [x] 编写docs/design-notes.md设计决策记录
- [x] 实现数据层模拟器 (simulation/*.py)
- [x] 创建TDD测试框架 (tests/simulation/*.py)
- [x] 生成初始数据快照 (data/raw/*.json)
- [x] 实现核心评价函数 (algorithm/core/objectives.py)
- [x] 实现基线推荐算法 (nearest_first, cheapest_first, weighted_score)
- [x] 实现 NSGA-III 优化器 (algorithm/core/nsga3_optimizer.py)
- [x] 实现 NSGA-II 对比算法 (algorithm/core/nsga2_optimizer.py)
- [x] 实现评估指标 (HV/GD/IGD)
- [x] 实现实验运行器 (algorithm/experiments/experiment_runner.py)
- [x] 完成算法层测试 (tests/algorithm/* 全通过)
- [x] 实现 FastAPI 后端主入口与路由 (main, recommendation, stations, experiments)
- [x] 实现后端数据模型与数据融合服务
- [x] 实现推荐服务 (backend/app/services/recommender.py)
- [x] 完成后端接口测试 (tests/backend/* 全通过)
- [x] 创建 requirements.txt 依赖清单
- [x] L2 级别复核完成并修复关键缺口

#### 进行中
- [ ] 前端页面开发与联调

#### 待办
- [ ] Vue前端页面开发
- [ ] 前后端联调
- [ ] 对比实验可视化
- [ ] 答辩PPT材料准备

#### 备注
- 项目采用轻量级架构，聚焦算法验证与答辩演示
- 模拟数据为主，确保结果可复现
- 按"数据→算法→后端→前端→答辩"顺序推进

#### 当前业务状态快照 (2026-04-04 L2复核后)
- **当前阶段**: L2 级别复核完成，关键缺口已修复。系统已具备完整算法对比能力（NSGA-III/NSGA-II/基线），后端 API 稳定，正进入前端开发阶段。
- **当前可运行链路**:
  1. `simulation/*.py` 生成多源模拟数据
  2. `algorithm/*` 完成目标函数、NSGA-III、NSGA-II、基线算法、实验评估
  3. `backend/app/*` 提供推荐、站点、实验、反馈 API（含 NSGA-II 对比）
- **当前已落地能力**:
  - 全量测试通过：`tests/simulation` + `tests/algorithm` + `tests/backend`（共 42 项）
  - NSGA-III、NSGA-II 与三类基线算法可统一输出推荐结果
  - 实验运行器可输出 NSGA-III vs NSGA-II vs 基线算法的结构化对比
  - FastAPI 接口可直接供前端调用
  - 依赖清单 `requirements.txt` 已创建，便于环境复现
- **当前未完成核心能力**:
  - 前端页面实现与接口联调
  - 答辩可视化图表与演示流程打磨
- **下一步重点**:
  1. 实现 `frontend/src/views/*` 与 `frontend/src/components/*`
  2. 接入 `backend` API 并完成页面联调
  3. 生成答辩用对比图与实验结论页面
- **L2 复核修复项**:
  - ✅ 创建 `requirements.txt`
  - ✅ 实现 `algorithm/core/nsga2_optimizer.py` 及测试
  - ✅ 实现 `backend/app/services/recommender.py`
  - ✅ 重构 `backend/app/routers/recommendation.py` 使用 recommender 服务
  - ✅ 更新 `algorithm/experiments/experiment_runner.py` 支持 NSGA-II
  - ✅ 清理开发手册重复章节
  - ✅ 全量测试 42/42 通过

---

## 3. 目录索引

```
JDY/                                    # 项目根目录
├── JDY开发手册.md                      # 本手册
├── JDY项目答辩全过程说明.txt            # 答辩口述/复盘说明材料
├── README.md                           # 项目简介
├── .gitignore                          # Git忽略规则
├── install.py                          # 一键安装脚本
├── upload_to_github.py                 # GitHub上传辅助脚本
├── run_backend.bat / run_backend.sh    # 后端启动脚本
├── run_frontend.bat / run_frontend.sh  # 前端启动脚本
├── run_all.bat / run_all.sh            # 前后端一键启动脚本
├── docs/                               # 设计文档
│   ├── architecture.md                 # 系统架构
│   ├── design-notes.md                 # 设计决策
│   └── 设计思路/                        # 6个详细设计文档
│       ├── 01-整体架构设计.md
│       ├── 02-数据模型设计.md
│       ├── 03-算法目标函数设计.md
│       ├── 04-API接口设计.md
│       ├── 05-前端页面设计.md
│       └── 06-实验方案设计.md
├── data/                               # 数据集
│   ├── raw/                            # 原始数据
│   │   ├── stations_beijing.json
│   │   ├── vehicle_profiles.json
│   │   ├── traffic_patterns.json
│   │   └── grid_patterns.json
│   └── processed/                      # 处理后数据
│       ├── station_features.csv
│       └── user_scenarios.csv
├── algorithm/                          # 算法核心
│   ├── core/                           # NSGA-III实现
│   ├── comparison/                     # 对比算法
│   ├── evaluation/                     # 评估指标
│   └── experiments/                    # 实验运行器
├── backend/                            # 后端服务
│   └── app/
│       ├── main.py                     # FastAPI入口
│       ├── routers/                    # API路由
│       ├── services/                   # 业务逻辑
│       └── models/                     # 数据模型
├── frontend/                           # 前端展示
│   ├── public/                         # 静态资源
│   └── src/
│       ├── views/                      # 页面组件
│       ├── components/                 # 公共组件
│       └── api/                        # API调用
├── simulation/                         # 数据模拟器
├── tests/                              # 测试代码
├── scripts/                            # 工具脚本
│   └── paths.py                        # 项目级动态路径统一入口
├── tasks/                              # 并行任务拆分文档
│   ├── task-01-algorithm-visualization.txt
│   ├── task-02-realtime-experiment.txt
│   └── task-03-multi-city-data.txt
└── .worktrees/                         # Git worktree 并行开发（已 gitignore）
```

---

## 4. 改动纪律

**铁律：只改指定业务部分。无兼容/逻辑问题绝不变更其他业务。**

### 并行开发与 Git Worktree 规范

为支持多个 CLI Agent 或多任务并行推进，本项目采用项目级 Git Worktree 框架：

1. **唯一隔离目录**：所有并行开发必须通过 `git worktree add` 创建在项目根目录的 `.worktrees/` 下。
2. **禁止脏切分支**：永远不要在脏的 `master` 上做 `checkout`。新任务必须分配到独立的分支和独立的 worktree 中。
3. **工作区基线验证**：任何子 worktree 创建后，在开始编写业务代码前，必须执行[最小回归矩阵](#最小回归矩阵)（尤其是前后端框架导入与契约测试），确保基线健康。
4. **绝对物理隔离**：由于每个 worktree 都有独立的 `node_modules`，需在各自 worktree 的 `frontend/` 目录中独立执行 `npm install`。

### 规则

1. **严格修改指定区域**
   - 只修改分配的业务模块
   - 不随意重构未分配代码
   - 如需跨模块改动，必须提前说明原因

2. **变更记录**
   - 每次改动后在[开发日志](#2-开发日志)中记录
   - 记录改动原因、影响范围、测试验证

3. **接口稳定性**
   - API接口变更需同步更新docs/设计思路/04-API接口设计.md
   - 数据模型变更需同步更新docs/设计思路/02-数据模型设计.md

4. **文档同步**
   - 代码改动必须同步更新本手册
   - 算法参数调整需更新docs/设计思路/03-算法目标函数设计.md

5. **提交规范**
   ```
   feat: 新增功能
   fix: 修复bug
   docs: 文档更新
   refactor: 重构
   test: 测试相关
   chore: 构建/工具
   ```

---

## 5. UI布局说明

### 前端页面结构

| 页面 | 路径 | 功能说明 | 关键组件 |
|------|------|---------|---------|
| 首页/地图页 | `/` | 输入车辆状态，显示地图推荐、推荐列表与导航入口 | QueryForm.vue, MapView.vue, RecommendationList.vue |
| 推荐详情页 | `/recommendation/:id` | 显示站点详情并提交用户反馈 | StationDetail.vue, FeedbackForm.vue |
| 算法对比页 | `/comparison` | NSGA-III / NSGA-II / 基线算法图表对比、收敛曲线、前沿演化动画 | MetricsChart.vue, ConvergenceChart.vue, PopulationAnimation.vue |
| 实验记录页 | `/experiments` | 展示实验参数、结果排序与最佳算法摘要 | MetricsChart.vue, 表格组件 |

### 关键组件位置

- **地图容器**: `frontend/src/components/MapView.vue`
  - 使用 Leaflet 渲染
  - 默认加载高德在线瓦片，瓦片异常时自动降级到 OpenStreetMap
  - 显示推荐站点标记
  - 交互：点击 marker 跳转详情页

- **首页城市切换**: `frontend/src/views/Home.vue`
  - 桌面端城市选择器位于 header
  - 移动端使用 `.mobile-city-switch` 独立展示，避免被 `.header-actions` 响应式隐藏
  - 统一绑定 `store.selectedCity` 并调用 `store.changeCity()`

- **查询表单**: `frontend/src/components/QueryForm.vue`
  - 输入起点/终点地址或经纬度、电量、算法等参数
  - 通过 `frontend/src/api/amap.js` 调用高德地理编码接口，将地址自动转换为经纬度
  - 提交后触发推荐请求

- **地图服务**: `frontend/src/api/amap.js`
  - 封装高德地理编码 / 逆地理编码 REST API
  - 在 Key 缺失、接口失败、未命中地址时提供降级提示，不阻断主业务链路

- **推荐列表**: `frontend/src/components/RecommendationList.vue`
  - 展示推荐结果排名、成本、满意度、可达率
  - 点击跳转详情页

- **指标图表**: `frontend/src/components/MetricsChart.vue`
  - 使用 Chart.js
  - 支持：Pareto 前沿散点图、对比柱状图、折线图

- **收敛曲线**: `frontend/src/components/ConvergenceChart.vue`
  - 输入：`nsga3History` / `nsga2History`
  - 输出：NSGA-III / NSGA-II Hypervolume 随迭代代数变化的双折线图
  - 主要用于 `frontend/src/views/Comparison.vue`

- **前沿演化动画**: `frontend/src/components/PopulationAnimation.vue`
  - 输入：`nsga3History` / `nsga2History`
  - 交互：播放、暂停、滑块拖动、代数标签
  - 展示：当前代 Pareto 前沿散点（成本 vs 满意度）
  - 组件内部负责定时器清理与 rerun 后回到第 1 代

### 布局文件

- 主布局: `frontend/src/App.vue`
- 路由定义: `frontend/src/main.js`
- 页面入口: `frontend/index.html`
- 构建配置: `frontend/vite.config.js`

### 按任务找文件

| 任务 | 入口文件 | 相关文件 | 最小回归 |
|------|---------|---------|---------|
| 改推荐接口 | `backend/app/routers/recommendation.py` | `backend/app/services/recommender.py`, `backend/app/models/schemas.py`, `tests/backend/test_recommendation.py` | `python -m pytest tests/backend -q` |
| 改实验接口/结果结构 | `backend/app/routers/experiments.py` | `algorithm/experiments/experiment_runner.py`, `backend/app/models/schemas.py`, `frontend/src/utils/contracts.js`, `tests/backend/test_experiments.py` | `python -m pytest tests/backend/test_experiments.py -q` |
| 改迭代历史捕获 | `algorithm/core/iteration_history.py` | `algorithm/core/nsga3_optimizer.py`, `algorithm/core/nsga2_optimizer.py`, `algorithm/experiments/experiment_runner.py`, `tests/algorithm/test_experiment_runner.py` | `python -m pytest tests/algorithm/test_experiment_runner.py -q` |
| 改对比页可视化 | `frontend/src/views/Comparison.vue` | `frontend/src/components/ConvergenceChart.vue`, `frontend/src/components/PopulationAnimation.vue`, `frontend/src/stores/experiments.js`, `frontend/src/api/experiments.js`, `frontend/src/utils/contracts.js` | `cd frontend && npx vitest run src/tests/contracts.test.js && npm run build` |
| 改反馈持久化 | `backend/app/routers/experiments.py` | `backend/app/services/db.py`, `backend/app/services/feedback_repository.py`, `backend/app/models/schemas.py`, `tests/backend/test_experiments.py` | `python -m pytest tests/backend/test_experiments.py -q` |
| 改实验页展示 | `frontend/src/views/Experiments.vue` | `frontend/src/stores/experiments.js`, `frontend/src/api/experiments.js`, `frontend/src/utils/contracts.js`, `frontend/src/tests/contracts.test.js` | `cd frontend && npx vitest run src/tests/contracts.test.js` |
| 改地图/地址搜索 | `frontend/src/components/QueryForm.vue` | `frontend/src/components/MapView.vue`, `frontend/src/api/amap.js` | `cd frontend && npm run build` |

### 当前并行任务 worktree 映射

| 任务文档 | 分支 | worktree 路径 |
|------|------|------|
| `tasks/task-01-algorithm-visualization.txt` | `task/algorithm-visualization` | `.worktrees/task-01-algorithm-visualization` |
| `tasks/task-02-realtime-experiment.txt` | `task/realtime-experiment` | `.worktrees/task-02-realtime-experiment` |
| `tasks/task-03-multi-city-data.txt` | `task/multi-city-data` | `.worktrees/task-03-multi-city-data` |

---

## 6. 业务逻辑关联图

```
数据模拟层 (simulation/)
  ├── station_generator.py ──→ data/raw/stations_beijing.json
  ├── vehicle_generator.py ──→ data/raw/vehicle_profiles.json
  ├── traffic_generator.py ──→ data/raw/traffic_patterns.json
  └── grid_generator.py ─────→ data/raw/grid_patterns.json
                          ↓
后端服务层 (backend/app/)
  ├── services/data_fusion.py ──→ 融合多源数据
  ├── services/recommender.py ──→ 调用算法层
  └── routers/recommendation.py ──→ 对外REST API
                              ↓
算法核心层 (algorithm/)
  ├── core/nsga3_optimizer.py ──→ NSGA-III主算法
  ├── core/nsga2_optimizer.py ──→ NSGA-II对比算法
  ├── core/iteration_history.py ─→ 统一捕获每代 HV 与 Pareto 前沿摘要
  ├── core/objectives.py ───────→ 三目标函数
  ├── comparison/*.py ──────────→ 对比算法
  └── evaluation/metrics.py ────→ HV/GD/IGD评估
                              ↓
前端展示层 (frontend/)
  ├── views/Home.vue ───────────→ 查询参数 + 地图 + 推荐列表
  ├── components/QueryForm.vue ─→ 地址搜索 / 坐标输入 / 推荐请求
  ├── api/amap.js ──────────────→ 高德地理编码 / 逆地理编码 / 降级提示
  ├── frontend/.env ────────────→ 高德 Key / Security Code 配置入口
  ├── components/MapView.vue ───→ 高德瓦片 + OSM 降级 + 推荐站点标记
  ├── views/Recommendation.vue ─→ 站点详情 + 用户反馈
  ├── views/Comparison.vue ─────→ 算法对比图表 + 收敛曲线 + 前沿演化动画
  ├── components/ConvergenceChart.vue ─→ NSGA 收敛曲线
  ├── components/PopulationAnimation.vue ─→ Pareto 前沿逐代播放
  └── views/Experiments.vue ────→ 实验参数与结果摘要
```

### 数据流

1. **用户请求**: 首页输入起点、终点、电量、时间偏好、价格敏感度与算法
2. **前端适配**: `stores/recommendation.js` 调用 API，`utils/contracts.js` 统一转换字段
3. **数据融合**: 后端调用 vehicle/station/traffic/grid 数据
4. **算法计算**: NSGA-III / NSGA-II / 基线算法输出推荐列表
5. **结果返回**: JSON 格式推荐结果与实验对比结果
6. **前端展示**: 地图标记、推荐列表、详情页、图表页

### 关键依赖

- **算法层**依赖**数据层**的输出格式
- **后端层**依赖**算法层**的Python接口
- **前端层**依赖**后端层**的REST API

### SQLite 闭环实施约定

#### 数据库文件
- 默认数据库文件：`backend/app/data/jdy.db`
- 测试环境应通过临时路径覆盖，避免污染演示数据。

#### 计划中的表结构
- `feedback_records`
  - `id INTEGER PRIMARY KEY AUTOINCREMENT`
  - `user_id TEXT NOT NULL`
  - `station_id TEXT NOT NULL`
  - `rating INTEGER NOT NULL`
  - `comment TEXT`
  - `created_at TEXT NOT NULL`
- `experiment_runs`
  - `id INTEGER PRIMARY KEY AUTOINCREMENT`
  - `run_label TEXT NOT NULL`
  - `station_limit INTEGER NOT NULL`
  - `population_size INTEGER NOT NULL`
  - `n_generations INTEGER NOT NULL`
  - `crossover_probability REAL`
  - `mutation_probability REAL`
  - `time_slot TEXT NOT NULL`
  - `sample_user_count INTEGER NOT NULL`
  - `duration_seconds REAL NOT NULL`
  - `algorithms_json TEXT NOT NULL`
  - `created_at TEXT NOT NULL`

#### 实施顺序
1. `backend/app/services/db.py`：统一连接、建表与数据库路径。
2. `backend/app/services/feedback_repository.py`：实现反馈写入。
3. `backend/app/services/experiment_repository.py` + `experiment_service.py`：实现最新实验记录读取、bootstrap 与手动重算。
4. `frontend/src/stores/experiments.js` + `frontend/src/views/Experiments.vue`：消费真实元数据，不再展示静态参数。

---

## 7. 工程文件清单

### 必需文件

| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| JDY开发手册.md | 根目录 | 开发规范 | ✅ 已创建 |
| JDY项目答辩全过程说明.txt | 根目录 | 答辩讲稿 / 项目复盘 / 部署说明 | ✅ 已创建 |
| README.md | 根目录 | 项目简介 | ✅ 已创建 |
| .gitignore | 根目录 | Git忽略规则 | ✅ 已创建 |
| install.py | 根目录 | 一键安装脚本 | ✅ 已实现 |
| upload_to_github.py | 根目录 | GitHub 上传辅助脚本 | ✅ 已实现 |
| run_all.bat / run_all.sh | 根目录 | 一键启动脚本 | ✅ 已实现 |
| run_backend.bat / run_backend.sh | 根目录 | 后端启动脚本 | ✅ 已实现 |
| run_frontend.bat / run_frontend.sh | 根目录 | 前端启动脚本 | ✅ 已实现 |
| architecture.md | docs/ | 系统架构 | ✅ 已创建 |
| design-notes.md | docs/ | 设计决策 | ✅ 已创建 |
| 6个设计文档 | docs/设计思路/ | 详细设计 | 🔄 待填充 |
| 高德API.txt | 根目录 | 高德地图 key / securityJsCode / 接入示例 | ✅ 已提供 |
| station_generator.py | simulation/ | 充电站数据生成器 | ✅ 已实现 |
| vehicle_generator.py | simulation/ | 车辆画像生成器 | ✅ 已实现 |
| traffic_generator.py | simulation/ | 路况数据生成器 | ✅ 已实现 |
| grid_generator.py | simulation/ | 电网数据生成器 | ✅ 已实现 |
| simulation数据测试 | tests/simulation/ | TDD测试框架 | ✅ 已完成 |
| 数据快照 | data/raw/*.json | 初始模拟数据 | ✅ 已生成 |

### 算法层文件

| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| nsga3_optimizer.py | algorithm/core/ | NSGA-III核心 | ✅ 已实现 |
| nsga2_optimizer.py | algorithm/core/ | NSGA-II对比 | ✅ 已实现 |
| iteration_history.py | algorithm/core/ | NSGA 每代历史捕获与摘要格式化 | ✅ 已实现 |
| objectives.py | algorithm/core/ | 目标函数 | ✅ 已实现 |
| nearest_first.py | algorithm/comparison/ | 最近优先基线 | ✅ 已实现 |
| cheapest_first.py | algorithm/comparison/ | 最低价基线 | ✅ 已实现 |
| weighted_score.py | algorithm/comparison/ | 加权评分法 | ✅ 已实现 |
| 算法层测试 | tests/algorithm/ | TDD回归测试 | ✅ 已完成（含 iteration_history 回归） |
| metrics.py | algorithm/evaluation/ | 评估指标 | ✅ 已实现 |
| experiment_runner.py | algorithm/experiments/ | 实验运行器 | ✅ 已实现 |

### 数据层文件 (已完成)

| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| station_generator.py | simulation/ | 站点数据生成器（支持动态路径） | ✅ 已实现 |
| vehicle_generator.py | simulation/ | 车辆数据生成器（支持动态路径） | ✅ 已实现 |
| traffic_generator.py | simulation/ | 路况数据生成器（支持动态路径） | ✅ 已实现 |
| grid_generator.py | simulation/ | 电网数据生成器（支持动态路径） | ✅ 已实现 |
| paths.py | scripts/ | 项目级动态路径统一入口 | ✅ 已实现 |
| stations_beijing.json | data/raw/ | 站点数据 | ✅ 已生成 |
| vehicle_profiles.json | data/raw/ | 车辆画像 | ✅ 已生成 |
| traffic_patterns.json | data/raw/ | 路况模式 | ✅ 已生成 |
| grid_patterns.json | data/raw/ | 电网模式 | ✅ 已生成 |
### 后端层文件

| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| main.py | backend/app/ | FastAPI入口 | ✅ 已实现 |
| recommendation.py | backend/app/routers/ | 推荐接口 | ✅ 已实现 |
| stations.py | backend/app/routers/ | 站点接口 | ✅ 已实现 |
| experiments.py | backend/app/routers/ | 实验接口 | ✅ 已实现 |
| data_fusion.py | backend/app/services/ | 数据融合 | ✅ 已实现 |
| recommender.py | backend/app/services/ | 推荐服务 | ✅ 已实现 |
| db.py | backend/app/services/ | SQLite基础 | 📌 计划中（未落地） |
| feedback_repository.py | backend/app/services/ | 反馈数据写入 | 📌 计划中（未落地） |
| experiment_repository.py | backend/app/services/ | 实验记录读写 | 📌 计划中（未落地） |
| experiment_service.py | backend/app/services/ | 实验运行与引导 | 📌 计划中（未落地） |
| schemas.py | backend/app/models/ | Pydantic模型 | ✅ 已实现 |
| 后端接口测试 | tests/backend/ | API测试 | ✅ 已完成 (35/35) |
| requirements.txt | 根目录 | 依赖清单 | ✅ 已创建 |
| jdy.db | backend/app/data/ | SQLite 数据文件 | 🔄 运行时生成 |

### 前端层文件


| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| package.json | frontend/ | npm配置 | ✅ 已实现 |
| vite.config.js | frontend/ | 构建配置 | ✅ 已实现 |
| index.html | frontend/ | 页面入口 | ✅ 已实现 |
| main.js | frontend/src/ | Vue入口 | ✅ 已实现 |
| App.vue | frontend/src/ | 根组件 | ✅ 已实现 |
| http.js | frontend/src/api/ | API封装 | ✅ 已实现 |
| amap.js | frontend/src/api/ | 高德地理编码与降级封装 | ✅ 已实现 |
| contracts.js | frontend/src/utils/ | 数据适配 | ✅ 已实现 |
| recommendation.js | frontend/src/stores/ | 推荐状态 | ✅ 已实现 |
| experiments.js | frontend/src/stores/ | 实验状态 | ✅ 已实现 |
| contracts.test.js | frontend/src/tests/ | 契约测试 | ✅ 已完成 |
| Home.vue | frontend/src/views/ | 首页 | ✅ 已实现 |
| Recommendation.vue | frontend/src/views/ | 推荐详情 | ✅ 已实现 |
| Comparison.vue | frontend/src/views/ | 算法对比（含收敛曲线/前沿动画/代数控制） | ✅ 已实现 |
| Experiments.vue | frontend/src/views/ | 实验记录 | ✅ 已实现 |
| MapView.vue | frontend/src/components/ | 地图组件 | ✅ 已实现 |
| QueryForm.vue | frontend/src/components/ | 表单组件 | ✅ 已实现 |
| RecommendationList.vue | frontend/src/components/ | 列表组件 | ✅ 已实现 |
| MetricsChart.vue | frontend/src/components/ | 图表基础组件 | ✅ 已实现 |
| ConvergenceChart.vue | frontend/src/components/ | 收敛曲线组件 | ✅ 已实现 |
| PopulationAnimation.vue | frontend/src/components/ | Pareto 前沿演化动画组件 | ✅ 已实现 |
| StationDetail.vue | frontend/src/components/ | 详情组件 | ✅ 已实现 |
| FeedbackForm.vue | frontend/src/components/ | 反馈组件 | ✅ 已实现 |

### 环境工具与运行命令

| 工具 | 路径 | 说明 |
|------|------|------|
| Python | 系统PATH | Python 3.8+（推荐 3.11） |
| pip | Python内置 | 依赖安装 |
| Node.js | 系统PATH | Node 18+ |
| npm | Node内置 | 前端依赖 |
| Git | 系统PATH | 版本控制 |
| 一键安装 | 项目根目录 | `python install.py` |
| 一键启动 | 项目根目录 | `run_all.bat` / `./run_all.sh` |
| 启动后端 | 项目根目录 | `run_backend.bat` / `./run_backend.sh` |
| 启动前端 | frontend/ | `run_frontend.bat` / `./run_frontend.sh` |
| 前端构建 | frontend/ | `npm run build` |
| 前端测试 | frontend/ | `npx vitest run src/tests/contracts.test.js` |
| 后端导入回归测试 | 项目根目录 | `python -m pytest tests/backend/test_imports.py -q` |
| 实验接口回归测试 | 项目根目录 | `python -m pytest tests/backend/test_experiments.py -q` |

### 快速启动（从零运行完整系统）

#### 推荐方式：一键安装 + 一键启动

```bash
# 1. 进入项目根目录
cd JDY

# 2. 运行一键安装脚本（推荐 Python 3.11）
python install.py

# 3. 配置高德地图 Key（参见根目录 高德API.txt，可选）
#    在 frontend/ 目录下新建 .env 文件并填入以下内容：
#    VITE_AMAP_KEY=<从高德API.txt复制>
#    VITE_AMAP_SECURITY_CODE=<从高德API.txt复制>
#    说明：缺少此配置时地址搜索功能不可用，但坐标手动输入与地图展示仍正常。

# 4. 一键启动
# Windows:
run_all.bat

# Linux/macOS:
./run_all.sh
```

#### 手动方式：分步安装与启动

```bash
# 1. 安装 Python 依赖（项目根目录）
# Windows 推荐直接使用项目内虚拟环境解释器，避免误用系统 Python
.venv\Scripts\python.exe -m pip install -r requirements.txt

# Linux/macOS:
# .venv/bin/python -m pip install -r requirements.txt

# 2. 安装前端依赖
cd frontend && npm install

# 3. 启动后端（项目根目录，另开一个终端）
# Windows:
.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000

# Linux/macOS:
# .venv/bin/python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
# 后端默认监听：http://localhost:8000

# 4. 启动前端（frontend/ 目录，另开一个终端）
cd frontend && npm run dev
# 前端默认监听：http://localhost:5173
```

### 启动成功判定

- 后端启动成功：访问 `http://localhost:8000/health` 返回 `{"status": "ok"}`。
- 前端启动成功：打开 `http://localhost:5173` 能看到首页查询表单。
- **环境排障提示**：若项目根目录已存在 `.venv`，但执行 `.venv\Scripts\python.exe -c "import fastapi"` 仍提示 `ModuleNotFoundError`，说明当前 `.venv` 为空环境或依赖未安装完成，应先重新执行 `.venv\Scripts\python.exe -m pip install -r requirements.txt`，不要误判为源码或 Git 仓库损坏。
- **最小验证可完全跳过高德配置**：如果只验证推荐、详情、实验页主链路，可以不创建 `frontend/.env`，直接手动输入经纬度；此时只有地址搜索不可用，地图展示与推荐链路仍可运行。
- 最小演示路径：
  1. 在首页直接使用默认坐标或手动输入经纬度提交查询；
  2. 能看到地图标点与推荐列表；
  3. 点击进入详情页可看到反馈表单；
  4. 进入实验页能看到算法对比数据。

### 全链路测试验证（证明仓库健康）

接手项目或完成开发后，请依次运行以下命令证明全量测试通过：

```bash
# 1. 运行算法层测试（项目根目录）
python -m pytest tests/algorithm -q
# 预期：全部通过

# 2. 运行后端接口测试（项目根目录）
python -m pytest tests/backend -q
# 预期：全部通过（注意 jdy.db 会在测试时使用临时文件/内存或自动创建）

# 3. 运行前端契约测试（frontend/ 目录）
cd frontend && npx vitest run src/tests/contracts.test.js
# 预期：全部通过

# 4. 验证前端生产构建（frontend/ 目录）
cd frontend && npm run build
# 预期：构建成功，exit 0
```

### 最小回归矩阵

| 改动范围 | 必跑命令 | 通过标准 |
|------|---------|---------|
| 后端导入/启动 | `python -m pytest tests/backend/test_imports.py -q` | FastAPI 从项目根目录可正常导入与启动 |
| 反馈与实验接口 | `python -m pytest tests/backend/test_experiments.py -q` | `/feedback`、`/experiments` 相关测试通过 |
| 算法实验运行器 | `python -m pytest tests/algorithm/test_experiment_runner.py -q` | 实验运行器输出结构不回退，含 `iteration_history` |
| 前端契约适配 | `cd frontend && npx vitest run src/tests/contracts.test.js` | experiments/recommendation 契约适配通过 |
| 前端构建 | `cd frontend && npm run build` | 页面可正常构建，Comparison 页新图表组件可正常编译 |


---

## 8. 手册维护规则

### 维护原则

1. **一项目一手册**
   - 本项目只有这一份开发手册
   - 所有开发日志、技术笔记统一记录在此

2. **同步更新**
   - 代码改动后必须同步更新手册
   - 特别是[依赖库清单](#1-依赖库清单)和[工程文件清单](#7-工程文件清单)
   - 手册记录的是项目基线、设计结论与实施入口；接手时要先运行 `git status` 判断当前工作区真实代码状态与未提交改动

3. **版本记录**
   - 每次手册更新在[开发日志](#2-开发日志)中记录版本号
   - 重大变更需说明原因

4. **复核机制**
   - 手册修改后需经至少2轮无项目背景的Agent复核
   - 复核标准：新接触者能否理解项目结构、知道如何构建、知道在哪里修改

5. **临时文档清理**
   - `docs/superpowers/specs/` 与 `docs/superpowers/plans/` 下的阶段性设计/计划文档，在关键内容同步吸收进本手册后应及时清理
   - 清理前必须确认手册已经包含业务背景、实施顺序、关键文件、运行命令与风险说明，避免形成多头文档

6. **查阅优先**
   - 遇到开发问题 → 优先阅读本手册
   - 修改代码前 → 先查看[改动纪律](#4-改动纪律)
   - 不清楚文件位置 → 查看[目录索引](#3-目录索引)

### 更新流程

```
代码改动 → 更新手册相关章节 → 记录开发日志 → 复核通过 → 提交Git
```

---

**手册版本**: v0.3.3
**最后更新**: 2026-04-08
**维护者**: JDY