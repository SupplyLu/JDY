<template>
  <div class="recommendation-page">
    <div class="page-header">
      <div>
        <h1>推荐详情</h1>
        <p>查看推荐站点详细指标并提交使用反馈</p>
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

    <el-row :gutter="20" class="content-row">
      <el-col :xs="24" :md="14" :lg="16">
        <StationDetail
          :detail="store.selectedStationDetail"
          :recommendation="store.selectedRecommendation"
          :loading="store.stationLoading"
        />
      </el-col>
      <el-col :xs="24" :md="10" :lg="8">
        <FeedbackForm
          :station-id="stationId"
          @submitted="handleFeedbackSubmitted"
        />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import StationDetail from '../components/StationDetail.vue'
import FeedbackForm from '../components/FeedbackForm.vue'
import { useRecommendationStore } from '../stores/recommendation'

const route = useRoute()
const router = useRouter()
const store = useRecommendationStore()
const errorMessage = ref('')

const stationId = computed(() => route.params.id?.toString() || '')

const loadStationDetail = async (id) => {
  if (!id) {
    errorMessage.value = '缺少推荐站点 ID'
    return
  }

  errorMessage.value = ''
  try {
    await store.fetchStationDetail(id)
  } catch (error) {
    store.selectedStationDetail = null
    errorMessage.value = error?.response?.data?.detail || error?.message || '加载站点详情失败'
  }
}

const goHome = () => {
  router.push({ name: 'Home' })
}

const handleFeedbackSubmitted = () => {
  ElMessage.success('感谢您的反馈')
}

onMounted(() => {
  loadStationDetail(stationId.value)
})

watch(stationId, (newId, oldId) => {
  if (newId && newId !== oldId) {
    loadStationDetail(newId)
  }
})
</script>

<style scoped>
.recommendation-page {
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

.content-row {
  align-items: stretch;
}

.content-row :deep(.el-col) {
  margin-bottom: 20px;
}

@media (max-width: 768px) {
  .recommendation-page {
    padding: 16px;
  }

  .page-header {
    flex-direction: column;
    align-items: flex-start;
  }
}
</style>
