import { describe, it, expect, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import MetricsChart from '../../components/MetricsChart.vue'

// 模拟 Chart.js
vi.mock('chart.js', () => ({
  Chart: vi.fn().mockImplementation((ctx, config) => ({
    destroy: vi.fn(),
    config
  }))
}))

describe('MetricsChart.vue', () => {
  it('应该支持三种图表类型', () => {
    const wrapper = mount(MetricsChart, {
      props: {
        type: 'bar',
        data: { labels: ['A', 'B'], datasets: [{ label: 'Test', data: [1, 2] }] }
      }
    })
    expect(wrapper.exists()).toBe(true)

    // 测试 bar 图表
    wrapper.setProps({ type: 'bar' })
    expect(wrapper.props('type')).toBe('bar')

    // 测试 scatter 图表
    wrapper.setProps({ type: 'scatter' })
    expect(wrapper.props('type')).toBe('scatter')

    // 测试 line 图表
    wrapper.setProps({ type: 'line' })
    expect(wrapper.props('type')).toBe('line')
  })

  it('应该正确接收图表数据', () => {
    const chartData = {
      labels: ['Algorithm 1', 'Algorithm 2'],
      datasets: [{
        label: 'Performance',
        data: [85, 92]
      }]
    }

    const wrapper = mount(MetricsChart, {
      props: { type: 'bar', data: chartData }
    })

    expect(wrapper.props('data')).toEqual(chartData)
  })

  it('应该支持标题显示', () => {
    const wrapper = mount(MetricsChart, {
      props: {
        type: 'bar',
        data: { labels: ['A'], datasets: [{ label: 'Test', data: [1] }] },
        title: '测试标题'
      }
    })

    expect(wrapper.props('title')).toBe('测试标题')
  })

  it('应该正确渲染图表容器', async () => {
    const wrapper = mount(MetricsChart, {
      props: {
        type: 'bar',
        data: { labels: ['A'], datasets: [{ label: 'Test', data: [1] }] }
      }
    })

    expect(wrapper.find('.metrics-chart').exists()).toBe(true)
    expect(wrapper.find('canvas').exists()).toBe(true)
  })

  it('应该处理空数据情况', () => {
    const wrapper = mount(MetricsChart, {
      props: {
        type: 'bar',
        data: { labels: [], datasets: [] }
      }
    })

    expect(wrapper.exists()).toBe(true)
  })

  it('应该在组件销毁时销毁图表实例', () => {
    const wrapper = mount(MetricsChart, {
      props: {
        type: 'bar',
        data: { labels: ['A'], datasets: [{ label: 'Test', data: [1] }] }
      }
    })

    const destroySpy = vi.fn()
    wrapper.vm.chart = { destroy: destroySpy }

    wrapper.unmount()
    expect(destroySpy).toHaveBeenCalled()
  })
})