<template>
  <div class="convergence-chart">
    <MetricsChart
      v-if="chartData"
      type="line"
      :data="chartData"
      title="收敛曲线 (Hypervolume)"
      :options="chartOptions"
    />
    <el-empty v-else description="暂无收敛历史数据" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import MetricsChart from './MetricsChart.vue'

const props = defineProps({
  nsga3History: {
    type: Array,
    default: () => []
  },
  nsga2History: {
    type: Array,
    default: () => []
  }
})

const chartData = computed(() => {
  const hasNsga3 = Array.isArray(props.nsga3History) && props.nsga3History.length > 0
  const hasNsga2 = Array.isArray(props.nsga2History) && props.nsga2History.length > 0

  if (!hasNsga3 && !hasNsga2) return null

  const datasets = []

  if (hasNsga3) {
    datasets.push({
      label: 'NSGA-III',
      data: props.nsga3History.map(entry => ({
        x: entry.generation,
        y: entry.hypervolume
      })),
      borderColor: '#409EFF',
      backgroundColor: 'rgba(64, 158, 255, 0.1)',
      borderWidth: 2,
      pointRadius: 4,
      pointHoverRadius: 6,
      fill: false,
      tension: 0.3
    })
  }

  if (hasNsga2) {
    datasets.push({
      label: 'NSGA-II',
      data: props.nsga2History.map(entry => ({
        x: entry.generation,
        y: entry.hypervolume
      })),
      borderColor: '#67C23A',
      backgroundColor: 'rgba(103, 194, 58, 0.1)',
      borderWidth: 2,
      pointRadius: 4,
      pointHoverRadius: 6,
      fill: false,
      tension: 0.3
    })
  }

  return { datasets }
})

const chartOptions = computed(() => ({
  scales: {
    x: {
      type: 'linear',
      title: {
        display: true,
        text: '迭代代数 (Generation)'
      },
      grid: {
        color: '#f0f0f0'
      }
    },
    y: {
      title: {
        display: true,
        text: 'Hypervolume (HV)'
      },
      grid: {
        color: '#f0f0f0'
      }
    }
  }
}))
</script>

<style scoped>
.convergence-chart {
  position: relative;
  height: 100%;
  width: 100%;
  min-height: 300px;
}
</style>
