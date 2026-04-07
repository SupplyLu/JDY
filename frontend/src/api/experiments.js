import http from './http'

/**
 * 运行算法对比实验
 * @param {number} limit - 站点数量限制
 */
export const runExperiments = (limit = 50, generations = 5) => {
  return http.get('/experiments', {
    params: { limit, generations }
  })
}

/**
 * 启动异步实验任务
 * @param {Object} config - 实验配置
 */
export const startExperiment = (config) => {
  return http.post('/experiments/run', config)
}

/**
 * 获取实验状态
 * @param {string} taskId - 任务ID
 */
export const getExperimentStatus = (taskId) => {
  return http.get(`/experiments/status/${taskId}`)
}

/**
 * 提交用户反馈
 * @param {Object} feedback - 反馈载荷 (FeedbackRequest)
 */
export const submitFeedback = (feedback) => {
  return http.post('/feedback', feedback)
}
