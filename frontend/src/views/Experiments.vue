<template>
  <div class="experiments-page">
    <div class="page-header">
      <div>
        <h1>实验管理</h1>
        <p>实验参数配置与结果分析</p>
      </div>
      <div class="header-actions">
        <el-button type="primary" plain @click="goComparison">
          算法对比
        </el-button>
        <el-button type="primary" plain @click="goHome">
          返回首页
        </el-button>
      </div>
    </div>

    <el-alert
      v-if="errorMessage"
      :title="errorMessage"
      type="error"
      show-icon
      :closable="false"
      class="page-alert"
    />

    <div v-loading="store.loading" class="content-wrapper">
      <!-- 运行进度 -->
      <el-card v-if="store.taskStatus === 'running'" class="progress-card" shadow="hover" style="margin-bottom: 20px;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
          <span>算法计算中...</span>
          <el-tag type="warning">第 {{ store.currentGeneration }} 代 / 共 {{ store.totalGenerations }} 代</el-tag>
        </div>
        <el-progress :percentage="store.progress" :stroke-width="15" />
      </el-card>

      <!-- 实验参数表 -->
      <el-card class="params-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>实验参数配置</span>
          </div>
        </template>
        <el-descriptions :column="2" border>
          <el-descriptions-item label="算法数量">{{ algorithmsCount }}</el-descriptions-item>
          <el-descriptions-item label="站点限制">{{ experimentConfig.station_limit }}</el-descriptions-item>
          <el-descriptions-item label="迭代次数">{{ store.taskStatus === 'running' ? store.totalGenerations : experimentConfig.generations }}</el-descriptions-item>
          <el-descriptions-item label="时段">{{ experimentConfig.time_slot }}</el-descriptions-item>
          <el-descriptions-item label="当前任务状态">
            {{ store.taskStatus === 'idle' ? '未运行' : store.taskStatus }}
          </el-descriptions-item>
          <el-descriptions-item label="运行进度">
            {{ store.taskStatus === 'idle' ? '-' : `${store.progress}%` }}
          </el-descriptions-item>
        </el-descriptions>
      </el-card>

      <!-- 算法对比表格 -->
      <el-card class="metrics-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>算法对比表格</span>
          </div>
        </template>
        <el-table :data="sortedComparisons" style="width: 100%">
          <el-table-column prop="label" label="算法" width="120">
            <template #default="{ row }">
              <el-tag :type="getAlgorithmType(row.key)" size="small">
                {{ row.label }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="HV平均值" min-width="120">
            <template #default="{ row }">
              <span class="metric-value">{{ formatMetric(row.metrics?.hv_mean) }}</span>
            </template>
          </el-table-column>
          <el-table-column label="平均成本" min-width="120">
            <template #default="{ row }">
              <span class="metric-value">{{ formatMetric(row.metrics?.avg_cost, '¥') }}</span>
            </template>
          </el-table-column>
          <el-table-column label="平均满意度" min-width="120">
            <template #default="{ row }">
              <span class="metric-value">{{ formatMetric(row.metrics?.avg_satisfaction, '%') }}</span>
            </template>
          </el-table-column>
          <el-table-column label="平均可达率" min-width="120">
            <template #default="{ row }">
              <span class="metric-value">{{ formatMetric(row.metrics?.avg_accessibility, '%') }}</span>
            </template>
          </el-table-column>
          <el-table-column label="排名" width="80">
            <template #default="{ row, $index }">
              <el-tag :type="$index === 0 ? 'success' : 'info'" size="small">
                第 {{ $index + 1 }} 名
              </el-tag>
            </template>
          </el-table-column>
        </el-table>
      </el-card>

      <!-- 最佳算法展示 -->
      <el-card v-if="bestAlgorithm" class="best-algorithm-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>🏆 最佳算法</span>
            <el-tag type="success" size="large">按 HV 排序</el-tag>
          </div>
        </template>
        <div class="best-algorithm">
          <div class="best-algorithm-title">
            {{ bestAlgorithm.label }}
          </div>
          <div class="best-algorithm-metrics">
            <div class="metric">
              <span class="label">HV:</span>
              <span class="value">{{ formatMetric(bestAlgorithm.metrics?.hv_mean) }}</span>
            </div>
            <div class="metric">
              <span class="label">成本:</span>
              <span class="value">{{ formatMetric(bestAlgorithm.metrics?.avg_cost, '¥') }}</span>
            </div>
            <div class="metric">
              <span class="label">满意度:</span>
              <span class="value">{{ formatMetric(bestAlgorithm.metrics?.avg_satisfaction, '%') }}</span>
            </div>
            <div class="metric">
              <span class="label">可达率:</span>
              <span class="value">{{ formatMetric(bestAlgorithm.metrics?.avg_accessibility, '%') }}</span>
            </div>
          </div>
        </div>
      </el-card>

      <!-- 重新运行实验按钮 -->
      <div class="action-buttons">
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
      </div>
    </div>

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
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { useExperimentStore } from '../stores/experiments'

const router = useRouter()
const store = useExperimentStore()
const errorMessage = ref('')
const configDialogVisible = ref(false)
const experimentConfig = ref({
  generations: 50,
  station_limit: 100,
  time_slot: 'peak'
})

// 获取算法数量
const algorithmsCount = computed(() => {
  return store.comparisons?.length || 0
})

// 按 HV 排序后的算法列表
const sortedComparisons = computed(() => {
  return [...(store.comparisons || [])].sort((a, b) => {
    const hvA = a.metrics?.hv_mean || 0
    const hvB = b.metrics?.hv_mean || 0
    return hvB - hvA
  })
})

// 最佳算法（按 HV 排序第一名）
const bestAlgorithm = computed(() => {
  return sortedComparisons.value?.[0] || null
})

// 获取算法标签类型
const getAlgorithmType = (key) => {
  const typeMap = {
    nsga3: 'success',
    nsga2: 'warning',
    nearest: 'info',
    cheapest: 'danger',
    weighted: 'primary'
  }
  return typeMap[key] || 'default'
}

// 格式化指标值
const formatMetric = (value, prefix = '') => {
  if (value === undefined || value === null) return '--'
  const num = Number(value)
  if (isNaN(num)) return '--'

  if (prefix === '%') {
    return `${(num * 100).toFixed(1)}%`
  }
  if (prefix === '¥') {
    return `¥${num.toFixed(2)}`
  }
  return num.toFixed(3)
}

// 导航到对比页面
const goComparison = () => {
  router.push({ name: 'Comparison' })
}

// 导航到首页
const goHome = () => {
  router.push({ name: 'Home' })
}

// 重新运行实验
const rerunExperiments = () => {
  configDialogVisible.value = true
}

const confirmStartExperiment = async () => {
  configDialogVisible.value = false
  errorMessage.value = ''
  try {
    await store.runNewExperiment(experimentConfig.value)
    ElMessage.info('已启动后台实验任务...')
  } catch (error) {
    console.error('启动实验失败:', error)
    errorMessage.value = error?.response?.data?.detail || error?.message || '启动实验失败'
    ElMessage.error(errorMessage.value)
  }
}

// 加载实验数据
const loadExperiments = async () => {
  errorMessage.value = ''
  try {
    await store.fetchComparisons()
    if (!store.comparisons?.length) {
      errorMessage.value = '暂无实验数据'
    }
  } catch (error) {
    console.error('获取实验数据失败:', error)
    errorMessage.value = error?.response?.data?.detail || error?.message || '获取实验数据失败'
    ElMessage.error(errorMessage.value)
  }
}

onMounted(() => {
  loadExperiments()
})
</script>

<style scoped>
.experiments-page {
  min-height: 100vh;
  padding: 24px;
  background: #f5f7fa;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
}

.page-header h1 {
  margin: 0;
  font-size: 28px;
  color: #303133;
}

.page-header p {
  margin-top: 8px;
  color: #909399;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.page-alert {
  margin-bottom: 20px;
}

.content-wrapper {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.params-card,
.metrics-card,
.best-algorithm-card {
  width: 100%;
}

.card-header {
  font-weight: bold;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 10px;
}

.metric-value {
  font-weight: 500;
  color: #409EFF;
}

.best-algorithm-card {
  background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
}

.best-algorithm {
  text-align: center;
  padding: 20px;
}

.best-algorithm-title {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 20px;
}

.best-algorithm-metrics {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  max-width: 600px;
  margin: 0 auto;
}

.metric {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.metric .label {
  font-weight: 500;
  color: #606266;
}

.metric .value {
  font-weight: bold;
  color: #409EFF;
  font-size: 16px;
}

.action-buttons {
  display: flex;
  justify-content: center;
  padding: 20px 0;
}

@media (max-width: 768px) {
  .experiments-page {
    padding: 16px;
  }

  .page-header {
    flex-direction: column;
    align-items: flex-start;
  }

  .header-actions {
    width: 100%;
    justify-content: space-between;
  }

  .best-algorithm-metrics {
    grid-template-columns: 1fr;
    gap: 10px;
  }

  .metric {
    flex-direction: column;
    text-align: center;
    gap: 5px;
  }
}
</style>
