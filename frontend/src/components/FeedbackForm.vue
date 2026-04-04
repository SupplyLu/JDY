<template>
  <el-card class="feedback-card" shadow="hover">
    <template #header>
      <div class="card-header">
        <h3>提交反馈</h3>
        <p>请对当前推荐站点进行评价</p>
      </div>
    </template>

    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-position="top"
      @submit.prevent
    >
      <el-form-item label="评分" prop="rating">
        <el-rate v-model="form.rating" :max="5" show-score />
      </el-form-item>

      <el-form-item label="备注">
        <el-input
          v-model="form.comment"
          type="textarea"
          :rows="5"
          maxlength="300"
          show-word-limit
          placeholder="请输入您的使用体验、站点情况或其他建议"
        />
      </el-form-item>

      <div class="actions">
        <el-button :disabled="submitting" @click="handleReset">重置</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">
          提交反馈
        </el-button>
      </div>
    </el-form>
  </el-card>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { submitFeedback } from '../api/experiments'

const props = defineProps({
  stationId: {
    type: [String, Number],
    default: ''
  }
})

const emit = defineEmits(['submitted'])

const formRef = ref(null)
const submitting = ref(false)
const initialState = () => ({
  rating: 0,
  comment: ''
})

const form = reactive(initialState())

const rules = {
  rating: [
    {
      required: true,
      validator: (_, value, callback) => {
        if (!value) {
          callback(new Error('请先选择评分'))
          return
        }
        callback()
      },
      trigger: 'change'
    }
  ]
}

const resetFormState = () => {
  Object.assign(form, initialState())
  formRef.value?.clearValidate()
}

const handleReset = () => {
  formRef.value?.resetFields()
  resetFormState()
}

const handleSubmit = async () => {
  if (!props.stationId) {
    ElMessage.warning('当前站点信息缺失，无法提交反馈')
    return
  }

  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    const payload = {
      station_id: props.stationId,
      rating: form.rating,
      comment: form.comment
    }
    const response = await submitFeedback(payload)
    ElMessage.success('反馈提交成功')
    emit('submitted', response)
    handleReset()
  } finally {
    submitting.value = false
  }
}
</script>

<style scoped>
.feedback-card {
  width: 100%;
}

.card-header h3 {
  margin: 0;
  font-size: 20px;
  color: #303133;
}

.card-header p {
  margin-top: 6px;
  color: #909399;
  font-size: 14px;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style>
