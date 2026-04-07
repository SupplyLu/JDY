<template>
  <div class="population-animation">
    <!-- Controls row -->
    <div class="animation-controls">
      <el-button
        :type="playing ? 'warning' : 'primary'"
        :icon="playing ? VideoPause : VideoPlay"
        circle
        @click="togglePlay"
      />
      <div class="slider-wrapper">
        <el-slider
          v-model="currentGeneration"
          :min="1"
          :max="maxGeneration"
          :step="1"
          :disabled="maxGeneration <= 1"
          show-tooltip
          @change="onSliderChange"
        />
      </div>
      <span class="generation-label">第 {{ currentGeneration }} / {{ maxGeneration }} 代</span>
    </div>

    <!-- Chart area -->
    <div class="chart-container">
      <MetricsChart
        v-if="currentFrameData"
        type="scatter"
        :data="currentFrameData"
        title="Pareto 前沿演化 (成本 vs 满意度)"
      />
      <el-empty v-else description="暂无 Pareto 前沿历史数据" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onBeforeUnmount, watch } from 'vue'
import { VideoPause, VideoPlay } from '@element-plus/icons-vue'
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

const currentGeneration = ref(1)
const playing = ref(false)
let timerId = null

const maxGeneration = computed(() => {
  const len3 = Array.isArray(props.nsga3History) ? props.nsga3History.length : 0
  const len2 = Array.isArray(props.nsga2History) ? props.nsga2History.length : 0
  return Math.max(len3, len2, 1)
})

// currentFrame selects paretoFront for the current generation index (1-based)
const currentFrame = computed(() => {
  const idx = currentGeneration.value - 1
  const nsga3Entry = Array.isArray(props.nsga3History) ? props.nsga3History[idx] : null
  const nsga2Entry = Array.isArray(props.nsga2History) ? props.nsga2History[idx] : null
  return {
    nsga3: nsga3Entry?.paretoFront || [],
    nsga2: nsga2Entry?.paretoFront || []
  }
})

const currentFrameData = computed(() => {
  const { nsga3, nsga2 } = currentFrame.value
  const datasets = []

  if (nsga3.length > 0) {
    datasets.push({
      label: 'NSGA-III',
      data: nsga3.map(p => ({ x: p.system_cost, y: p.user_satisfaction })),
      backgroundColor: '#409EFF',
      borderColor: '#409EFF',
      pointRadius: 6,
      pointHoverRadius: 8
    })
  }

  if (nsga2.length > 0) {
    datasets.push({
      label: 'NSGA-II',
      data: nsga2.map(p => ({ x: p.system_cost, y: p.user_satisfaction })),
      backgroundColor: '#67C23A',
      borderColor: '#67C23A',
      pointRadius: 6,
      pointHoverRadius: 8
    })
  }

  return datasets.length > 0 ? { datasets } : null
})

const stopTimer = () => {
  if (timerId !== null) {
    clearInterval(timerId)
    timerId = null
  }
}

const startTimer = () => {
  stopTimer()
  timerId = setInterval(() => {
    if (currentGeneration.value >= maxGeneration.value) {
      playing.value = false
      stopTimer()
    } else {
      currentGeneration.value += 1
    }
  }, 600)
}

const togglePlay = () => {
  if (playing.value) {
    playing.value = false
    stopTimer()
  } else {
    // Restart from beginning if at end
    if (currentGeneration.value >= maxGeneration.value) {
      currentGeneration.value = 1
    }
    playing.value = true
    startTimer()
  }
}

const onSliderChange = () => {
  // Stop playback when user drags the slider manually
  playing.value = false
  stopTimer()
}

watch(
  () => [props.nsga3History, props.nsga2History],
  () => {
    playing.value = false
    stopTimer()
    currentGeneration.value = 1
  },
  { deep: true }
)

onBeforeUnmount(() => {
  stopTimer()
})
</script>

<style scoped>
.population-animation {
  display: flex;
  flex-direction: column;
  gap: 16px;
  height: 100%;
}

.animation-controls {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 0 4px;
}

.slider-wrapper {
  flex: 1;
}

.generation-label {
  white-space: nowrap;
  font-size: 14px;
  color: #606266;
  min-width: 100px;
  text-align: right;
}

.chart-container {
  flex: 1;
  min-height: 320px;
  position: relative;
}
</style>
