# JDY Graduation Project Design

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan.

**Goal:** Multi-source influence factor charging station recommendation system using NSGA-III algorithm for graduation design defense

**Architecture:** Lightweight frontend-backend separation with modular algorithm implementation and simulated data for demonstration purposes

**Tech Stack:** Vue 3 + Leaflet (frontend), FastAPI (backend), pymoo (NSGA-III), SQLite (data), Python data generators

---

## Context

这是**毕业设计项目**「基于多源影响因数的充电站推荐系统研究与实现」，用户是即将答辩的学生。当前 `C:/Users/lenovo/Desktop/JDY/` 仅有一个 `需求.txt` 文件，**没有任何代码、仓库或目录结构**。

**特殊要求**：
1. **从零初始化**：需建立 Git 仓库 + 项目手册 + 完整目录
2. **答辩导向**：每个业务链路和工作流制作前需补充思路文件（设计文档）
3. **数据自研**：可从网络查阅充电站/车辆数据，或自行设计合理模拟数据
4. **遵循手册开发原则**：按 `{工程名}开发手册.md` 规范操作

## Core Design Principles

### 1. Architecture Approach (Designed for Graduation Defense)

**Core Goal:** Not to build a production system, but to **verify the effectiveness of NSGA-III algorithm in charging station recommendation scenarios** and **clearly demonstrate the complete research process**.

**Recommended Architecture:** Lightweight frontend-backend separation + modular algorithms + simulated data

```
┌─────────────────────────────────────────────────────────┐
│                   Frontend Layer (Defense Demo Layer)     │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────┐  │
│  │  Map        │  │  Recommendation│  │  Algorithm      │  │
│  │  (Vue/Leaflet)││  Results    │  │  Comparison     │  │
│  └─────────────┘  └─────────────┘  └─────────────────┘  │
└─────────────────────────────────────────────────────────┘
                          ↓ REST API
┌─────────────────────────────────────────────────────────┐
│                   Backend Service Layer                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  Data Fusion │  │  Recommendation│  │  Experiment  │  │
│  │  (FastAPI)   │  │  Service    │  │  Records     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                          ↓ Python API
┌─────────────────────────────────────────────────────────┐
│                   Algorithm Core Layer                   │
│  ┌──────────────────────────────────────────────────┐  │
│  │  NSGA-III Core + Comparison Algorithms (NSGA-II/ │  │
│  │  Greedy/Weighted)                              │  │
│  │  Objectives: System Cost / User Satisfaction /   │  │
│  │  Accessibility Rate                            │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
                          ↓ Simulated Data
┌─────────────────────────────────────────────────────────┐
│                   Data Simulation Layer                   │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │
│  │Vehicle  │  │Station  │  │Traffic  │  │Grid     │   │
│  │Sim      │  │Sim      │  │Sim      │  │Sim      │   │
│  │(pos/bat)│  │(status/price)│(congestion/time)│(load)│   │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘   │
└─────────────────────────────────────────────────────────┘
```

### 2. Technology Selection

| Layer | Technology | Reason |
|-----|------|------|
| Frontend | Vue 3 + Leaflet API | Lightweight, rich docs, mature map visualization |
| Backend | Python FastAPI | Async, auto-doc generation, seamless integration with algorithm layer |
| Algorithm | pymoo (NSGA-III) + custom objectives | Mature library + thesis innovation point |
| Data | Simulated data generator + SQLite | Controllable, portable, no external dependencies |
| Documentation | Markdown + diagrams | Easy version control and defense presentation |

### 3. Directory Structure

```
JDY/
├── JDY开发手册.md                      # Project development manual (required)
├── README.md                           # Project introduction
├── .gitignore                          # Git ignore rules
├── docs/
│   ├── architecture.md                 # System architecture
│   ├── design-notes.md                 # Design decisions
│   └── design-notes/                   # Design thinking files
│       ├── 01-整体架构设计.md
│       ├── 02-数据模型设计.md
│       ├── 03-算法目标函数设计.md
│       ├── 04-API接口设计.md
│       ├── 05-前端页面设计.md
│       └── 06-实验方案设计.md
├── data/
│   ├── raw/
│   │   ├── stations_beijing.json
│   │   ├── vehicle_profiles.json
│   │   └── traffic_patterns.json
│   └── processed/
│       ├── station_features.csv
│       └── user_scenarios.csv
├── algorithm/
│   ├── core/
│   │   ├── nsga3_optimizer.py
│   │   ├── nsga2_optimizer.py
│   │   ├── objectives.py
│   │   └── utils.py
│   ├── comparison/
│   │   ├── nearest_first.py
│   │   ├── cheapest_first.py
│   │   └── weighted_score.py
│   ├── evaluation/
│   │   ├── metrics.py
│   │   └── visualizer.py
│   └── experiments/
│       ├── experiment_runner.py
│       └── results/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routers/
│   │   │   ├── recommendation.py
│   │   │   ├── stations.py
│   │   │   └── experiments.py
│   │   ├── services/
│   │   │   ├── data_fusion.py
│   │   │   ├── recommender.py
│   │   │   └── experiment_service.py
│   │   └── models/
│   │       └── schemas.py
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── views/
│   │   │   ├── Home.vue
│   │   │   ├── Recommendation.vue
│   │   │   ├── Comparison.vue
│   │   │   └── Experiments.vue
│   │   ├── components/
│   │   │   ├── MapView.vue
│   │   │   ├── StationCard.vue
│   │   │   └── MetricsChart.vue
│   │   ├── api/
│   │   │   └── index.js
│   │   └── App.vue
│   └── package.json
├── simulation/
│   ├── station_generator.py
│   ├── vehicle_generator.py
│   ├── traffic_generator.py
│   └── grid_generator.py
├── tests/
│   ├── algorithm/
│   ├── backend/
│   └── integration/
└── scripts/
    ├── setup.sh
    ├── generate_data.sh
    └── run_experiments.sh
```

