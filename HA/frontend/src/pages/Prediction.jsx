import React, { useEffect, useState } from 'react'
import ReactECharts from 'echarts-for-react'
import { fetchPrediction } from '../services/api'

export default function Prediction() {
  const [data, setData] = useState(null)

  useEffect(() => {
    fetchPrediction().then(setData).catch(console.error)
  }, [])

  const option = {
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        const hour = params[0].axisValue
        let html = `<strong>${hour}:00</strong><br/>`
        params.forEach((p) => {
          html += `${p.marker} ${p.seriesName}: ${p.value.toFixed(0)} W<br/>`
        })
        return html
      },
    },
    legend: {
      data: ['预测功率', '置信上限', '置信下限'],
    },
    xAxis: {
      type: 'category',
      data: Array.from({ length: 24 }, (_, i) => `${i}:00`),
    },
    yAxis: {
      type: 'value',
      name: '功率 (W)',
    },
    series: [
      {
        name: '预测功率',
        type: 'line',
        smooth: true,
        data: [2400, 2200, 2000, 1800, 1700, 1600, 1800, 2500, 3800, 4400, 4600, 4800, 5000, 5100, 4800, 4600, 4300, 4100, 3900, 3500, 3100, 2800, 2600, 2400],
        lineStyle: { color: '#3b82f6', width: 2 },
        itemStyle: { color: '#3b82f6' },
        areaStyle: { color: 'rgba(59, 130, 246, 0.05)' },
      },
      {
        name: '置信上限',
        type: 'line',
        smooth: true,
        data: [2640, 2420, 2200, 1980, 1870, 1760, 1980, 2750, 4180, 4840, 5060, 5280, 5500, 5610, 5280, 5060, 4730, 4510, 4290, 3850, 3410, 3080, 2860, 2640],
        lineStyle: { type: 'dashed', color: '#94a3b8', width: 1 },
        itemStyle: { color: '#94a3b8' },
        symbol: 'none',
      },
      {
        name: '置信下限',
        type: 'line',
        smooth: true,
        data: [2160, 1980, 1800, 1620, 1530, 1440, 1620, 2250, 3420, 3960, 4140, 4320, 4500, 4590, 4320, 4140, 3870, 3690, 3510, 3150, 2790, 2520, 2340, 2160],
        lineStyle: { type: 'dashed', color: '#94a3b8', width: 1 },
        itemStyle: { color: '#94a3b8' },
        symbol: 'none',
      },
    ],
  }

  return (
    <div className="p-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-2">AI预测分析</h2>
      <p className="text-gray-500 mb-6">基于LSTM+LightGBM的24小时精准预测</p>

      <div className="grid grid-cols-4 gap-6 mb-8">
        <div className="dashboard-card">
          <p className="metric-label">模型精度 (MAPE)</p>
          <p className="metric-value text-green-500">6.8%</p>
          <p className="metric-change-positive">目标 ≤8% ✓</p>
        </div>
        <div className="dashboard-card">
          <p className="metric-label">推理延迟</p>
          <p className="metric-value">1.2s</p>
          <p className="text-xs text-gray-400">目标 ≤2s</p>
        </div>
        <div className="dashboard-card">
          <p className="metric-label">输入窗口</p>
          <p className="metric-value">168h</p>
          <p className="text-xs text-gray-400">7天历史数据</p>
        </div>
        <div className="dashboard-card">
          <p className="metric-label">集成权重</p>
          <p className="metric-value">LSTM 0.6</p>
          <p className="text-xs text-gray-400">+ LightGBM 0.4</p>
        </div>
      </div>

      <div className="dashboard-card">
        <h3 className="text-lg font-semibold mb-4">24小时总功率预测</h3>
        <ReactECharts option={option} style={{ height: 400 }} />
      </div>

      <div className="grid grid-cols-3 gap-6 mt-6">
        {[
          { name: '制冰机', peak: '04:00', mape: '5.2%' },
          { name: '大厅空调', peak: '14:00', mape: '7.1%' },
          { name: '后厨空调', peak: '13:00', mape: '6.5%' },
        ].map((device) => (
          <div key={device.name} className="dashboard-card">
            <h4 className="font-semibold text-gray-900 mb-3">{device.name}</h4>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between">
                <span className="text-gray-500">预测峰值</span>
                <span className="font-medium">{device.peak}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">预测精度</span>
                <span className="text-green-500">{device.mape}</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
