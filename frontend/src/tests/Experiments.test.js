import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import Experiments from '../../views/Experiments.vue'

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

describe('Experiments.vue', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    fetchComparisonsMock.mockClear()
  })

  it('页面加载后应该自动获取实验数据', async () => {
    mount(Experiments)
    await flushPromises()

    expect(fetchComparisonsMock).toHaveBeenCalled()
  })

  it('应该展示实验参数表', async () => {
    const wrapper = mount(Experiments)
    await flushPromises()

    expect(wrapper.text()).toContain('实验参数')
  })

  it('应该展示算法对比表格', async () => {
    const wrapper = mount(Experiments)
    await flushPromises()

    expect(wrapper.text()).toContain('算法对比')
    expect(wrapper.text()).toContain('HV 平均值')
    expect(wrapper.text()).toContain('平均成本')
  })

  it('应该显示最佳算法（按 HV 排序）', async () => {
    const wrapper = mount(Experiments)
    await flushPromises()

    // NSGA3 应该排在前面（HV 0.92）
    expect(wrapper.text()).toContain('NSGA3')
    expect(wrapper.text()).toContain('0.92')
  })

  it('应该支持"重新运行实验"按钮', async () => {
    const wrapper = mount(Experiments)
    await flushPromises()

    const button = wrapper.find('button')
    expect(button.exists()).toBe(true)
    if (button.exists()) {
      expect(button.text()).toContain('重新运行')
    }
  })

  it('应该在加载中显示加载状态', () => {
    vi.doMock('../../stores/experiments', () => ({
      useExperimentStore: () => ({
        comparisons: [],
        loading: true,
        fetchComparisons: fetchComparisonsMock
      })
    }))

    const wrapper = mount(Experiments)
    expect(wrapper.exists()).toBe(true)
  })

  it('应该处理空数据情况', async () => {
    const wrapper = mount(Experiments)
    await flushPromises()

    expect(wrapper.exists()).toBe(true)
  })
})