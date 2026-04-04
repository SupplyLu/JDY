# JDY开发手册

> 基于多源影响因数的充电站推荐系统研究与实现
> 作者: JDY | 最后更新: 2026-04-04

---

## 目录

1. [依赖库清单](#1-依赖库清单)
2. [开发日志](#2-开发日志)
3. [目录索引](#3-目录索引)
4. [改动纪律](#4-改动纪律)
5. [UI布局说明](#5-ui布局说明)
6. [业务逻辑关联图](#6-业务逻辑关联图)
7. [工程文件清单](#7-工程文件清单)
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
| vue | ^3.3.0 | https://vuejs.org | npm包 | 组件/响应式/路由 | 不可移除 | - | Node 16+ | 前端框架 | `import { ref } from 'vue'` |
| vue-router | ^4.2.0 | https://router.vuejs.org | npm包 | 页面路由 | 不可移除 | - | Node 16+ | 单页应用路由 | `import { createRouter } from 'vue-router'` |
| leaflet | ^1.9.0 | https://leafletjs.com | npm包 | 地图渲染/交互 | 不可移除 | - | Node 16+ | 地图可视化 | `import L from 'leaflet'` |
| axios | ^1.4.0 | https://axios-http.com | npm包 | HTTP请求 | 不可移除 | - | Node 16+ | API调用 | `import axios from 'axios'` |
| chart.js | ^4.3.0 | https://www.chartjs.org | npm包 | 图表绘制 | 不可移除 | - | Node 16+ | 算法对比图表 | `import { Chart } from 'chart.js'` |

### 算法/数据依赖

| 库名 | 版本 | 官方URL | 接口类型 | 使用部分 | 移除可能 | 推荐保留 | 环境要求 | 工程作用 | 示例代码 |
|------|------|---------|---------|---------|---------|---------|---------|---------|---------|
| matplotlib | ^3.7.0 | https://matplotlib.org | Python库 | 绘图/可视化 | 不可移除 | - | Python 3.8+ | Pareto前沿可视化 | `import matplotlib.pyplot as plt` |
| scipy | ^1.10.0 | https://scipy.org | Python库 | 统计计算 | 可移除(未用) | 保留(扩展用) | Python 3.8+ | 高级数学运算 | `from scipy import stats` |

---

## 2. 开发日志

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
├── README.md                           # 项目简介
├── .gitignore                          # Git忽略规则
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
└── scripts/                            # 工具脚本
```

---

## 4. 改动纪律

**铁律：只改指定业务部分。无兼容/逻辑问题绝不变更其他业务。**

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
| 首页/地图页 | `/` | 输入起点终点电量，显示地图推荐 | MapView.vue, StationCard.vue |
| 推荐详情页 | `/recommendation/:id` | 显示推荐方案对比指标 | MetricsChart.vue |
| 算法对比页 | `/comparison` | NSGA-III vs 基线算法图表对比 | MetricsChart.vue (多组) |
| 实验记录页 | `/experiments` | 历次实验参数与结果 | 表格+图表组合 |

### 关键组件位置

- **地图容器**: `frontend/src/components/MapView.vue`
  - 使用Leaflet渲染
  - 显示充电站标记、推荐路径
  - 交互：点击站点显示详情卡片

- **站点卡片**: `frontend/src/components/StationCard.vue`
  - 显示站点名称、价格、排队情况
  - 推荐评分展示
  - 点击跳转详情

- **指标图表**: `frontend/src/components/MetricsChart.vue`
  - 使用Chart.js
  - 支持：收敛曲线、Pareto前沿、对比柱状图

### 布局文件

- 主布局: `frontend/src/App.vue`
- 路由配置: `frontend/src/router/index.js` (待创建)
- 全局样式: `frontend/src/assets/main.css` (待创建)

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
  ├── core/objectives.py ───────→ 三目标函数
  ├── comparison/*.py ──────────→ 对比算法
  └── evaluation/metrics.py ────→ HV/GD/IGD评估
                              ↓
前端展示层 (frontend/)
  ├── views/Home.vue ───────────→ 地图+输入
  ├── views/Recommendation.vue ─→ 推荐详情
  ├── views/Comparison.vue ─────→ 算法对比
  └── views/Experiments.vue ────→ 实验记录
```

### 数据流

1. **用户请求**: 输入起点、终点、当前电量
2. **数据融合**: 后端调用vehicle/station/traffic/grid数据
3. **算法计算**: NSGA-III求解Pareto最优解集
4. **结果返回**: JSON格式推荐列表
5. **前端展示**: 地图标记 + 指标图表

### 关键依赖

- **算法层**依赖**数据层**的输出格式
- **后端层**依赖**算法层**的Python接口
- **前端层**依赖**后端层**的REST API

---

## 7. 工程文件清单

### 必需文件

| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| JDY开发手册.md | 根目录 | 开发规范 | ✅ 已创建 |
| README.md | 根目录 | 项目简介 | ✅ 已创建 |
| .gitignore | 根目录 | Git忽略规则 | ✅ 已创建 |
| architecture.md | docs/ | 系统架构 | ✅ 已创建 |
| design-notes.md | docs/ | 设计决策 | ✅ 已创建 |
| 6个设计文档 | docs/设计思路/ | 详细设计 | 🔄 待填充 |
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
| nsga2_optimizer.py | algorithm/core/ | NSGA-II对比 | ⬜ 待实现 |
| objectives.py | algorithm/core/ | 目标函数 | ✅ 已实现 |
| nearest_first.py | algorithm/comparison/ | 最近优先基线 | ✅ 已实现 |
| cheapest_first.py | algorithm/comparison/ | 最低价基线 | ✅ 已实现 |
| weighted_score.py | algorithm/comparison/ | 加权评分法 | ✅ 已实现 |
| 算法层测试 | tests/algorithm/ | TDD回归测试 | ✅ 已完成 (20/20) |
| metrics.py | algorithm/evaluation/ | 评估指标 | ✅ 已实现 |
| experiment_runner.py | algorithm/experiments/ | 实验运行器 | ✅ 已实现 |

### 数据层文件 (已完成)

| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| station_generator.py | simulation/ | 站点数据生成器 | ✅ 已实现 |
| vehicle_generator.py | simulation/ | 车辆数据生成器 | ✅ 已实现 |
| traffic_generator.py | simulation/ | 路况数据生成器 | ✅ 已实现 |
| grid_generator.py | simulation/ | 电网数据生成器 | ✅ 已实现 |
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
| schemas.py | backend/app/models/ | Pydantic模型 | ✅ 已实现 |
| 后端接口测试 | tests/backend/ | API测试 | ✅ 已完成 (12/12) |
| requirements.txt | 根目录 | 依赖清单 | ✅ 已创建 |

### 前端层文件


| 文件 | 路径 | 作用 | 状态 |
|------|------|------|------|
| package.json | frontend/ | npm配置 | ⬜ 待创建 |
| App.vue | frontend/src/ | 根组件 | ⬜ 待实现 |
| Home.vue | frontend/src/views/ | 首页 | ⬜ 待实现 |
| Recommendation.vue | frontend/src/views/ | 推荐详情 | ⬜ 待实现 |
| Comparison.vue | frontend/src/views/ | 算法对比 | ⬜ 待实现 |
| MapView.vue | frontend/src/components/ | 地图组件 | ⬜ 待实现 |

### 前端层文件
| 工具 | 路径 | 说明 |
|------|------|------|
| Python | 系统PATH | Python 3.8+ |
| pip | Python内置 | 依赖安装 |
| Node.js | 系统PATH | Node 16+ |
| npm | Node内置 | 前端依赖 |
| Git | 系统PATH | 版本控制 |

---

## 8. 手册维护规则

### 维护原则

1. **一项目一手册**
   - 本项目只有这一份开发手册
   - 所有开发日志、技术笔记统一记录在此

2. **同步更新**
   - 代码改动后必须同步更新手册
   - 特别是[依赖库清单](#1-依赖库清单)和[工程文件清单](#7-工程文件清单)

3. **版本记录**
   - 每次手册更新在[开发日志](#2-开发日志)中记录版本号
   - 重大变更需说明原因

4. **复核机制**
   - 手册修改后需经至少2轮无项目背景的Agent复核
   - 复核标准：新接触者能否理解项目结构、知道如何构建、知道在哪里修改

5. **查阅优先**
   - 遇到开发问题 → 优先阅读本手册
   - 修改代码前 → 先查看[改动纪律](#4-改动纪律)
   - 不清楚文件位置 → 查看[目录索引](#3-目录索引)

### 更新流程

```
代码改动 → 更新手册相关章节 → 记录开发日志 → 复核通过 → 提交Git
```

---

**手册版本**: v0.1.0
**最后更新**: 2026-04-04
**维护者**: JDY