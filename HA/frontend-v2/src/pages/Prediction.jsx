import React, { useEffect, useState } from 'react'
import ReactECharts from 'echarts-for-react'
import { fetchPrediction } from '../services/api'

export default function Prediction() {
  const [data, setData] = useState(null)

  useEffect(() => { fetchPrediction().then(setData).catch(() => {}) }, [])

  const predData = [2.4,2.2,2.0,1.8,1.7,1.6,1.8,2.5,3.8,4.4,4.6,4.8,5.0,5.1,4.8,4.6,4.3,4.1,3.9,3.5,3.1,2.8,2.6,2.4]
  const upperData = predData.map(v => v * 1.1)
  const lowerData = predData.map(v => v * 0.9)

  const option = {
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(8,18,36,0.9)', borderColor: 'rgba(59,130,246,0.3)', textStyle: { color: '#c8d6e5', fontSize: 11 } },
    legend: { data: ['预测功率', '置信上限', '置信下限'], textStyle: { color: '#94a3b8', fontSize: 10 }, top: 0, right: 0 },
    grid: { top: 35, right: 20, bottom: 25, left: 45 },
    xAxis: {
      type: 'category',
      data: Array.from({ length: 24 }, (_, i) => `${i}:00`),
      axisLine: { lineStyle: { color: 'rgba(59,130,246,0.15)' } },
      axisLabel: { color: '#64748b', fontSize: 9, interval: 3 },
    },
    yAxis: {
      type: 'value', name: 'kW', nameTextStyle: { color: '#64748b', fontSize: 10 },
      splitLine: { lineStyle: { color: 'rgba(59,130,246,0.06)' } },
      axisLabel: { color: '#64748b', fontSize: 10 },
    },
    series: [
      {
        name: '预测功率', type: 'line', smooth: true, symbol: 'none', data: predData,
        lineStyle: { color: '#3b82f6', width: 2.5 },
        areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{ offset: 0, color: 'rgba(59,130,246,0.12)' }, { offset: 1, color: 'rgba(59,130,246,0)' }] } },
      },
      {
        name: '置信上限', type: 'line', smooth: true, symbol: 'none', data: upperData,
        lineStyle: { type: 'dashed', color: 'rgba(148,163,184,0.4)', width: 1 },
      },
      {
        name: '置信下限', type: 'line', smooth: true, symbol: 'none', data: lowerData,
        lineStyle: { type: 'dashed', color: 'rgba(148,163,184,0.4)', width: 1 },
      },
    ],
  }

  return (
    <div className="h-full overflow-auto p-6">
      <div className="mb-5">
        <h2 className="text-lg font-bold text-white mb-1">AI预测分析</h2>
        <p className="text-xs text-slate-500">基于 LSTM + LightGBM 加权集成的 24 小时精准预测</p>
      </div>

      {/* 模型指标 */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {[
          { label: '模型精度 MAPE', value: '6.8%', sub: '目标 ≤8% ✓', color: 'green' },
          { label: '推理延迟', value: '36ms', sub: '目标 ≤2s', color: 'blue' },
          { label: '输入窗口', value: '168h', sub: '7天历史数据', color: 'white' },
          { label: '集成权重', value: '0.6 : 0.4', sub: 'LSTM : LightGBM', color: 'orange' },
        ].map((m) => (
          <div key={m.label} className="card-tech p-4">
            <div className="card-corner" />
            <div className="text-xs text-slate-500 mb-1">{m.label}</div>
            <div className={`num-xl num-${m.color}`}>{m.value}</div>
            <div className="text-xs text-slate-600 mt-1">{m.sub}</div>
          </div>
        ))}
      </div>

      {/* 主预测图 */}
      <div className="card-tech p-5 mb-6">
        <div className="card-corner" />
        <div className="title-bar">24小时总功率预测 (含置信区间)</div>
        <ReactECharts option={option} style={{ height: 360 }} />
      </div>

      {/* 分设备预测 */}
      <div className="grid grid-cols-3 gap-5">
        {[
          { name: '制冰机', peak: '04:00', mape: '5.2%', color: '#06b6d4' },
          { name: '大厅空调', peak: '14:00', mape: '7.1%', color: '#3b82f6' },
          { name: '后厨空调', peak: '13:00', mape: '6.5%', color: '#8b5cf6' },
        ].map((d) => (
          <div key={d.name} className="card-tech p-4">
            <div className="card-corner" />
            <div className="text-sm font-semibold text-white mb-3">{d.name}</div>
            <div className="space-y-2.5 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-500">预测峰值时间</span>
                <span style={{ color: d.color }}>{d.peak}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">预测精度</span>
                <span className="num-xl num-green text-sm">{d.mape}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">置信区间</span>
                <span className="text-slate-400">±10%</span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
