import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'

vi.mock('../api/recommendation', () => ({
  getRecommendations: vi.fn(),
  getStations: vi.fn(),
  getStation: vi.fn()
}))

import {
  CITY_OPTIONS,
  DEFAULT_QUERY,
  adaptRecommendationItem,
  adaptRecommendationResponse,
  adaptExperimentResponse
} from '../utils/contracts.js'
import { useRecommendationStore } from '../stores/recommendation.js'
import { getRecommendations, getStations } from '../api/recommendation.js'

// 模拟推荐数据
const mockRecommendationItem = {
  station_id: 'station_1',
  name: '测试充电站',
  latitude: 39.9042,
  longitude: 116.4074,
  distance_km: 2.5,
  system_cost: 35.5,
  user_satisfaction: 0.85,
  accessibility_rate: 0.95,
  queue_count: 3,
  available_piles: 5,
  total_piles: 8
}

const mockRecommendationResponse = {
  user_id: 'user_001',
  algorithm: 'nsga3',
  recommendations: [mockRecommendationItem]
}

describe('城市配置契约', () => {
  it('应该提供四个静态城市选项及其坐标配置', () => {
    expect(CITY_OPTIONS).toEqual([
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
    ])
  })

  it('应该让默认查询使用北京城市配置的起终点坐标', () => {
    const beijing = CITY_OPTIONS.find((city) => city.value === 'beijing')

    expect(DEFAULT_QUERY.origin_latitude).toBe(beijing.center[0])
    expect(DEFAULT_QUERY.origin_longitude).toBe(beijing.center[1])
    expect(DEFAULT_QUERY.destination_latitude).toBe(beijing.defaultDestination[0])
    expect(DEFAULT_QUERY.destination_longitude).toBe(beijing.defaultDestination[1])
  })
})

describe('推荐仓库城市切换', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('应该在切换城市时重置查询坐标、清空旧结果并加载该城市站点', async () => {
    getStations.mockResolvedValue([])

    const store = useRecommendationStore()
    store.result = {
      userId: 'old-user',
      algorithm: 'nsga3',
      query: { ...DEFAULT_QUERY },
      items: [{ stationId: 'legacy-station', latitude: 1, longitude: 2, name: '旧站点', rank: 1 }]
    }
    store.selectedStationId = 'legacy-station'
    store.selectedStationDetail = { id: 'legacy-station' }

    await store.changeCity('shanghai')

    expect(store.selectedCity).toBe('shanghai')
    expect(store.query.origin_latitude).toBe(31.2304)
    expect(store.query.origin_longitude).toBe(121.4737)
    expect(store.query.destination_latitude).toBe(31.2204)
    expect(store.query.destination_longitude).toBe(121.4837)
    expect(store.result.items).toEqual([])
    expect(store.recommendations).toEqual([])
    expect(store.mapMarkers).toEqual([])
    expect(store.selectedStationId).toBe(null)
    expect(store.selectedStationDetail).toBe(null)
    expect(getRecommendations).not.toHaveBeenCalled()
    expect(getStations).toHaveBeenCalledWith(200, 'shanghai')
  })
})

describe('数据适配器 - adaptRecommendationItem', () => {
  it('应该正确适配推荐项目', () => {
    const result = adaptRecommendationItem(mockRecommendationItem, 0)

    expect(result).toEqual({
      rank: 1,
      stationId: 'station_1',
      name: '测试充电站',
      location: [39.9042, 116.4074],
      latitude: 39.9042,
      longitude: 116.4074,
      distanceKm: 2.5,
      systemCost: 35.5,
      userSatisfaction: 0.85,
      accessibilityRate: 0.95,
      queueCount: 3,
      availablePiles: 5,
      totalPiles: 8,
      score: 85.0
    })
  })

  it('应该处理缺失字段并设置默认值', () => {
    const partialItem = {
      station_id: 'station_2',
      name: '部分充电站'
    }
    const result = adaptRecommendationItem(partialItem, 1)

    expect(result).toEqual({
      rank: 2,
      stationId: 'station_2',
      name: '部分充电站',
      location: [undefined, undefined],
      latitude: undefined,
      longitude: undefined,
      distanceKm: 0,
      systemCost: 0,
      userSatisfaction: 0,
      accessibilityRate: 0,
      queueCount: 0,
      availablePiles: 0,
      totalPiles: 0,
      score: 0.0
    })
  })
})

describe('数据适配器 - adaptRecommendationResponse', () => {
  it('应该正确适配推荐响应', () => {
    const query = { algorithm: 'nsga3' }
    const result = adaptRecommendationResponse(mockRecommendationResponse, query)

    expect(result).toEqual({
      userId: 'user_001',
      algorithm: 'nsga3',
      query,
      items: [{
        rank: 1,
        stationId: 'station_1',
        name: '测试充电站',
        location: [39.9042, 116.4074],
        latitude: 39.9042,
        longitude: 116.4074,
        distanceKm: 2.5,
        systemCost: 35.5,
        userSatisfaction: 0.85,
        accessibilityRate: 0.95,
        queueCount: 3,
        availablePiles: 5,
        totalPiles: 8,
        score: 85.0
      }]
    })
  })

  it('应该处理空推荐列表', () => {
    const response = {
      user_id: 'user_001',
      algorithm: 'nsga3',
      recommendations: []
    }
    const result = adaptRecommendationResponse(response, { algorithm: 'nsga3' })
    expect(result.items).toEqual([])
  })
})

describe('数据适配器 - adaptExperimentResponse', () => {
  it('应该正确适配实验响应', () => {
    const result = adaptExperimentResponse({
      algorithms: {
        nsga3: {
          metrics: {
            hv_mean: 0.8123,
            avg_cost: 35.5,
            avg_satisfaction: 0.85,
            avg_accessibility: 0.95
          },
          pareto_front: [
            { system_cost: 35.5, user_satisfaction: 0.85, accessibility_rate: 0.95 }
          ],
          iteration_history: [
            {
              generation: 1,
              hypervolume: 0.75,
              pareto_front: [
                { system_cost: 36.1, user_satisfaction: 0.82, accessibility_rate: 0.93 }
              ]
            }
          ],
          solutions: [{ id: 'sol1' }]
        },
        nearest: {}
      }
    })

    expect(result).toEqual([
      {
        key: 'nsga3',
        label: 'NSGA-III',
        metrics: {
          hv_mean: 0.8123,
          avg_cost: 35.5,
          avg_satisfaction: 0.85,
          avg_accessibility: 0.95
        },
        paretoFront: [
          { system_cost: 35.5, user_satisfaction: 0.85, accessibility_rate: 0.95 }
        ],
        iterationHistory: [
          {
            generation: 1,
            hypervolume: 0.75,
            paretoFront: [
              { system_cost: 36.1, user_satisfaction: 0.82, accessibility_rate: 0.93 }
            ]
          }
        ],
        recommendations: [{ id: 'sol1' }]
      },
      {
        key: 'nearest',
        label: '最近优先',
        metrics: {},
        paretoFront: [],
        iterationHistory: [],
        recommendations: []
      }
    ])
  })
})
