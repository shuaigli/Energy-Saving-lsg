import React, { useEffect, useState } from 'react'
import ReactECharts from 'echarts-for-react'
import { Zap, Droplets, DollarSign, Coffee } from 'lucide-react'
import { fetchDashboard } from '../services/api'

export default function Dashboard() {
  const [data, setData] = useState(null)

  useEffect(() => {
    fetchDashboard().then(setData).catch(console.error)
  }, [])

  if (!data) return <div className="p-8">加载中...</div>

  const chartOption = {
    tooltip: { trigger: 'axis' },
    legend: { data: ['优化前', '优化后'] },
    xAxis: {
      type: 'category',
      data: Array.from({ length: 24 }, (_, i) => `${i}:00`),
    },
    yAxis: { type: 'value', name: '功率 (W)' },
    series: [
      {
        name: '优化前',
        type: 'line',
        smooth: true,
        data: [2800, 2600, 2400, 2200, 2100, 2000, 2200, 3000, 4500, 5200, 5500, 5800, 6000, 6200, 5800, 5600, 5200, 5000, 4800, 4200, 3800, 3500, 3200, 3000],
        lineStyle: { color: '#94a3b8', type: 'dashed' },
        itemStyle: { color: '#94a3b8' },
      },
      {
        name: '优化后',
        type: 'line',
        smooth: true,
        areaStyle: { color: 'rgba(59, 130, 246, 0.1)' },
        data: [2400, 2200, 2000, 1800, 1700, 1600, 1800, 2500, 3800, 4400, 4600, 4800, 5000, 5100, 4800, 4600, 4300, 4100, 3900, 3500, 3100, 2800, 2600, 2400],
        lineStyle: { color: '#3b82f6' },
        itemStyle: { color: '#3b82f6' },
      },
    ],
  }

  return (
    <div className="p-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">省电省水仪表盘</h2>

      {/* 指标卡片 */}
      <div className="grid grid-cols-4 gap-6 mb-8">
        <MetricCard
          icon={<Zap className="text-green-500" />}
          label="今日省电"
          value={`${data.today_savings?.electricity_kwh || 15.2} kWh`}
          change="-18.5%"
          positive
        />
        <MetricCard
          icon={<Droplets className="text-blue-500" />}
          label="今日省水"
          value={`${data.today_savings?.water_kl || 0.8} m³`}
          change="-12.0%"
          positive
        />
        <MetricCard
          icon={<DollarSign className="text-orange-500" />}
          label="今日省钱"
          value={`¥${data.today_savings?.money_yuan || 18.5}`}
          change="+2.3%"
          positive
        />
        <MetricCard
          icon={<Coffee className="text-amber-600" />}
          label="等值换算"
          value={`${data.today_savings?.milk_tea_equivalent || 1.2} 杯奶茶`}
          change=""
        />
      </div>

      {/* 图表 */}
      <div className="grid grid-cols-2 gap-6">
        <div className="dashboard-card">
          <h3 className="text-lg font-semibold mb-4">今日功率对比曲线</h3>
          <ReactECharts option={chartOption} style={{ height: 350 }} />
        </div>

        <div className="dashboard-card">
          <h3 className="text-lg font-semibold mb-4">设备运行状态</h3>
          <div className="space-y-4">
            {[
              { name: '制冰机', power: 1200, state: '运行中', color: 'green' },
              { name: '大厅空调', power: 2800, state: '运行中', color: 'green' },
              { name: '后厨空调', power: 1800, state: '运行中', color: 'green' },
              { name: '大厅照明', power: 350, state: '运行中', color: 'green' },
              { name: '开水器', power: 800, state: '待机', color: 'yellow' },
              { name: '主水阀', power: 0, state: '正常', color: 'green' },
            ].map((device) => (
              <div key={device.name} className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className={`w-2 h-2 rounded-full bg-${device.color}-500`} />
                  <span className="text-sm font-medium">{device.name}</span>
                </div>
                <div className="flex items-center gap-4">
                  <span className="text-sm text-gray-500">{device.power}W</span>
                  <span className={`text-xs px-2 py-1 rounded-full bg-${device.color}-50 text-${device.color}-600`}>
                    {device.state}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

function MetricCard({ icon, label, value, change, positive }) {
  return (
    <div className="dashboard-card flex items-start gap-4">
      <div className="p-3 bg-gray-50 rounded-lg">{icon}</div>
      <div>
        <p className="metric-label">{label}</p>
        <p className="metric-value">{value}</p>
        {change && (
          <p className={positive ? 'metric-change-positive' : 'text-red-500 text-sm'}>
            {change} vs 昨日
          </p>
        )}
      </div>
    </div>
  )
}
