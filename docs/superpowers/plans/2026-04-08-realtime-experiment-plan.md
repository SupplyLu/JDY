# Realtime Experiment Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement asynchronous execution and realtime progress feedback for optimization experiments without blocking HTTP requests.
**Architecture:** FastAPI BackgroundTasks + in-memory dictionary for state tracking. Pymoo Callback for generation-level progress updates. Vue 3 frontend polling.
**Tech Stack:** FastAPI, Pymoo, Vue 3, Pinia

---

## Chunk 1: Backend Setup & Schema
Define the request schemas and setup the in-memory store.

**Files:**
- Modify: `backend/app/models/schemas.py`
- Modify: `backend/app/routers/experiments.py`

- [ ] **Step 1: Add ExperimentConfig to schemas.py**
Open `backend/app/models/schemas.py`. Add:
```python
class ExperimentConfig(BaseModel):
    """Configuration for running an experiment."""
    generations: int = Field(50, ge=10, le=500)
    station_limit: int = Field(50, ge=10, le=500)
    algorithms: List[str] = Field(default=["nsga3", "nsga2", "nearest", "cheapest", "weighted"])
    time_slot: str = Field(default="peak")
```

- [ ] **Step 2: Add memory store to experiments.py**
In `backend/app/routers/experiments.py`, add imports:
```python
import uuid
from fastapi import BackgroundTasks, HTTPException
from typing import Dict, Any
from ..models.schemas import ExperimentConfig, FeedbackRequest
```
And add the global dict:
```python
# In-memory task store
running_tasks: Dict[str, dict] = {}
```

- [ ] **Step 3: Commit**
```bash
git add backend/app/models/schemas.py backend/app/routers/experiments.py
git commit -m "feat(backend): add experiment config schema and memory store"
```

---

## Chunk 2: Optimizer Progress Callback
Add a callback mechanism to pymoo optimizers to report progress generation by generation.

**Files:**
- Modify: `algorithm/core/nsga3_optimizer.py`
- Modify: `algorithm/core/nsga2_optimizer.py`
- Modify: `algorithm/experiments/experiment_runner.py`

- [ ] **Step 1: Create Pymoo Callback Wrapper in both optimizers**
In `algorithm/core/nsga3_optimizer.py`, add import:
```python
from pymoo.core.callback import Callback
```
Change `optimize` signature to accept `progress_callback=None`:
```python
    def optimize(
        self,
        user: Dict[str, Any],
        stations: List[Dict[str, Any]],
        grid: Dict[str, Any],
        time_slot: str = "peak",
        progress_callback=None
    ) -> List[Dict[str, Any]]:
```
Inside `optimize`, before `minimize`, define the callback if needed:
```python
        class ProgressCallback(Callback):
            def __init__(self, external_cb) -> None:
                super().__init__()
                self.external_cb = external_cb

            def notify(self, algorithm):
                if self.external_cb:
                    self.external_cb(algorithm.n_gen)

        cb = ProgressCallback(progress_callback) if progress_callback else None
```
Pass `callback=cb` to the `minimize` call.

Repeat this exact same change for `algorithm/core/nsga2_optimizer.py`.

- [ ] **Step 2: Modify ExperimentRunner**
In `algorithm/experiments/experiment_runner.py`:
Modify `run_comparison` signature:
```python
    def run_comparison(self, n_generations: int = 10, algorithms: List[str] = None, progress_callback=None) -> Dict[str, Any]:
```
Inside the method, wrap `progress_callback` to report which algorithm is running.
Example for NSGA3:
```python
        def nsga3_cb(gen):
            if progress_callback:
                progress_callback("nsga3", gen, n_generations)

        # Then pass progress_callback=nsga3_cb into nsga3_optimizer.optimize()
```
Example for NSGA2:
```python
        def nsga2_cb(gen):
            if progress_callback:
                progress_callback("nsga2", gen, n_generations)

        # Then pass progress_callback=nsga2_cb into nsga2_optimizer.optimize()
```

- [ ] **Step 3: Update Test**
Run `python -m pytest tests/algorithm/test_experiment_runner.py` to ensure it still works without callbacks.

- [ ] **Step 4: Commit**
```bash
git add algorithm/core/nsga3_optimizer.py algorithm/core/nsga2_optimizer.py algorithm/experiments/experiment_runner.py
git commit -m "feat(algorithm): add progress callback to optimizers"
```

