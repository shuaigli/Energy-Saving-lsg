import React, { useState } from 'react'
import ReactECharts from 'echarts-for-react'
import { Download } from 'lucide-react'

const reportData = {
  daily:   { elec: 15.2, water: 0.8, money: 18.5, tea: 1.2, carbon: 11.9 },
  weekly:  { elec: 112.2, water: 5.8, money: 89.8, tea: 6.0, carbon: 88.1 },
  monthly: { elec: 450, water: 22, money: 360, tea: 24, carbon: 353 },
}

export default function Reports() {
  const [type, setType] = useState('daily')
  const d = reportData[type]

  const weekOpt = {
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(8,18,36,0.9)', borderColor: 'rgba(59,130,246,0.3)', textStyle: { color: '#c8d6e5', fontSize: 11 } },
    grid: { top: 15, right: 60, bottom: 25, left: 40 },
    xAxis: {
      type: 'category', data: ['周一','周二','周三','周四','周五','周六','周日'],
      axisLine: { lineStyle: { color: 'rgba(59,130,246,0.15)' } },
      axisLabel: { color: '#64748b', fontSize: 10 },
    },
    yAxis: [
      { type: 'value', name: 'kWh', nameTextStyle: { color: '#64748b', fontSize: 10 },
        splitLine: { lineStyle: { color: 'rgba(59,130,246,0.06)' } },
        axisLabel: { color: '#64748b', fontSize: 10 } },
      { type: 'value', name: '¥', nameTextStyle: { color: '#64748b', fontSize: 10 },
        splitLine: { show: false },
        axisLabel: { color: '#64748b', fontSize: 10 } },
    ],
    series: [
      {
        name: '省电量', type: 'bar', barWidth: 18, data: [14.5,15.2,16.8,14.9,15.5,18.2,17.1],
        itemStyle: { borderRadius: [3,3,0,0], color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{ offset: 0, color: '#3b82f6' }, { offset: 1, color: 'rgba(59,130,246,0.3)' }] } },
      },
      {
        name: '省钱金额', type: 'line', yAxisIndex: 1, smooth: true, symbol: 'circle', symbolSize: 4,
        data: [11.6,12.2,13.4,11.9,12.4,14.6,13.7],
        lineStyle: { color: '#fbbf24', width: 2 },
        itemStyle: { color: '#fbbf24' },
      },
    ],
  }

  const devices = [
    { name: '大厅空调', saved: 6.5, pct: 42.8 },
    { name: '制冰机',   saved: 4.2, pct: 27.6 },
    { name: '后厨空调', saved: 2.8, pct: 18.4 },
    { name: '开水器',   saved: 1.1, pct: 7.2 },
    { name: '照明',     saved: 0.6, pct: 4.0 },
  ]

  return (
    <div className="h-full overflow-auto p-6">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-white mb-1">省钱省水报告</h2>
          <p className="text-xs text-slate-500">量化展示系统带来的经济效益与环境贡献</p>
        </div>
        <button className="btn-tech flex items-center gap-1.5">
          <Download size={14} /> 导出报告
        </button>
      </div>

      {/* 类型切换 */}
      <div className="flex gap-2 mb-6">
        {[
          { key: 'daily', label: '日报' },
          { key: 'weekly', label: '周报' },
          { key: 'monthly', label: '月报' },
        ].map(({ key, label }) => (
          <button key={key} onClick={() => setType(key)}
            className={`px-5 py-1.5 rounded text-xs font-medium transition-all ${
              type === key ? 'btn-tech-active' : 'btn-tech'
            }`}>{label}</button>
        ))}
      </div>

      {/* 指标卡片 */}
      <div className="grid grid-cols-5 gap-4 mb-6">
        {[
          { label: '省电量', value: `${d.elec} kWh`, color: 'blue', icon: '⚡' },
          { label: '省水量', value: `${d.water} m³`, color: 'blue', icon: '💧' },
          { label: '省钱金额', value: `¥${d.money}`, color: 'orange', icon: '💰' },
          { label: '等值奶茶', value: `${d.tea} 杯`, color: 'orange', icon: '🧋' },
          { label: '碳减排', value: `${d.carbon} kg`, color: 'green', icon: '🌿' },
        ].map((m) => (
          <div key={m.label} className="card-tech p-4 text-center">
            <div className="card-corner" />
            <div className="text-lg mb-1">{m.icon}</div>
            <div className="text-xs text-slate-500 mb-1">{m.label}</div>
            <div className={`num-xl text-lg num-${m.color}`}>{m.value}</div>
          </div>
        ))}
      </div>

      {/* 图表区 */}
      <div className="grid grid-cols-2 gap-5">
        <div className="card-tech p-5">
          <div className="card-corner" />
          <div className="title-bar">本周省电趋势</div>
          <ReactECharts option={weekOpt} style={{ height: 300 }} />
        </div>

        <div className="card-tech p-5">
          <div className="card-corner" />
          <div className="title-bar">设备贡献排名</div>
          <div className="space-y-3 mt-2">
            {devices.map((dev, i) => (
              <div key={dev.name}>
                <div className="flex justify-between text-xs mb-1.5">
                  <span className="text-slate-300">{i + 1}. {dev.name}</span>
                  <span className="text-slate-400">{dev.saved} kWh ({dev.pct}%)</span>
                </div>
                <div className="progress-tech">
                  <div className="progress-tech-fill" style={{ width: `${dev.pct}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 建议 */}
      <div className="card-tech p-5 mt-5">
        <div className="card-corner" />
        <div className="title-bar">优化建议</div>
        <div className="space-y-2 text-xs text-slate-400">
          {[
            '制冰机错峰策略效果显著，建议保持凌晨2-6点错峰运行',
            '空调温度可再优化0.5°C，预计额外省电3%',
            '建议关注周末客流波动，动态调整策略参数',
          ].map((t, i) => (
            <div key={i} className="flex items-center gap-2">
              <span className="w-1 h-1 rounded-full" style={{ background: ['#34d399','#3b82f6','#fbbf24'][i] }} />
              {t}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
