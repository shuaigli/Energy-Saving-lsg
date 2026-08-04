import React, { useState, useEffect } from 'react'
import { Zap, Sun, Shield, CheckCircle } from 'lucide-react'
import { fetchStrategies, applyStrategy } from '../services/api'

const strategyConfig = {
  extreme_saving: {
    name: '极致省电',
    icon: Zap,
    color: 'text-green-500',
    bg: 'bg-green-50',
    border: 'border-green-500',
    description: '最大化降低电费和水费，可能略微影响舒适度',
    targets: { electricity: '25%', water: '20%' },
    params: ['温度偏移+2°C', '照明亮度60%', '制冰错峰90%', '开水器余量10%'],
  },
  balanced: {
    name: '平衡推荐',
    icon: Shield,
    color: 'text-blue-500',
    bg: 'bg-blue-50',
    border: 'border-blue-500',
    description: '兼顾省电省水与舒适体验，推荐日常使用',
    targets: { electricity: '18%', water: '12%' },
    params: ['温度偏移+1°C', '照明亮度80%', '制冰错峰70%', '开水器余量20%'],
  },
  comfort_first: {
    name: '舒适优先',
    icon: Sun,
    color: 'text-orange-500',
    bg: 'bg-orange-50',
    border: 'border-orange-500',
    description: '在保持最佳舒适度的前提下适度节能',
    targets: { electricity: '10%', water: '5%' },
    params: ['温度偏移+0.5°C', '照明亮度100%', '制冰错峰50%', '开水器余量30%'],
  },
}

export default function Strategy() {
  const [active, setActive] = useState('balanced')
  const [applying, setApplying] = useState(false)

  const handleApply = async (key) => {
    setApplying(true)
    try {
      await applyStrategy(key)
      setActive(key)
    } catch (e) {
      console.error(e)
    }
    setApplying(false)
  }

  return (
    <div className="p-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-2">策略选择中心</h2>
      <p className="text-gray-500 mb-6">选择适合您店铺的省电省水策略</p>

      <div className="grid grid-cols-3 gap-6 mb-8">
        {Object.entries(strategyConfig).map(([key, config]) => {
          const Icon = config.icon
          const isActive = active === key
          return (
            <div
              key={key}
              className={`dashboard-card cursor-pointer transition-all ${
                isActive ? `ring-2 ${config.border}` : 'hover:shadow-md'
              }`}
              onClick={() => !applying && handleApply(key)}
            >
              <div className="flex items-center gap-3 mb-4">
                <div className={`p-3 rounded-lg ${config.bg}`}>
                  <Icon className={config.color} size={24} />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">{config.name}</h3>
                  {isActive && (
                    <span className="text-xs text-blue-600 flex items-center gap-1">
                      <CheckCircle size={12} /> 当前策略
                    </span>
                  )}
                </div>
              </div>

              <p className="text-sm text-gray-500 mb-4">{config.description}</p>

              <div className="space-y-2 mb-4">
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">目标省电</span>
                  <span className={`font-semibold ${config.color}`}>{config.targets.electricity}</span>
                </div>
                <div className="flex justify-between text-sm">
                  <span className="text-gray-500">目标省水</span>
                  <span className={`font-semibold ${config.color}`}>{config.targets.water}</span>
                </div>
              </div>

              <div className="border-t pt-3">
                <p className="text-xs text-gray-400 mb-2">策略参数</p>
                <div className="space-y-1">
                  {config.params.map((p) => (
                    <div key={p} className="text-xs text-gray-600 flex items-center gap-1">
                      <span className="w-1 h-1 rounded-full bg-gray-400" />
                      {p}
                    </div>
                  ))}
                </div>
              </div>

              <button
                className={`mt-4 w-full py-2 rounded-lg text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-gray-100 text-gray-400 cursor-default'
                    : 'btn-primary'
                }`}
                disabled={isActive || applying}
              >
                {isActive ? '已启用' : applying ? '切换中...' : '启用策略'}
              </button>
            </div>
          )
        })}
      </div>

      {/* 调度计划预览 */}
      <div className="dashboard-card">
        <h3 className="text-lg font-semibold mb-4">24小时调度计划预览</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b">
                <th className="text-left py-2 px-3">时段</th>
                <th className="text-left py-2 px-3">制冰机</th>
                <th className="text-left py-2 px-3">大厅空调</th>
                <th className="text-left py-2 px-3">后厨空调</th>
                <th className="text-left py-2 px-3">照明</th>
                <th className="text-left py-2 px-3">开水器</th>
              </tr>
            </thead>
            <tbody>
              {[0, 4, 8, 12, 16, 20].map((h) => (
                <tr key={h} className="border-b hover:bg-gray-50">
                  <td className="py-2 px-3 font-medium">{`${h}:00-${h+4}:00`}</td>
                  <td className="py-2 px-3">{h >= 2 && h < 6 ? '1200W (错峰)' : '600W'}</td>
                  <td className="py-2 px-3">{h >= 7 && h < 23 ? '2200W' : '待机'}</td>
                  <td className="py-2 px-3">{h >= 6 && h < 23 ? '1500W' : '待机'}</td>
                  <td className="py-2 px-3">{h >= 6 && h < 23 ? '320W' : '关闭'}</td>
                  <td className="py-2 px-3">{h >= 7 && h < 22 ? '900W' : '关闭'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
