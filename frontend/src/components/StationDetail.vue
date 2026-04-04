<template>
  <el-card v-loading="loading" class="station-detail-card" shadow="hover">
    <template #header>
      <div class="card-header">
        <div>
          <h2>{{ displayName }}</h2>
          <p class="subtitle">站点详细信息与推荐指标</p>
        </div>
        <el-tag v-if="displayRank" type="success">推荐第 {{ displayRank }} 名</el-tag>
      </div>
    </template>

    <el-empty v-if="!hasData && !loading" description="暂无站点详情数据" />

    <div v-else class="detail-content">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="站点名称">
          {{ displayName }}
        </el-descriptions-item>
        <el-descriptions-item label="位置">
          {{ displayAddress }}
        </el-descriptions-item>
        <el-descriptions-item label="经纬度">
          {{ displayLatitude }}, {{ displayLongitude }}
        </el-descriptions-item>
        <el-descriptions-item label="价格">
          {{ displayPrice }}
        </el-descriptions-item>
        <el-descriptions-item label="排队情况">
          {{ displayQueue }}
        </el-descriptions-item>
        <el-descriptions-item label="可用桩数">
          {{ displayAvailablePiles }} / {{ displayTotalPiles }}
        </el-descriptions-item>
        <el-descriptions-item label="距离">
          {{ displayDistance }}
        </el-descriptions-item>
        <el-descriptions-item label="系统成本">
          {{ displaySystemCost }}
        </el-descriptions-item>
        <el-descriptions-item label="用户满意度">
          {{ displaySatisfaction }}
        </el-descriptions-item>
        <el-descriptions-item label="可达率">
          {{ displayAccessibility }}
        </el-descriptions-item>
      </el-descriptions>
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  detail: {
    type: Object,
    default: null
  },
  recommendation: {
    type: Object,
    default: null
  },
  loading: {
    type: Boolean,
    default: false
  }
})

const mergedData = computed(() => ({
  ...(props.recommendation || {}),
  ...(props.detail || {})
}))

const hasData = computed(() => Boolean(props.detail || props.recommendation))
const displayName = computed(() => mergedData.value.name || '未命名站点')
const displayRank = computed(() => props.recommendation?.rank || null)
const displayAddress = computed(() => mergedData.value.address || mergedData.value.location_text || '暂无位置信息')
const displayLatitude = computed(() => mergedData.value.latitude ?? '--')
const displayLongitude = computed(() => mergedData.value.longitude ?? '--')
const displayPrice = computed(() => {
  const price = mergedData.value.price ?? mergedData.value.systemCost
  return price != null ? `¥${Number(price).toFixed(2)}` : '--'
})
const displayQueue = computed(() => `${mergedData.value.queue_count ?? mergedData.value.queueCount ?? 0} 人`)
const displayAvailablePiles = computed(() => mergedData.value.available_piles ?? mergedData.value.availablePiles ?? 0)
const displayTotalPiles = computed(() => mergedData.value.total_piles ?? mergedData.value.totalPiles ?? 0)
const displayDistance = computed(() => {
  const distance = mergedData.value.distance_km ?? mergedData.value.distanceKm
  return distance != null ? `${Number(distance).toFixed(2)} km` : '--'
})
const displaySystemCost = computed(() => {
  const cost = mergedData.value.system_cost ?? mergedData.value.systemCost
  return cost != null ? `¥${Number(cost).toFixed(2)}` : '--'
})
const displaySatisfaction = computed(() => {
  const satisfaction = mergedData.value.user_satisfaction ?? mergedData.value.userSatisfaction
  if (satisfaction == null) return '--'
  return `${(Number(satisfaction) * 100).toFixed(1)}%`
})
const displayAccessibility = computed(() => {
  const accessibility = mergedData.value.accessibility_rate ?? mergedData.value.accessibilityRate
  if (accessibility == null) return '--'
  return `${(Number(accessibility) * 100).toFixed(1)}%`
})
</script>

<style scoped>
.station-detail-card {
  width: 100%;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.card-header h2 {
  margin: 0;
  font-size: 22px;
  color: #303133;
}

.subtitle {
  margin-top: 6px;
  color: #909399;
  font-size: 14px;
}

.detail-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
</style>
