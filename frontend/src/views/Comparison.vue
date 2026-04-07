<template>
  <div class="comparison-page">
    <div class="page-header">
      <div>
        <h1>算法对比</h1>
        <p>多目标优化算法性能对比分析</p>
      </div>
      <el-button type="primary" plain @click="goHome">
        返回首页
      </el-button>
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
      <el-card class="control-card" shadow="hover">
        <div class="control-panel">
          <div class="control-item">
            <span class="control-label">迭代代数</span>
            <el-input-number
              v-model="generations"
              :min="1"
              :max="100"
              controls-position="right"
            />
          </div>
          <div class="control-item">
            <span class="control-label">实验样本数</span>
            <el-input-number
              v-model="limit"
              :min="1"
              :max="200"
              controls-position="right"
            />
          </div>
          <el-button type="primary" :loading="store.loading" @click="loadComparisons">
            重新运行实验
          </el-button>
        </div>
      </el-card>

      <!-- 算法指标对比表格 -->
      <el-card class="metrics-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>算法性能指标对比</span>
          </div>
        </template>
        <el-table :data="store.comparisons" style="width: 100%">
          <el-table-column prop="label" label="算法" width="120" />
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
        </el-table>
      </el-card>

      <!-- 图表区域 -->
      <el-row :gutter="20" class="charts-row">
        <el-col :xs="24" :md="12">
          <el-card class="chart-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <span>Pareto 前沿对比</span>
              </div>
            </template>
            <div class="chart-container">
              <MetricsChart
                v-if="paretoChartData"
                type="scatter"
                :data="paretoChartData"
                title="Pareto 前沿 (成本 vs 满意度)"
              />
              <el-empty v-else description="暂无 Pareto 前沿数据" />
            </div>
          </el-card>
        </el-col>

        <el-col :xs="24" :md="12">
          <el-card class="chart-card" shadow="hover">
            <template #header>
              <div class="card-header">
                <span>HV 指标对比</span>
              </div>
            </template>
            <div class="chart-container">
              <MetricsChart
                v-if="hvChartData"
                type="bar"
                :data="hvChartData"
                title="Hypervolume (HV) 平均值"
              />
              <el-empty v-else description="暂无 HV 指标数据" />
            </div>
          </el-card>
        </el-col>
      </el-row>

      <el-card class="chart-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>收敛曲线对比</span>
          </div>
        </template>
        <div class="chart-container">
          <ConvergenceChart
            :nsga3-history="nsga3History"
            :nsga2-history="nsga2History"
          />
        </div>
      </el-card>

      <el-card class="chart-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>Pareto 前沿演化动画</span>
          </div>
        </template>
        <div class="chart-container">
          <PopulationAnimation
            :nsga3-history="nsga3History"
            :nsga2-history="nsga2History"
          />
        </div>
      </el-card>

      <!-- 算法详情 -->
      <el-card class="details-card" shadow="hover">
        <template #header>
          <div class="card-header">
            <span>算法详细指标</span>
          </div>
        </template>
        <el-descriptions :column="3" border>
          <el-descriptions-item
            v-for="item in store.comparisons"
            :key="item.key"
            :label="item.label"
          >
            <div class="algorithm-detail">
              <p><strong>HV:</strong> {{ formatMetric(item.metrics?.hv_mean) }}</p>
              <p><strong>成本:</strong> {{ formatMetric(item.metrics?.avg_cost, '¥') }}</p>
              <p><strong>满意度:</strong> {{ formatMetric(item.metrics?.avg_satisfaction, '%') }}</p>
              <p><strong>可达率:</strong> {{ formatMetric(item.metrics?.avg_accessibility, '%') }}</p>
            </div>
          </el-descriptions-item>
        </el-descriptions>
      </el-card>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import ConvergenceChart from '../components/ConvergenceChart.vue'
import MetricsChart from '../components/MetricsChart.vue'
import PopulationAnimation from '../components/PopulationAnimation.vue'
import { useExperimentStore } from '../stores/experiments'

const router = useRouter()
const store = useExperimentStore()
const errorMessage = ref('')
const limit = ref(50)
const generations = ref(5)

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

const nsga3History = computed(() => {
  return store.comparisons.find(item => item.key === 'nsga3')?.iterationHistory || []
})

const nsga2History = computed(() => {
  return store.comparisons.find(item => item.key === 'nsga2')?.iterationHistory || []
})

// 准备 Pareto 前沿散点图数据
const paretoChartData = computed(() => {
  if (!store.comparisons?.length) return null

  const datasets = store.comparisons.map((algo, index) => {
    const colors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399']
    const color = colors[index % colors.length]

    return {
      label: algo.label,
      data: (algo.paretoFront || []).map(point => ({
        x: point.system_cost,
        y: point.user_satisfaction
      })),
      backgroundColor: color,
      borderColor: color,
      pointRadius: 6,
      pointHoverRadius: 8
    }
  }).filter(dataset => dataset.data.length > 0)

  return datasets.length > 0 ? { datasets } : null
})

// 准备 HV 柱状图数据
const hvChartData = computed(() => {
  if (!store.comparisons?.length) return null

  const labels = store.comparisons.map(algo => algo.label)
  const data = store.comparisons.map(algo => algo.metrics?.hv_mean || 0)

  return {
    labels,
    datasets: [{
      label: 'HV 平均值',
      data,
      backgroundColor: [
        '#409EFF',
        '#67C23A',
        '#E6A23C',
        '#F56C6C',
        '#909399'
      ],
      borderWidth: 0
    }]
  }
})

const goHome = () => {
  router.push({ name: 'Home' })
}

const loadComparisons = async () => {
  errorMessage.value = ''
  try {
    await store.fetchComparisons(limit.value, generations.value)
    if (!store.comparisons?.length) {
      errorMessage.value = '暂无算法对比数据'
    }
  } catch (error) {
    console.error('获取算法对比数据失败:', error)
    errorMessage.value = error?.response?.data?.detail || error?.message || '获取算法对比数据失败'
    ElMessage.error(errorMessage.value)
  }
}

onMounted(() => {
  loadComparisons()
})
</script>

<style scoped>
.comparison-page {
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

.page-alert {
  margin-bottom: 20px;
}

.content-wrapper {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.control-card,
.metrics-card,
.chart-card,
.details-card {
  width: 100%;
}

.control-panel {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}

.control-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.control-label {
  color: #606266;
  font-size: 14px;
}

.card-header {
  font-weight: bold;
  color: #303133;
}

.metric-value {
  font-weight: 500;
  color: #409EFF;
}

.charts-row {
  margin-top: 20px;
}

.chart-container {
  height: 400px;
  position: relative;
}

.algorithm-detail {
  padding: 8px;
}

.algorithm-detail p {
  margin: 4px 0;
  font-size: 14px;
}

@media (max-width: 768px) {
  .comparison-page {
    padding: 16px;
  }

  .page-header,
  .control-panel {
    flex-direction: column;
    align-items: flex-start;
  }

  .chart-container {
    height: 300px;
  }
}
</style>