import axios from 'axios'
import { ElMessage } from 'element-plus'

const http = axios.create({
  baseURL: '/api/v1',
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 响应拦截器
http.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    const detail = error.response?.data?.detail || error.message || '网络请求错误'
    ElMessage.error(detail)
    console.error('[API Error]:', error)
    return Promise.reject(error)
  }
)

export default http