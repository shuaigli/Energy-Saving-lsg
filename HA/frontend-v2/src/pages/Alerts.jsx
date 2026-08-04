import React, { useState } from 'react'
import { Bell, AlertTriangle, AlertCircle, CheckCircle } from 'lucide-react'

const initAlerts = [
  { id: 1, type: 'spike', severity: 'warning', device: '大厅空调', message: '功率异常突增至4.2kW', value: '4.2kW', threshold: '3.5kW', time: '14:32', ack: false },
  { id: 2, type: 'leak', severity: 'critical', device: '主水阀', message: '流量持续超标疑似漏水', value: '0.8m³/h', threshold: '0.5m³/h', time: '10:15', ack: true },
  { id: 3, type: 'drop', severity: 'warning', device: '制冰机', message: '功率异常下降至200W', value: '200W', threshold: '800W', time: '03:45', ack: false },
  { id: 4, type: 'deviation', severity: 'info', device: '后厨空调', message: '温度偏离设定值', value: '28°C', threshold: '26°C', time: '09:20', ack: false },
]

export default function Alerts() {
  const [alerts, setAlerts] = useState(initAlerts)

  const handleAck = (id) => setAlerts(alerts.map(a => a.id === id ? { ...a, ack: true } : a))

  const sevConfig = {
    critical: { icon: AlertCircle, color: '#f87171', bg: 'rgba(248,113,113,0.1)', border: 'rgba(248,113,113,0.25)' },
    warning:  { icon: AlertTriangle, color: '#fbbf24', bg: 'rgba(251,191,36,0.1)', border: 'rgba(251,191,36,0.25)' },
    info:     { icon: Bell, color: '#60a5fa', bg: 'rgba(96,165,250,0.1)', border: 'rgba(96,165,250,0.25)' },
  }

  const activeCount = alerts.filter(a => !a.ack).length
  const ackedCount = alerts.filter(a => a.ack).length
  const criticalCount = alerts.filter(a => a.severity === 'critical').length

  return (
    <div className="h-full overflow-auto p-6">
      <div className="mb-5">
        <h2 className="text-lg font-bold text-white mb-1">告警中心</h2>
        <p className="text-xs text-slate-500">异常检测与告警管理，3σ 基线检测 + 规则引擎</p>
      </div>

      {/* 统计卡片 */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        {[
          { label: '活跃告警', value: activeCount, color: 'red' },
          { label: '已处理', value: ackedCount, color: 'green' },
          { label: '严重告警', value: criticalCount, color: 'red' },
        ].map((m) => (
          <div key={m.label} className="card-tech p-4">
            <div className="card-corner" />
            <div className="text-xs text-slate-500 mb-1">{m.label}</div>
            <div className={`num-xl num-${m.color}`}>{m.value}</div>
          </div>
        ))}
      </div>

      {/* 告警列表 */}
      <div className="card-tech p-5">
        <div className="card-corner" />
        <div className="title-bar">告警列表</div>
        <div className="space-y-2.5">
          {alerts.map((a) => {
            const cfg = sevConfig[a.severity]
            const Icon = cfg.icon
            return (
              <div key={a.id} className="flex items-center justify-between p-3.5 rounded"
                style={{ background: a.ack ? 'rgba(15,25,45,0.5)' : 'rgba(15,25,45,0.8)', border: `1px solid ${a.ack ? 'rgba(59,130,246,0.08)' : cfg.border}` }}>
                <div className="flex items-center gap-3.5">
                  <div className="w-8 h-8 rounded flex items-center justify-center" style={{ background: cfg.bg }}>
                    <Icon size={16} style={{ color: cfg.color }} />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-semibold text-white">{a.device}</span>
                      <span className="tag" style={{ background: cfg.bg, color: cfg.color, border: `1px solid ${cfg.border}` }}>
                        {a.severity === 'critical' ? '严重' : a.severity === 'warning' ? '警告' : '提示'}
                      </span>
                    </div>
                    <div className="text-xs text-slate-400 mt-0.5">{a.message}</div>
                    <div className="flex gap-4 mt-1.5 text-xs text-slate-600">
                      <span>当前: {a.value}</span>
                      <span>阈值: {a.threshold}</span>
                      <span>{a.time}</span>
                    </div>
                  </div>
                </div>
                <div>
                  {a.ack ? (
                    <span className="flex items-center gap-1 text-xs" style={{ color: '#34d399' }}>
                      <CheckCircle size={13} /> 已处理
                    </span>
                  ) : (
                    <button onClick={() => handleAck(a.id)} className="btn-tech text-xs">确认处理</button>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
