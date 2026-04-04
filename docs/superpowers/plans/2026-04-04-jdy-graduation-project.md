# JDY 毕业设计实施计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 从零初始化 JDY 毕业设计项目骨架，建立统一开发手册、目录结构与设计文档框架，并进入数据层设计。

**Architecture:** 采用轻量级前后端分离 + 算法模块化 + 模拟数据为主的毕业设计实现路径。先把仓库、规范、文档骨架一次搭好，再按数据、算法、后端、前端、答辩材料的顺序推进，避免工程发散。

**Tech Stack:** Git, Markdown, Python, FastAPI, Vue 3, pymoo, SQLite, Leaflet

---

## Chunk 1: Repository bootstrap and project manual

**Files:**
- Create: `C:/Users/lenovo/Desktop/JDY/.gitignore`
- Create: `C:/Users/lenovo/Desktop/JDY/README.md`
- Create: `C:/Users/lenovo/Desktop/JDY/JDY开发手册.md`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/architecture.md`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/design-notes.md`

- [ ] **Step 1: Initialize the Git repository**

Run: `git init` in `C:/Users/lenovo/Desktop/JDY/`
Expected: a new `.git/` directory appears and `git status` works

- [ ] **Step 2: Write the ignore rules**

Include Python caches, Node modules, build artifacts, local environment files, and generated data outputs that should not be committed.

- [ ] **Step 3: Write the project README**

Describe project purpose, tech stack, folder layout, and how the next phases will be executed.

- [ ] **Step 4: Write the development manual**

Fill all 8 required sections:
1. Library/Dependency Inventory
2. Development Log
3. Directory/Table of Contents
4. Modification Discipline
5. UI Layout Guide
6. Business Logic & Impact Map
7. Engineering File Checklist
8. Manual Maintenance Rules

- [ ] **Step 5: Write the top-level architecture docs**

Create `docs/architecture.md` and `docs/design-notes.md` to summarize the project direction before deeper subsystem docs are added.

- [ ] **Step 6: Verify the repository bootstrap**

Run: `git status --short`
Expected: new documentation files and ignore rules appear as untracked changes, no errors from Git

- [ ] **Step 7: Commit the bootstrap**

Run:
```bash
git add .gitignore README.md JDY开发手册.md docs/architecture.md docs/design-notes.md
git commit -m "docs: bootstrap JDY project structure"
```
Expected: commit succeeds and the repository is ready for the next chunk

## Chunk 2: Design documentation framework

**Files:**
- Create: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/01-整体架构设计.md`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/02-数据模型设计.md`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/03-算法目标函数设计.md`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/04-API接口设计.md`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/05-前端页面设计.md`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/06-实验方案设计.md`

- [ ] **Step 1: Create the design-thinking directory**

Run: `mkdir -p docs/设计思路`
Expected: the directory exists under `docs/`

- [ ] **Step 2: Write the six design-thinking documents**

Each document should explain one business area, its scope, and the future files it will influence. Keep the content concise but defense-oriented.

- [ ] **Step 3: Verify the design framework**

Run: `git status --short`
Expected: the six new design docs appear as untracked files

- [ ] **Step 4: Commit the design framework**

Run:
```bash
git add docs/设计思路
```
Then commit with a concise docs message.

## Chunk 3: Directory skeleton for implementation

**Files:**
- Create: `C:/Users/lenovo/Desktop/JDY/data/raw/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/data/processed/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/algorithm/core/__init__.py`
- Create: `C:/Users/lenovo/Desktop/JDY/algorithm/comparison/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/algorithm/evaluation/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/algorithm/experiments/results/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/backend/app/__init__.py`
- Create: `C:/Users/lenovo/Desktop/JDY/backend/app/routers/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/backend/app/services/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/backend/app/models/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/frontend/public/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/frontend/src/views/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/frontend/src/components/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/frontend/src/api/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/simulation/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/tests/algorithm/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/tests/backend/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/tests/integration/.gitkeep`
- Create: `C:/Users/lenovo/Desktop/JDY/scripts/.gitkeep`

- [ ] **Step 1: Create the directory tree**

Use the exact structure from the design document.

- [ ] **Step 2: Verify skeleton integrity**

Run: `git status --short`
Expected: only the intended skeleton placeholders appear as untracked files

- [ ] **Step 3: Commit the skeleton**

Run a focused commit for the empty directory structure.

## Chunk 4: Data-layer preparation and generation rules

**Files:**
- Create: `C:/Users/lenovo/Desktop/JDY/simulation/station_generator.py`
- Create: `C:/Users/lenovo/Desktop/JDY/simulation/vehicle_generator.py`
- Create: `C:/Users/lenovo/Desktop/JDY/simulation/traffic_generator.py`
- Create: `C:/Users/lenovo/Desktop/JDY/simulation/grid_generator.py`
- Create: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/02-数据模型设计.md` (if not already completed in Chunk 2)
- Create: `C:/Users/lenovo/Desktop/JDY/data/raw/stations_beijing.json`
- Create: `C:/Users/lenovo/Desktop/JDY/data/raw/vehicle_profiles.json`
- Create: `C:/Users/lenovo/Desktop/JDY/data/raw/traffic_patterns.json`

- [ ] **Step 1: Define the data fields first**

Before generating files, document the station, vehicle, traffic, and grid fields in `02-数据模型设计.md` so the generators and algorithm agree on a shared schema.

- [ ] **Step 2: Implement simple deterministic generators**

Start with small, reproducible Python scripts that can emit the raw JSON files.

- [ ] **Step 3: Generate a first dataset snapshot**

Run the generator scripts and write the outputs to `data/raw/`.

- [ ] **Step 4: Validate the dataset shape**

Check that the JSON structure matches the documented schema and that the files contain realistic values for defense demo use.

- [ ] **Step 5: Commit the data-layer baseline**

Commit the generator scripts plus the first raw dataset snapshot.

## Chunk 5: Handoff to algorithm and backend planning

**Files:**
- Update: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/03-算法目标函数设计.md`
- Update: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/04-API接口设计.md`
- Update: `C:/Users/lenovo/Desktop/JDY/docs/设计思路/06-实验方案设计.md`

- [ ] **Step 1: Define objective functions**

Write down the exact mathematical definitions for system cost, user satisfaction, and accessibility rate.

- [ ] **Step 2: Define API contracts**

Specify request/response schemas for recommendation, station listing, experiment results, and feedback.

- [ ] **Step 3: Define the experiment matrix**

Lock the baseline algorithms, metrics, and comparison cases so algorithm implementation can proceed without rework.

- [ ] **Step 4: Save the finalized plan update**

Keep the plan file synchronized with the actual project direction before coding begins.

---

## Execution Notes

- Keep changes focused; do not expand scope beyond initialization and the next data-layer step.
- After each chunk, update the development manual with the completed work and any newly discovered dependencies.
- Use frequent commits so the repository remains recoverable.
- Once the bootstrap and documentation framework are in place, move to data-layer implementation before touching algorithm or UI code.
