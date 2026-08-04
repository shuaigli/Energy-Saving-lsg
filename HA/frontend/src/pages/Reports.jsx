import React, { useState } from 'react'
import ReactECharts from 'echarts-for-react'
import { FileText, Download } from 'lucide-react'

export default function Reports() {
  const [reportType, setReportType] = useState('daily')

  const weeklyOption = {
    tooltip: { trigger: 'axis' },
    xAxis: {
      type: 'category',
      data: ['周一', '周二', '周三', '周四', '周五', '周六', '周日'],
    },
    yAxis: [
      { type: 'value', name: '省电 (kWh)' },
      { type: 'value', name: '省钱 (¥)' },
    ],
    series: [
      {
        name: '省电量',
        type: 'bar',
        data: [14.5, 15.2, 16.8, 14.9, 15.5, 18.2, 17.1],
        itemStyle: { color: '#3b82f6', borderRadius: [4, 4, 0, 0] },
      },
      {
        name: '省钱金额',
        type: 'line',
        yAxisIndex: 1,
        smooth: true,
        data: [11.6, 12.2, 13.4, 11.9, 12.4, 14.6, 13.7],
        itemStyle: { color: '#f59e0b' },
      },
    ],
  }

  const reportData = {
    daily: {
      electricity: 15.2,
      water: 0.8,
      money: 18.5,
      milk_tea: 1.2,
      carbon: 11.9,
    },
    weekly: {
      electricity: 112.2,
      water: 5.8,
      money: 89.8,
      milk_tea: 6.0,
      carbon: 88.1,
    },
    monthly: {
      electricity: 450,
      water: 22,
      money: 360,
      milk_tea: 24,
      carbon: 353,
    },
  }

  const data = reportData[reportType]

  return (
    <div className="p-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-2">省钱省水报告</h2>
      <p className="text-gray-500 mb-6">量化展示系统带来的经济效益</p>

      {/* 报告类型切换 */}
      <div className="flex gap-2 mb-6">
        {[
          { key: 'daily', label: '日报' },
          { key: 'weekly', label: '周报' },
          { key: 'monthly', label: '月报' },
        ].map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setReportType(key)}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              reportType === key
                ? 'bg-primary-600 text-white'
                : 'bg-white text-gray-600 hover:bg-gray-50'
            }`}
          >
            {label}
          </button>
        ))}
        <button className="ml-auto btn-outline flex items-center gap-2">
          <Download size={16} /> 导出报告
        </button>
      </div>

      {/* 核心指标 */}
      <div className="grid grid-cols-5 gap-6 mb-8">
        {[
          { label: '省电量', value: `${data.electricity} kWh`, icon: '⚡' },
          { label: '省水量', value: `${data.water} m³`, icon: '💧' },
          { label: '省钱金额', value: `¥${data.money}`, icon: '💰' },
          { label: '等值奶茶', value: `${data.milk_tea} 杯`, icon: '🧋' },
          { label: '碳减排', value: `${data.carbon} kg`, icon: '🌿' },
        ].map((item) => (
          <div key={item.label} className="dashboard-card text-center">
            <p className="text-2xl mb-2">{item.icon}</p>
            <p className="metric-label">{item.label}</p>
            <p className="metric-value">{item.value}</p>
          </div>
        ))}
      </div>

      {/* 图表 */}
      <div className="grid grid-cols-2 gap-6">
        <div className="dashboard-card">
          <h3 className="text-lg font-semibold mb-4">本周省电趋势</h3>
          <ReactECharts option={weeklyOption} style={{ height: 350 }} />
        </div>

        <div className="dashboard-card">
          <h3 className="text-lg font-semibold mb-4">设备贡献排名</h3>
          <div className="space-y-3">
            {[
              { name: '大厅空调', saved: 6.5, pct: 42.8 },
              { name: '制冰机', saved: 4.2, pct: 27.6 },
              { name: '后厨空调', saved: 2.8, pct: 18.4 },
              { name: '开水器', saved: 1.1, pct: 7.2 },
              { name: '大厅照明', saved: 0.6, pct: 4.0 },
            ].map((device, i) => (
              <div key={device.name}>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-gray-700">{i + 1}. {device.name}</span>
                  <span className="font-medium">{device.saved} kWh ({device.pct}%)</span>
                </div>
                <div className="w-full bg-gray-100 rounded-full h-2">
                  <div
                    className="bg-primary-500 h-2 rounded-full"
                    style={{ width: `${device.pct}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* 优化建议 */}
      <div className="dashboard-card mt-6">
        <h3 className="text-lg font-semibold mb-3">💡 优化建���</h3>
        <ul className="space-y-2 text-sm text-gray-600">
          <li className="flex items-center gap-2">
            <span className="w-1 h-1 rounded-full bg-green-500" />
            制冰机错峰策略效果显著，建议保持凌晨2-6点错峰运行
          </li>
          <li className="flex items-center gap-2">
            <span className="w-1 h-1 rounded-full bg-blue-500" />
            空调温度可再优化0.5°C，预计额外省电3%
          </li>
          <li className="flex items-center gap-2">
            <span className="w-1 h-1 rounded-full bg-orange-500" />
            建议关注周末客流波动，动态调整策略参数
          </li>
        </ul>
      </div>
    </div>
  )
}