---

## Chunk 3: Backend Async Endpoints
Implement the actual run and status endpoints.

**Files:**
- Modify: `backend/app/routers/experiments.py`
- Modify: `tests/backend/test_experiments.py`

- [ ] **Step 1: Write test for endpoints**
In `tests/backend/test_experiments.py`, add:
```python
@pytest.mark.asyncio
async def test_run_experiment_async():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Start
        start_res = await client.post("/api/v1/experiments/run", json={"generations": 10, "station_limit": 10})
        assert start_res.status_code == 200
        task_id = start_res.json()["task_id"]

        # Check status
        status_res = await client.get(f"/api/v1/experiments/status/{task_id}")
        assert status_res.status_code == 200
        assert status_res.json()["status"] in ["running", "completed"]
```

- [ ] **Step 2: Add background worker function**
In `backend/app/routers/experiments.py`:
```python
def run_experiment_task(task_id: str, config: ExperimentConfig):
    try:
        stations = data_service.get_all_stations()[:config.station_limit]
        users = data_service.vehicles[:1] if data_service.vehicles else [{"origin_latitude": 39.9, "origin_longitude": 116.4, "battery_level": 30, "expected_charge_ratio": 0.5}]
        grid = data_service.get_current_grid_status()

        def progress_cb(alg_name, current_gen, total_gen):
            # Calculate overall progress. Assume nsga3 is 0-50%, nsga2 is 50-100%
            base = 0
            if alg_name == "nsga2":
                base = 50

            # Simple assumption: 2 algorithms take 50% each
            alg_progress = (current_gen / total_gen) * 50
            running_tasks[task_id]["progress"] = round(base + alg_progress, 1)
            running_tasks[task_id]["current_generation"] = current_gen

        runner = ExperimentRunner(stations, users, grid, config.time_slot)
        results = runner.run_comparison(n_generations=config.generations, progress_callback=progress_cb)

        running_tasks[task_id]["status"] = "completed"
        running_tasks[task_id]["progress"] = 100.0
        running_tasks[task_id]["results"] = {"algorithms": results}

    except Exception as e:
        running_tasks[task_id]["status"] = "error"
        running_tasks[task_id]["error_message"] = str(e)
```

- [ ] **Step 3: Add Endpoints**
In `backend/app/routers/experiments.py`:
```python
@router.post("/experiments/run")
async def start_experiment(config: ExperimentConfig, background_tasks: BackgroundTasks):
    task_id = str(uuid.uuid4())
    running_tasks[task_id] = {
        "task_id": task_id,
        "status": "running",
        "progress": 0.0,
        "current_generation": 0,
        "total_generations": config.generations,
        "results": None
    }
    background_tasks.add_task(run_experiment_task, task_id, config)
    return {"task_id": task_id, "status": "started"}

@router.get("/experiments/status/{task_id}")
async def get_experiment_status(task_id: str):
    if task_id not in running_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    return running_tasks[task_id]
```

- [ ] **Step 4: Verify test passes**
Run `python -m pytest tests/backend/test_experiments.py -v`

- [ ] **Step 5: Commit**
```bash
git add backend/app/routers/experiments.py tests/backend/test_experiments.py
git commit -m "feat(backend): add async run and status endpoints"
```

---

## Chunk 4: Frontend API and Store
Update the Vue frontend data layer to handle polling.

**Files:**
- Modify: `frontend/src/api/experiments.js`
- Modify: `frontend/src/stores/experiments.js`

- [ ] **Step 1: Update API client**
In `frontend/src/api/experiments.js`, add:
```javascript
export const startExperiment = (config) => {
  return http.post('/experiments/run', config)
}

export const getExperimentStatus = (taskId) => {
  return http.get(`/experiments/status/${taskId}`)
}
```