## Key Design Files for Defense

### Design Documentation (Defense PPT Materials)
- `docs/architecture.md`: System architecture diagram, technology selection rationale
- `docs/design-notes.md`: Design decision records (why NSGA-III? why simulated data?)
- `docs/design-notes/*.md`: Detailed design for each stage (proves work volume)

### Data Files (Supporting Experimental Credibility)
- `data/raw/stations_*.json`: Basic charging station data (must source or generation rules)
- `data/processed/*.csv`: Processed feature data
- `algorithm/experiments/results/*.json`: Experimental results (NSGA-III vs baseline)

### Core Code (Defense Code Demonstration)
- `algorithm/core/nsga3_optimizer.py`: NSGA-III core implementation
- `algorithm/core/objectives.py`: Objective function definition (multi-source data fusion)
- `backend/app/routers/recommendation.py`: Recommendation interface (system design)
- `frontend/src/views/Comparison.vue`: Algorithm comparison page (defense demo)

### Development Manual (Engineering Capability Proof)
- `JDY开发手册.md`: Complete 8 sections, proving engineering capabilities

## Implementation Steps

### Phase 1: Environment Initialization + Manual Setup (1-2 days)
- Initialize Git repository in JDY directory
- Create `.gitignore`
- Create `JDY开发手册.md` (8 complete sections)
- Create `README.md`
- Create `docs/design-notes/` with 6 design documents

### Phase 2: Data Layer Preparation (2-3 days)
- Research public charging station datasets (e.g., Beijing)
- Design data generation rules
- Implement simulation data generators
- Generate and save data to `data/` directory
- Create `docs/design-notes/02-数据模型设计.md`

### Phase 3: Algorithm Core (4-5 days)
- Implement NSGA-III optimizer using pymoo
- Define three objective functions (cost, satisfaction, accessibility)
- Implement comparison algorithms
- Implement evaluation metrics (HV, GD, IGD)
- Run comparative experiments
- Create design documents for objectives and experiments

### Phase 4: Backend Development (3-4 days)
- Set up FastAPI project structure
- Implement data fusion service
- Implement recommendation service
- Implement experiment result query service
- Create API design document

### Phase 5: Frontend Development (3-4 days)
- Set up Vue project + map SDK
- Implement map page with recommendations
- Implement recommendation detail page
- Implement algorithm comparison page
- Implement experiment records page
- Create frontend design document

### Phase 6: Integration + Defense Preparation (2-3 days)
- Frontend-backend integration
- Complete development manual
- Generate defense PPT materials
- Optional: Record system demo video

## Verification Checklist

### Environment Verification
- [ ] `.git/` directory exists in JDY
- [ ] `JDY开发手册.md` exists with 8 complete sections
- [ ] `docs/design-notes/` directory contains 6 design documents
- [ ] `data/` directory contains simulated data

### Function Verification
- [ ] Can generate simulated charging station, vehicle, traffic data
- [ ] NSGA-III algorithm runs and outputs Pareto solutions
- [ ] Can implement comparison experiments with NSGA-II, greedy
- [ ] Backend API returns recommendation results
- [ ] Frontend displays map and recommendation results
- [ ] Frontend displays algorithm comparison charts

### Defense Materials Verification
- [ ] System architecture diagram (technical + data flow)
- [ ] Algorithm flowchart (NSGA-III execution process)
- [ ] Comparative experiment results (convergence curves, metrics)
- [ ] Recommendation effect display (map screenshots)
- [ ] Data source documentation

## Next Actions
1. Initialize Git repository
2. Create project development manual
3. Establish design documentation framework
4. Begin data layer design
5. Implement algorithm core
6. Build frontend-backend integration
7. Prepare defense materials