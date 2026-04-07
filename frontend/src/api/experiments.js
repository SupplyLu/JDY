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
 * 提交用户反馈
 * @param {Object} feedback - 反馈载荷 (FeedbackRequest)
 */
export const submitFeedback = (feedback) => {
  return http.post('/feedback', feedback)
}
