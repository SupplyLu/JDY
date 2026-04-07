<template>
  <div class="home-page">
    <el-container class="home-container">
      <el-header class="home-header" height="60px">
        <div class="header-content">
          <h1 class="header-title">
            <el-icon><Location /></el-icon>
            智能充电站推荐系统
          </h1>
          <div class="header-actions">
            <el-select v-model="store.selectedCity" @change="handleCityChange" style="width: 120px; margin-right: 10px;">
              <el-option
                v-for="city in CITY_OPTIONS"
                :key="city.value"
                :label="city.label"
                :value="city.value"
              />
            </el-select>
            <el-button type="primary" text @click="router.push('/comparison')">
              <el-icon><DataAnalysis /></el-icon>
              算法对比
            </el-button>
            <el-button type="primary" text @click="router.push('/experiments')">
              <el-icon><Setting /></el-icon>
              实验管理
            </el-button>
          </div>
        </div>
      </el-header>

      <el-main class="home-main">
        <div class="mobile-city-switch">
          <span class="mobile-city-switch__label">当前城市</span>
          <el-select v-model="store.selectedCity" @change="handleCityChange" class="mobile-city-switch__select">
            <el-option
              v-for="city in CITY_OPTIONS"
              :key="city.value"
              :label="city.label"
              :value="city.value"
            />
          </el-select>
        </div>
        <el-row :gutter="20" class="main-row">
          <!-- 左侧：查询表单 -->
          <el-col :xs="24" :sm="24" :md="6" :lg="6" class="col-form">
            <div class="panel-header">
              <el-icon><Search /></el-icon>
              <span>查询条件</span>
            </div>
            <QueryForm
              :loading="store.loading"
              :initial-values="store.query"
              @submit="handleFormSubmit"
            />
          </el-col>

          <!-- 中间：地图 -->
          <el-col :xs="24" :sm="24" :md="12" :lg="12" class="col-map">
            <div class="panel-header">
              <el-icon><MapLocation /></el-icon>
              <span>地图视图</span>
              <el-tag v-if="store.mapMarkers.length > 0" size="small" type="success">
                {{ store.mapMarkers.length }} 个站点
              </el-tag>
            </div>
            <div class="map-wrapper">
              <MapView :markers="store.mapMarkers" :center="store.mapCenter" />
              <div v-if="store.loading" class="map-loading">
                <div class="loading-content">
                  <el-icon class="is-loading"><Loading /></el-icon>
                  <span>加载推荐结果...</span>
                </div>
              </div>
            </div>
          </el-col>

          <!-- 右侧：推荐列表 -->
          <el-col :xs="24" :sm="24" :md="6" :lg="6" class="col-list">
            <div class="panel-header">
              <el-icon><List /></el-icon>
              <span>推荐结果</span>
            </div>
            <RecommendationList
              :recommendations="store.recommendations"
              :selected-id="store.selectedStationId"
              :algorithm="store.algorithm"
              @select="handleStationSelect"
            />
          </el-col>
        </el-row>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useRecommendationStore } from '../stores/recommendation'
import { CITY_OPTIONS } from '../utils/contracts'
import QueryForm from '../components/QueryForm.vue'
import MapView from '../components/MapView.vue'
import RecommendationList from '../components/RecommendationList.vue'
import { Location, DataAnalysis, Setting, Search, MapLocation, List, Loading } from '@element-plus/icons-vue'

const store = useRecommendationStore()
const router = useRouter()

const handleCityChange = async (cityValue) => {
  try {
    await store.changeCity(cityValue)
  } catch (error) {
    console.error('切换城市失败:', error)
  }
}

const handleFormSubmit = async (formData) => {
  try {
    await store.fetchRecommendations(formData)
  } catch (error) {
    console.error('获取推荐失败:', error)
  }
}

const handleStationSelect = (stationId) => {
  store.selectStation(stationId)
}

// 页面加载时自动获取一次推荐
onMounted(() => {
  if (store.recommendations.length === 0) {
    store.fetchRecommendations()
  }
})
</script>

<style scoped>
.home-page {
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

.home-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.home-header {
  background-color: #fff;
  border-bottom: 1px solid #e9ecef;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
  z-index: 10;
}

.header-content {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
}

.header-title {
  margin: 0;
  font-size: 20px;
  color: #303133;
  display: flex;
  align-items: center;
  gap: 8px;
}

.header-actions {
  display: flex;
  gap: 10px;
  align-items: center;
}

.mobile-city-switch {
  display: none;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
  padding: 12px;
  border-radius: 8px;
  background-color: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.mobile-city-switch__label {
  font-size: 14px;
  font-weight: 600;
  color: #606266;
}

.mobile-city-switch__select {
  flex: 1;
}

.home-main {
  flex: 1;
  padding: 20px;
  background-color: #f5f7fa;
  overflow: hidden;
}

.main-row {
  height: 100%;
  margin: 0 !important;
}

.col-form,
.col-map,
.col-list {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.panel-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  padding: 0 5px;
  font-weight: bold;
  color: #303133;
  font-size: 14px;
}

.map-wrapper {
  flex: 1;
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.map-loading {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

/* 响应式布局调整 */
@media (max-width: 992px) {
  .home-main {
    padding: 10px;
    overflow-y: auto;
  }

  .main-row {
    flex-direction: column;
  }

  .col-form,
  .col-map,
  .col-list {
    height: auto;
    min-height: 400px;
    margin-bottom: 20px;
  }

  .col-form {
    order: 1;
  }

  .col-map {
    order: 2;
    min-height: 500px;
  }

  .col-list {
    order: 3;
  }
}

@media (max-width: 768px) {
  .header-title {
    font-size: 16px;
  }

  .header-actions {
    display: none;
  }

  .mobile-city-switch {
    display: flex;
  }

  .col-map {
    min-height: 400px;
  }
}
</style>
