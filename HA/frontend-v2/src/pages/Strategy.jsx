import React, { useState } from 'react'
import { Zap, Sun, Shield, Check } from 'lucide-react'
import { applyStrategy } from '../services/api'

const strategies = {
  extreme_saving: {
    name: '极致省电', icon: Zap, color: '#34d399', desc: '最大化降低电费和水费，可能略微影响舒适度',
    elec: '25%', water: '20%',
    params: ['温度偏移 +2°C', '照明亮度 60%', '制冰错峰 90%', '开水器余量 10%'],
  },
  balanced: {
    name: '平衡推荐', icon: Shield, color: '#60a5fa', desc: '兼顾省电省水与舒适体验，推荐日常使用',
    elec: '18%', water: '12%',
    params: ['温度偏移 +1°C', '照明亮度 80%', '制冰错峰 70%', '开水器余量 20%'],
  },
  comfort_first: {
    name: '舒适优先', icon: Sun, color: '#fbbf24', desc: '在保持最佳舒适度的前提下适度节能',
    elec: '10%', water: '5%',
    params: ['温度偏移 +0.5°C', '照明亮度 100%', '制冰错峰 50%', '开水器余量 30%'],
  },
}

export default function Strategy() {
  const [active, setActive] = useState('balanced')
  const [loading, setLoading] = useState(false)

  const handleApply = async (key) => {
    if (key === active) return
    setLoading(true)
    try { await applyStrategy(key); setActive(key) } catch (e) { console.error(e) }
    setLoading(false)
  }

  return (
    <div className="h-full overflow-auto p-6">
      <div className="mb-5">
        <h2 className="text-lg font-bold text-white mb-1">策略选择中心</h2>
        <p className="text-xs text-slate-500">选择适合店铺的省电省水策略，一键切换生效</p>
      </div>

      {/* 策略卡片 */}
      <div className="grid grid-cols-3 gap-5 mb-8">
        {Object.entries(strategies).map(([key, s]) => {
          const Icon = s.icon
          const isActive = active === key
          return (
            <div
              key={key}
              className={`strategy-card ${isActive ? 'active' : ''}`}
              onClick={() => !loading && handleApply(key)}
            >
              <div className="flex items-center gap-3 mb-4">
                <div className="w-10 h-10 rounded-lg flex items-center justify-center"
                  style={{ background: `rgba(${s.color === '#34d399' ? '52,211,153' : s.color === '#60a5fa' ? '96,165,250' : '251,191,36'}, 0.15)`, border: `1px solid rgba(${s.color === '#34d399' ? '52,211,153' : s.color === '#60a5fa' ? '96,165,250' : '251,191,36'}, 0.25)` }}>
                  <Icon size={20} style={{ color: s.color }} />
                </div>
                <div>
                  <div className="text-sm font-semibold text-white">{s.name}</div>
                  {isActive && (
                    <span className="text-xs flex items-center gap-1 mt-0.5" style={{ color: s.color }}>
                      <Check size={11} /> 当前策略
                    </span>
                  )}
                </div>
              </div>

              <p className="text-xs text-slate-500 mb-4 leading-relaxed">{s.desc}</p>

              <div className="flex gap-6 mb-4">
                <div>
                  <div className="text-xs text-slate-500 mb-0.5">目标省电</div>
                  <div className="num-xl text-xl" style={{ color: s.color }}>{s.elec}</div>
                </div>
                <div>
                  <div className="text-xs text-slate-500 mb-0.5">目标省水</div>
                  <div className="num-xl text-xl" style={{ color: s.color }}>{s.water}</div>
                </div>
              </div>

              <div className="border-t border-slate-700/50 pt-3 mb-4">
                <div className="text-xs text-slate-600 mb-2">策略参数</div>
                <div className="space-y-1">
                  {s.params.map((p) => (
                    <div key={p} className="text-xs text-slate-400 flex items-center gap-1.5">
                      <span className="w-1 h-1 rounded-full bg-slate-600 flex-shrink-0" />
                      {p}
                    </div>
                  ))}
                </div>
              </div>

              <button
                className={`w-full py-2 rounded text-xs font-medium transition-all ${
                  isActive ? 'bg-slate-800 text-slate-500 cursor-default border border-slate-700' : 'btn-tech'
                }`}
                disabled={isActive || loading}
              >
                {isActive ? '已启用' : loading ? '切换中...' : '启用策略'}
              </button>
            </div>
          )
        })}
      </div>

      {/* 调度计划表 */}
      <div className="card-tech p-5">
        <div className="card-corner" />
        <div className="title-bar">24小时调度计划预览</div>
        <div className="overflow-x-auto">
          <table className="tbl-tech">
            <thead>
              <tr>
                <th>时段</th><th>制冰机</th><th>大厅空调</th><th>后厨空调</th><th>照明</th><th>开水器</th>
              </tr>
            </thead>
            <tbody>
              {[
                { t: '00:00-04:00', ice: '1200W (错峰)', ac1: '待机', ac2: '待机', light: '关闭', boiler: '关闭' },
                { t: '04:00-08:00', ice: '900W', ac1: '待机', ac2: '待机', light: '关闭', boiler: '关闭' },
                { t: '08:00-12:00', ice: '600W', ac1: '2200W', ac2: '1500W', light: '320W', boiler: '900W' },
                { t: '12:00-16:00', ice: '600W', ac1: '2400W', ac2: '1600W', light: '320W', boiler: '900W' },
                { t: '16:00-20:00', ice: '600W', ac1: '2200W', ac2: '1500W', light: '320W', boiler: '900W' },
                { t: '20:00-24:00', ice: '600W', ac1: '待机', ac2: '待机', light: '320W', boiler: '关闭' },
              ].map((row) => (
                <tr key={row.t}>
                  <td className="text-slate-300 font-medium">{row.t}</td>
                  <td>{row.ice}</td><td>{row.ac1}</td><td>{row.ac2}</td><td>{row.light}</td><td>{row.boiler}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
