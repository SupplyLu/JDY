import http from './http'

/**
 * 获取充电站推荐结果
 * @param {Object} data - 推荐请求参数 (RecommendationRequest)
 * @param {string} algorithm - 算法名称 (nsga3, nsga2, nearest, cheapest, weighted)
 */
export const getRecommendations = (data, algorithm = 'nsga3') => {
  return http.post(`/recommend?algorithm=${algorithm}`, data)
}

/**
 * 获取所有站点
 * @param {number} limit - 限制数量
 * @param {string} city - 城市筛选（可选）
 */
export const getStations = (limit = 50, city = null) => {
  const params = new URLSearchParams({ limit: limit.toString() })
  if (city) {
    params.append('city', city)
  }
  return http.get(`/stations?${params.toString()}`)
}

/**
 * 获取单个站点详情
 * @param {string} id - 站点ID
 */
export const getStation = (id) => {
  return http.get(`/stations/${id}`)
}
