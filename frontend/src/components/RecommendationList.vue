<template>
  <div class="recommendation-list">
    <div v-if="recommendations.length === 0" class="empty-state">
      <el-empty description="暂无推荐结果" :image-size="120">
        <template #description>
          <p class="empty-text">暂无推荐结果</p>
          <p class="empty-hint">请填写左侧查询表单获取充电站推荐</p>
        </template>
      </el-empty>
    </div>

    <div v-else class="list-container">
      <div class="list-header">
        <span class="list-title">推荐站点 ({{ recommendations.length }})</span>
        <el-tag size="small" type="info">{{ algorithmLabel }}</el-tag>
      </div>

      <div class="recommendation-items">
        <div
          v-for="item in recommendations"
          :key="item.stationId"
          class="recommendation-card"
          :class="{ 'is-selected': selectedId === item.stationId }"
          @click="selectItem(item)"
        >
          <div class="card-header">
            <div class="rank-badge" :class="`rank-${item.rank}`">{{ item.rank }}</div>
            <div class="station-name">{{ item.name }}</div>
            <el-tag size="small" :type="getScoreType(item.score)">{{ item.score }}分</el-tag>
          </div>

          <div class="card-body">
            <div class="metric-row">
              <span class="metric-label">距离:</span>
              <span class="metric-value">{{ item.distanceKm.toFixed(1) }} km</span>
            </div>

            <div class="metric-row">
              <span class="metric-label">成本:</span>
              <span class="metric-value">¥{{ item.systemCost.toFixed(1) }}</span>
            </div>

            <div class="metric-row">
              <span class="metric-label">满意度:</span>
              <span class="metric-value">{{ (item.userSatisfaction * 100).toFixed(0) }}%</span>
            </div>

            <div class="metric-row">
              <span class="metric-label">可达率:</span>
              <span class="metric-value">{{ (item.accessibilityRate * 100).toFixed(0) }}%</span>
            </div>

            <div class="metric-row">
              <span class="metric-label">可用桩:</span>
              <span class="metric-value" :class="getPileStatus(item)">
                {{ item.availablePiles }}/{{ item.totalPiles }}
              </span>
            </div>
          </div>

          <div class="card-footer">
            <el-button type="primary" size="small" @click.stop="viewDetails(item)">
              查看详情
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { ALGORITHM_OPTIONS } from '../utils/contracts'

const props = defineProps({
  recommendations: {
    type: Array,
    default: () => []
  },
  selectedId: {
    type: String,
    default: null
  },
  algorithm: {
    type: String,
    default: 'nsga3'
  }
})

const emit = defineEmits(['select'])
const router = useRouter()

const algorithmLabel = computed(() => {
  const option = ALGORITHM_OPTIONS.find(opt => opt.value === props.algorithm)
  return option?.label || props.algorithm
})

const getScoreType = (score) => {
  if (score >= 80) return 'success'
  if (score >= 60) return 'warning'
  return 'danger'
}

const getPileStatus = (item) => {
  if (item.availablePiles === 0) return 'text-danger'
  if (item.availablePiles < item.totalPiles * 0.3) return 'text-warning'
  return 'text-success'
}

const selectItem = (item) => {
  emit('select', item.stationId)
}

const viewDetails = (item) => {
  router.push(`/recommendation/${item.stationId}`)
}
</script>

<style scoped>
.recommendation-list {
  height: 100%;
  overflow-y: auto;
  padding: 10px;
  background-color: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.empty-state {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.empty-text {
  font-size: 16px;
  color: #606266;
  margin-bottom: 8px;
}

.empty-hint {
  font-size: 14px;
  color: #909399;
}

.list-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.list-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px;
  background-color: white;
  border-radius: 8px;
  margin-bottom: 10px;
  border: 1px solid #e9ecef;
}

.list-title {
  font-weight: bold;
  font-size: 16px;
  color: #303133;
}

.recommendation-items {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.recommendation-card {
  background-color: white;
  border-radius: 8px;
  padding: 12px;
  border: 2px solid transparent;
  cursor: pointer;
  transition: all 0.3s ease;
}

.recommendation-card:hover {
  border-color: #409eff;
  box-shadow: 0 2px 12px rgba(64, 158, 255, 0.2);
}

.recommendation-card.is-selected {
  border-color: #409eff;
  background-color: #f0f9ff;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}

.rank-badge {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  font-size: 12px;
  color: white;
  background-color: #909399;
  flex-shrink: 0;
}

.rank-1 {
  background-color: #f56c6c;
}

.rank-2 {
  background-color: #e6a23c;
}

.rank-3 {
  background-color: #67c23a;
}

.station-name {
  flex: 1;
  font-weight: bold;
  font-size: 14px;
  color: #303133;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.card-body {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin-bottom: 10px;
}

.metric-row {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
}

.metric-label {
  color: #909399;
}

.metric-value {
  color: #606266;
  font-weight: 500;
}

.text-success {
  color: #67c23a;
}

.text-warning {
  color: #e6a23c;
}

.text-danger {
  color: #f56c6c;
}

.card-footer {
  display: flex;
  justify-content: flex-end;
}
</style>
