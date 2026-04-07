import { describe, it, expect, vi } from 'vitest'
import { adaptRecommendationItem, adaptRecommendationResponse, adaptExperimentResponse } from '../utils/contracts.js'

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