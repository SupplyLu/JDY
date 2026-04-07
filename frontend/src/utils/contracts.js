export const CITY_OPTIONS = [
  {
    label: '北京',
    value: 'beijing',
    center: [39.9042, 116.4074],
    defaultDestination: [39.9142, 116.4174]
  },
  {
    label: '上海',
    value: 'shanghai',
    center: [31.2304, 121.4737],
    defaultDestination: [31.2204, 121.4837]
  },
  {
    label: '广州',
    value: 'guangzhou',
    center: [23.1291, 113.2644],
    defaultDestination: [23.1191, 113.2744]
  },
  {
    label: '深圳',
    value: 'shenzhen',
    center: [22.5431, 114.0579],
    defaultDestination: [22.5531, 114.0679]
  }
]

// Default city is Beijing
const DEFAULT_CITY = 'beijing'
const defaultCityConfig = CITY_OPTIONS.find((c) => c.value === DEFAULT_CITY)

export const DEFAULT_QUERY = {
  origin_latitude: defaultCityConfig.center[0],
  origin_longitude: defaultCityConfig.center[1],
  destination_latitude: defaultCityConfig.defaultDestination[0],
  destination_longitude: defaultCityConfig.defaultDestination[1],
  battery_level: 35,
  battery_capacity: 60,
  expected_charge_ratio: 0.5,
  time_preference: 'peak',
  price_sensitivity: 0.5,
  algorithm: 'nsga3'
}

export const ALGORITHM_OPTIONS = [
  { label: 'NSGA-III', value: 'nsga3' },
  { label: 'NSGA-II', value: 'nsga2' },
  { label: '最近优先', value: 'nearest' },
  { label: '最低价优先', value: 'cheapest' },
  { label: '加权评分', value: 'weighted' }
]

export function adaptRecommendationItem(item, index = 0) {
  return {
    rank: index + 1,
    stationId: item.station_id,
    name: item.name,
    location: [item.latitude, item.longitude],
    latitude: item.latitude,
    longitude: item.longitude,
    distanceKm: Number(item.distance_km ?? 0),
    systemCost: Number(item.system_cost ?? 0),
    userSatisfaction: Number(item.user_satisfaction ?? 0),
    accessibilityRate: Number(item.accessibility_rate ?? 0),
    queueCount: Number(item.queue_count ?? 0),
    availablePiles: Number(item.available_piles ?? 0),
    totalPiles: Number(item.total_piles ?? 0),
    score: Number(((item.user_satisfaction ?? 0) * 100).toFixed(1))
  }
}

export function adaptRecommendationResponse(response, query) {
  return {
    userId: response.user_id,
    algorithm: response.algorithm,
    query,
    items: (response.recommendations || []).map((item, index) => adaptRecommendationItem(item, index))
  }
}

export function adaptExperimentResponse(response) {
  const algorithms = response.algorithms || {}
  const labelMap = Object.fromEntries(ALGORITHM_OPTIONS.map((option) => [option.value, option.label]))

  return Object.entries(algorithms).map(([key, value]) => ({
    key,
    label: labelMap[key] || key,
    metrics: value.metrics || {},
    paretoFront: value.pareto_front || [],
    iterationHistory: (value.iteration_history || []).map((entry) => ({
      generation: Number(entry.generation ?? 0),
      hypervolume: Number(entry.hypervolume ?? 0),
      paretoFront: entry.pareto_front || []
    })),
    recommendations: value.recommendations || value.solutions || []
  }))
}
