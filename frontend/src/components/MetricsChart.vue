<template>
  <div class="metrics-chart">
    <canvas ref="chartRef"></canvas>
  </div>
</template>

<script setup>
import { onMounted, ref, watch, onBeforeUnmount } from 'vue'
import { Chart, registerables } from 'chart.js'

// 注册 Chart.js 组件
Chart.register(...registerables)

const props = defineProps({
  type: {
    type: String,
    required: true,
    validator: (value) => ['bar', 'scatter', 'line'].includes(value)
  },
  data: {
    type: Object,
    required: true
  },
  title: {
    type: String,
    default: ''
  },
  options: {
    type: Object,
    default: () => ({})
  }
})

const chartRef = ref(null)
let chartInstance = null

const initChart = () => {
  if (!chartRef.value) return

  if (chartInstance) {
    chartInstance.destroy()
  }

  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      title: {
        display: !!props.title,
        text: props.title,
        font: {
          size: 16,
          weight: 'bold'
        },
        padding: {
          bottom: 20
        }
      },
      legend: {
        display: true,
        position: 'top',
        labels: {
          usePointStyle: true,
          boxWidth: 8
        }
      },
      tooltip: {
        backgroundColor: 'rgba(255, 255, 255, 0.9)',
        titleColor: '#303133',
        bodyColor: '#606266',
        borderColor: '#e4e7ed',
        borderWidth: 1,
        padding: 10,
        displayColors: true
      }
    }
  }

  // 针对散点图（Pareto Front）的特殊配置
  if (props.type === 'scatter') {
    Object.assign(baseOptions, {
      scales: {
        x: {
          title: {
            display: true,
            text: '系统成本 (System Cost)'
          },
          grid: {
            color: '#f0f0f0'
          }
        },
        y: {
          title: {
            display: true,
            text: '用户满意度 (User Satisfaction)'
          },
          grid: {
            color: '#f0f0f0'
          },
          min: 0,
          max: 1
        }
      }
    })
  }

  const mergedOptions = {
    ...baseOptions,
    ...props.options,
    plugins: {
      ...baseOptions.plugins,
      ...(props.options.plugins || {})
    }
  }

  chartInstance = new Chart(chartRef.value, {
    type: props.type,
    data: props.data,
    options: mergedOptions
  })
}

onMounted(() => {
  initChart()
})

watch(() => props.data, () => {
  initChart()
}, { deep: true })

watch(() => props.type, () => {
  initChart()
})

onBeforeUnmount(() => {
  if (chartInstance) {
    chartInstance.destroy()
  }
})

// 暴露 chartInstance 以供外部使用（如导出图片）
defineExpose({
  chart: chartInstance
})
</script>

<style scoped>
.metrics-chart {
  position: relative;
  height: 100%;
  width: 100%;
  min-height: 300px;
}
</style>