- [ ] **Step 2: Update Store**
In `frontend/src/stores/experiments.js`:
Add state properties:
```javascript
    taskId: null,
    taskStatus: 'idle', // idle, running, completed, error
    progress: 0,
    currentGeneration: 0,
    totalGenerations: 50,
    pollingInterval: null
```
Add actions:
```javascript
    async runNewExperiment(config) {
      try {
        const res = await startExperiment(config)
        this.taskId = res.task_id
        this.taskStatus = 'running'
        this.progress = 0
        this.currentGeneration = 0
        this.totalGenerations = config.generations
        this.startPolling()
      } catch (err) {
        this.taskStatus = 'error'
        throw err
      }
    },

    startPolling() {
      if (this.pollingInterval) clearInterval(this.pollingInterval)
      this.pollingInterval = setInterval(async () => {
        try {
          const res = await getExperimentStatus(this.taskId)
          this.progress = res.progress
          this.currentGeneration = res.current_generation
          this.taskStatus = res.status

          if (res.status === 'completed') {
            this.stopPolling()
            this.comparisons = adaptExperimentResponse(res.results)
          } else if (res.status === 'error') {
            this.stopPolling()
          }
        } catch (err) {
          this.stopPolling()
          this.taskStatus = 'error'
        }
      }, 1000)
    },

    stopPolling() {
      if (this.pollingInterval) {
        clearInterval(this.pollingInterval)
        this.pollingInterval = null
      }
    }
```

- [ ] **Step 3: Commit**
```bash
git add frontend/src/api/experiments.js frontend/src/stores/experiments.js
git commit -m "feat(frontend): add experiment polling to store"
```

---

## Chunk 5: Frontend UI
Implement the configuration dialog and progress bar.

**Files:**
- Modify: `frontend/src/views/Experiments.vue`

- [ ] **Step 1: Add config dialog to template**
At the bottom of `Experiments.vue` template, add:
```html
    <!-- 实验配置弹窗 -->
    <el-dialog v-model="configDialogVisible" title="配置新实验" width="500px">
      <el-form :model="experimentConfig" label-width="100px">
        <el-form-item label="迭代次数">
          <el-slider v-model="experimentConfig.generations" :min="10" :max="200" :step="10" />
        </el-form-item>
        <el-form-item label="站点限制">
          <el-slider v-model="experimentConfig.station_limit" :min="10" :max="300" :step="10" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="configDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmStartExperiment">开始运行</el-button>
      </template>
    </el-dialog>
```

- [ ] **Step 2: Add progress card to template**
Above the params card:
```html
      <!-- 运行进度 -->
      <el-card v-if="store.taskStatus === 'running'" class="progress-card" shadow="hover" style="margin-bottom: 20px;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
          <span>算法计算中...</span>
          <el-tag type="warning">第 {{ store.currentGeneration }} 代 / 共 {{ store.totalGenerations }} 代</el-tag>
        </div>
        <el-progress :percentage="store.progress" :stroke-width="15" />
      </el-card>
```

- [ ] **Step 3: Update script logic**
Replace `rerunExperiments` logic:
```javascript
const configDialogVisible = ref(false)
const experimentConfig = ref({
  generations: 50,
  station_limit: 100,
  time_slot: 'peak'
})

const rerunExperiments = () => {
  configDialogVisible.value = true
}

const confirmStartExperiment = async () => {
  configDialogVisible.value = false
  try {
    await store.runNewExperiment(experimentConfig.value)
    ElMessage.info('已启动后台实验任务...')
  } catch (err) {
    ElMessage.error('启动实验失败')
  }
}
```
Update button state:
```html
        <el-button
          type="primary"
          size="large"
          :loading="store.taskStatus === 'running'"
          :disabled="store.taskStatus === 'running'"
          @click="rerunExperiments"
        >
          <el-icon><Refresh /></el-icon>
          {{ store.taskStatus === 'running' ? '运行中...' : '重新运行实验' }}
        </el-button>
```

- [ ] **Step 4: Commit**
```bash
git add frontend/src/views/Experiments.vue
git commit -m "feat(frontend): add config dialog and progress bar"
```

---

## Chunk 6: JDY Development Manual Update
Update the manual to document the new realtime mechanism.

**Files:**
- Modify: `JDY开发手册.md`

- [ ] **Step 1: Update API section & Logging**
Open `JDY开发手册.md`, add an entry to the Development Log for today noting the Realtime Experiment mechanism implementation. Add the new `POST /api/v1/experiments/run` and `GET /api/v1/experiments/status/{task_id}` to the docs.

- [ ] **Step 2: Commit**
```bash
git add JDY开发手册.md
git commit -m "docs: document realtime experiment mechanism in manual"
```
