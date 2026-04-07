<template>
  <el-form
    ref="formRef"
    :model="form"
    :rules="rules"
    label-width="120px"
    class="query-form"
    label-position="top"
  >
    <el-row :gutter="20">
      <el-col :span="24">
        <el-form-item label="起点地址搜索">
          <el-input v-model="searchOrigin" placeholder="输入起点地址，如北京南站">
            <template #append>
              <el-button :loading="geocodingOrigin" @click="handleSearchOrigin">
                <el-icon><Search /></el-icon>
              </el-button>
            </template>
          </el-input>
        </el-form-item>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="24">
        <el-form-item label="终点地址搜索">
          <el-input v-model="searchDestination" placeholder="输入终点地址，如北京西站">
            <template #append>
              <el-button :loading="geocodingDestination" @click="handleSearchDestination">
                <el-icon><Search /></el-icon>
              </el-button>
            </template>
          </el-input>
        </el-form-item>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-form-item label="起点纬度" prop="origin_latitude">
          <el-input-number v-model="form.origin_latitude" :precision="4" :step="0.0001" style="width: 100%" />
        </el-form-item>
      </el-col>
      <el-col :span="12">
        <el-form-item label="起点经度" prop="origin_longitude">
          <el-input-number v-model="form.origin_longitude" :precision="4" :step="0.0001" style="width: 100%" />
        </el-form-item>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-form-item label="终点纬度" prop="destination_latitude">
          <el-input-number v-model="form.destination_latitude" :precision="4" :step="0.0001" style="width: 100%" />
        </el-form-item>
      </el-col>
      <el-col :span="12">
        <el-form-item label="终点经度" prop="destination_longitude">
          <el-input-number v-model="form.destination_longitude" :precision="4" :step="0.0001" style="width: 100%" />
        </el-form-item>
      </el-col>
    </el-row>

    <el-row :gutter="20">
      <el-col :span="12">
        <el-form-item label="当前电量 (%)" prop="battery_level">
          <el-input-number v-model="form.battery_level" :min="0" :max="100" style="width: 100%" />
        </el-form-item>
      </el-col>
      <el-col :span="12">
        <el-form-item label="电池容量 (kWh)" prop="battery_capacity">
          <el-input-number v-model="form.battery_capacity" :min="1" style="width: 100%" />
        </el-form-item>
      </el-col>
    </el-row>

    <el-form-item label="期望充电比例" prop="expected_charge_ratio">
      <el-slider v-model="form.expected_charge_ratio" :min="0" :max="1" :step="0.1" show-input />
    </el-form-item>

    <el-form-item label="时间偏好" prop="time_preference">
      <el-select v-model="form.time_preference" placeholder="选择时间段" style="width: 100%">
        <el-option label="高峰时段" value="peak" />
        <el-option label="平时段" value="flat" />
        <el-option label="低谷时段" value="valley" />
      </el-select>
    </el-form-item>

    <el-form-item label="价格敏感度" prop="price_sensitivity">
      <el-slider v-model="form.price_sensitivity" :min="0" :max="1" :step="0.1" show-input />
    </el-form-item>

    <el-form-item label="推荐算法" prop="algorithm">
      <el-select v-model="form.algorithm" placeholder="选择推荐算法" style="width: 100%">
        <el-option
          v-for="opt in ALGORITHM_OPTIONS"
          :key="opt.value"
          :label="opt.label"
          :value="opt.value"
        />
      </el-select>
    </el-form-item>

    <el-form-item>
      <el-button type="primary" :loading="loading" @click="submitForm" style="width: 100%">
        获取推荐
      </el-button>
    </el-form-item>
  </el-form>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { ALGORITHM_OPTIONS, DEFAULT_QUERY } from '../utils/contracts'
import { geocode } from '../api/amap'
import { Search } from '@element-plus/icons-vue'

const props = defineProps({
  loading: Boolean,
  initialValues: {
    type: Object,
    default: () => ({ ...DEFAULT_QUERY })
  }
})

const emit = defineEmits(['submit'])
const formRef = ref(null)
const form = reactive({ ...props.initialValues })

// 地址搜索状态
const searchOrigin = ref('')
const searchDestination = ref('')
const geocodingOrigin = ref(false)
const geocodingDestination = ref(false)

// 监听 initialValues 变化（例如城市切换后）
watch(() => props.initialValues, (newValues) => {
  if (newValues) {
    Object.assign(form, newValues)
  }
}, { deep: true })

const handleSearchOrigin = async () => {
  if (!searchOrigin.value.trim()) return
  geocodingOrigin.value = true
  const result = await geocode(searchOrigin.value.trim())
  geocodingOrigin.value = false
  if (result) {
    form.origin_longitude = result.longitude
    form.origin_latitude = result.latitude
  }
}

const handleSearchDestination = async () => {
  if (!searchDestination.value.trim()) return
  geocodingDestination.value = true
  const result = await geocode(searchDestination.value.trim())
  geocodingDestination.value = false
  if (result) {
    form.destination_longitude = result.longitude
    form.destination_latitude = result.latitude
  }
}

const rules = {
  origin_latitude: [{ required: true, message: '请输入起点纬度', trigger: 'blur' }],
  origin_longitude: [{ required: true, message: '请输入起点经度', trigger: 'blur' }],
  destination_latitude: [{ required: true, message: '请输入终点纬度', trigger: 'blur' }],
  destination_longitude: [{ required: true, message: '请输入终点经度', trigger: 'blur' }],
  battery_level: [{ required: true, message: '请输入当前电量', trigger: 'blur' }],
  battery_capacity: [{ required: true, message: '请输入电池容量', trigger: 'blur' }],
  expected_charge_ratio: [{ required: true, message: '请设置期望充电比例', trigger: 'change' }],
  time_preference: [{ required: true, message: '请选择时间偏好', trigger: 'change' }],
  price_sensitivity: [{ required: true, message: '请设置价格敏感度', trigger: 'change' }],
  algorithm: [{ required: true, message: '请选择推荐算法', trigger: 'change' }]
}

const submitForm = async () => {
  if (!formRef.value) return
  await formRef.value.validate((valid) => {
    if (valid) {
      emit('submit', { ...form })
    }
  })
}
</script>

<style scoped>
.query-form {
  padding: 10px;
  background-color: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.el-form-item {
  margin-bottom: 18px;
}
</style>
