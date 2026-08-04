import React, { useState } from 'react'
import { Bell, AlertTriangle, AlertCircle, CheckCircle } from 'lucide-react'

const mockAlerts = [
  { id: 1, type: 'spike', severity: 'warning', device: '大厅空调', message: '功率异常突增', value: '4.2kW', threshold: '3.5kW', time: '14:32', ack: false },
  { id: 2, type: 'leak', severity: 'critical', device: '主水阀', message: '疑似漏水', value: '0.8m³/h', threshold: '0.5m³/h', time: '10:15', ack: true },
  { id: 3, type: 'drop', severity: 'warning', device: '制冰机', message: '功率异常下降', value: '200W', threshold: '800W', time: '03:45', ack: false },
]

export default function Alerts() {
  const [alerts, setAlerts] = useState(mockAlerts)

  const handleAck = (id) => {
    setAlerts(alerts.map(a => a.id === id ? { ...a, ack: true } : a))
  }

  const severityConfig = {
    critical: { icon: AlertCircle, color: 'text-red-500', bg: 'bg-red-50' },
    warning: { icon: AlertTriangle, color: 'text-yellow-500', bg: 'bg-yellow-50' },
    info: { icon: Bell, color: 'text-blue-500', bg: 'bg-blue-50' },
  }

  return (
    <div className="p-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-2">告警中心</h2>
      <p className="text-gray-500 mb-6">异常检测与告警管理</p>

      <div className="grid grid-cols-3 gap-6 mb-8">
        <div className="dashboard-card">
          <p className="metric-label">活跃告警</p>
          <p className="metric-value text-red-500">{alerts.filter(a => !a.ack).length}</p>
        </div>
        <div className="dashboard-card">
          <p className="metric-label">今日已处理</p>
          <p className="metric-value text-green-500">{alerts.filter(a => a.ack).length}</p>
        </div>
        <div className="dashboard-card">
          <p className="metric-label">严重告警</p>
          <p className="metric-value text-red-600">{alerts.filter(a => a.severity === 'critical').length}</p>
        </div>
      </div>

      <div className="dashboard-card">
        <h3 className="text-lg font-semibold mb-4">告警列表</h3>
        <div className="space-y-3">
          {alerts.map((alert) => {
            const config = severityConfig[alert.severity]
            const Icon = config.icon
            return (
              <div
                key={alert.id}
                className={`flex items-center justify-between p-4 rounded-lg border ${
                  alert.ack ? 'bg-gray-50 border-gray-200' : 'bg-white border-gray-200'
                }`}
              >
                <div className="flex items-center gap-4">
                  <div className={`p-2 rounded-lg ${config.bg}`}>
                    <Icon className={config.color} size={20} />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h4 className="font-semibold text-gray-900">{alert.device}</h4>
                      <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                        alert.severity === 'critical' ? 'bg-red-100 text-red-600' : 'bg-yellow-100 text-yellow-600'
                      }`}>
                        {alert.severity === 'critical' ? '严重' : '警告'}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mt-1">{alert.message}</p>
                    <div className="flex gap-4 mt-2 text-xs text-gray-400">
                      <span>当前值: {alert.value}</span>
                      <span>阈值: {alert.threshold}</span>
                      <span>{alert.time}</span>
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-3">
                  {alert.ack ? (
                    <span className="text-sm text-green-600 flex items-center gap-1">
                      <CheckCircle size={14} /> 已处理
                    </span>
                  ) : (
                    <button
                      onClick={() => handleAck(alert.id)}
                      className="btn-outline text-sm"
                    >
                      确认处理
                    </button>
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
