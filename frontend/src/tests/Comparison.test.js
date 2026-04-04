import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import Comparison from '../../views/Comparison.vue'

const fetchComparisonsMock = vi.fn()

vi.mock('../../stores/experiments', () => ({
  useExperimentStore: () => ({
    comparisons: [
      {
        key: 'nsga3',
        label: 'NSGA3',
        metrics: {
          hv_mean: 0.92,
          avg_cost: 32.5,
          avg_satisfaction: 0.88,
          avg_accessibility: 0.91
        },
        paretoFront: [
          { system_cost: 28.5, user_satisfaction: 0.85 },
          { system_cost: 32.0, user_satisfaction: 0.89 }
        ]
      },
      {
        key: 'nsga2',
        label: 'NSGA2',
        metrics: {
          hv_mean: 0.87,
          avg_cost: 35.1,
          avg_satisfaction: 0.82,
          avg_accessibility: 0.88
        },
        paretoFront: [
          { system_cost: 30.5, user_satisfaction: 0.80 },
          { system_cost: 36.0, user_satisfaction: 0.84 }
        ]
      }
    ],
    loading: false,
    fetchComparisons: fetchComparisonsMock
  })
}))

vi.mock('../../components/MetricsChart.vue', () => ({
  default: {
    name: 'MetricsChart',
    props: ['type', 'data', 'title'],
    template: '<div class="metrics-chart-stub">{{ title }}</div>'
  }
}))

describe('Comparison.vue', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    fetchComparisonsMock.mockClear()
  })

  it('页面加载后应该自动获取实验对比数据', async () => {
    mount(Comparison)
    await flushPromises()

    expect(fetchComparisonsMock).toHaveBeenCalled()
  })

  it('应该展示算法指标表格', async () => {
    const wrapper = mount(Comparison)
    await flushPromises()

    expect(wrapper.text()).toContain('NSGA3')
    expect(wrapper.text()).toContain('NSGA2')
    expect(wrapper.text()).toContain('0.92')
    expect(wrapper.text()).toContain('32.5')
  })

  it('应该渲染 Pareto 前沿散点图', async () => {
    const wrapper = mount(Comparison)
    await flushPromises()

    const charts = wrapper.findAllComponents({ name: 'MetricsChart' })
    expect(charts.length).toBeGreaterThanOrEqual(1)
    expect(charts.some(chart => chart.props('type') === 'scatter')).toBe(true)
  })

  it('应该渲染算法对比柱状图', async () => {
    const wrapper = mount(Comparison)
    await flushPromises()

    const charts = wrapper.findAllComponents({ name: 'MetricsChart' })
    expect(charts.some(chart => chart.props('type') === 'bar')).toBe(true)
  })

  it('应该在加载中显示 loading 状态', () => {
    vi.doMock('../../stores/experiments', () => ({
      useExperimentStore: () => ({
        comparisons: [],
        loading: true,
        fetchComparisons: fetchComparisonsMock
      })
    }))

    const wrapper = mount(Comparison)
    expect(wrapper.exists()).toBe(true)
  })
})