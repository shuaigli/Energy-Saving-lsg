import React, { useEffect, useState } from 'react'
import { Power, PowerOff, Thermometer, Droplets } from 'lucide-react'
import { fetchDevices } from '../services/api'

const mockDevices = [
  { id: 'ice_maker_01', name: '制冰机', type: 'power', power: 1200, state: 'on', icon: Power },
  { id: 'ac_01', name: '大厅空调', type: 'power', power: 2800, state: 'on', temperature: 26, icon: Thermometer },
  { id: 'ac_02', name: '后厨空调', type: 'power', power: 1800, state: 'on', temperature: 26, icon: Thermometer },
  { id: 'lighting_01', name: '大厅照明', type: 'power', power: 350, state: 'on', icon: Power },
  { id: 'boiler_01', name: '开水器', type: 'power', power: 800, state: 'standby', icon: PowerOff },
  { id: 'water_valve_main', name: '主水阀', type: 'water', flow: 25, state: 'normal', icon: Droplets },
  { id: 'water_valve_ice', name: '制冰机水阀', type: 'water', flow: 8, state: 'offpeak', icon: Droplets },
]

export default function Devices() {
  const [devices] = useState(mockDevices)

  const stateColors = {
    on: 'bg-green-100 text-green-700',
    off: 'bg-gray-100 text-gray-500',
    standby: 'bg-yellow-100 text-yellow-700',
    normal: 'bg-blue-100 text-blue-700',
    offpeak: 'bg-purple-100 text-purple-700',
  }

  const stateLabels = {
    on: '运行中',
    off: '已关闭',
    standby: '待机',
    normal: '正常',
    offpeak: '错峰运行',
  }

  return (
    <div className="p-8">
      <h2 className="text-2xl font-bold text-gray-900 mb-2">设备实时监控</h2>
      <p className="text-gray-500 mb-6">店铺设备状态与实时数据</p>

      <div className="grid grid-cols-2 gap-6">
        {devices.map((device) => {
          const Icon = device.icon
          return (
            <div key={device.id} className="dashboard-card">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-gray-100 rounded-lg">
                    <Icon size={20} className="text-gray-600" />
                  </div>
                  <div>
                    <h3 className="font-semibold text-gray-900">{device.name}</h3>
                    <p className="text-xs text-gray-400">{device.id}</p>
                  </div>
                </div>
                <span className={`px-2 py-1 rounded-full text-xs font-medium ${stateColors[device.state]}`}>
                  {stateLabels[device.state]}
                </span>
              </div>

              <div className="grid grid-cols-2 gap-4">
                {device.type === 'power' && (
                  <>
                    <div>
                      <p className="text-xs text-gray-500">实时功率</p>
                      <p className="text-xl font-bold text-gray-900">{device.power} W</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">今日用电</p>
                      <p className="text-xl font-bold text-gray-900">
                        {(device.power * 0.8 / 1000).toFixed(1)} kWh
                      </p>
                    </div>
                  </>
                )}
                {device.type === 'water' && (
                  <>
                    <div>
                      <p className="text-xs text-gray-500">实时流量</p>
                      <p className="text-xl font-bold text-gray-900">{device.flow} L/min</p>
                    </div>
                    <div>
                      <p className="text-xs text-gray-500">今日用水</p>
                      <p className="text-xl font-bold text-gray-900">
                        {(device.flow * 0.6).toFixed(1)} m³
                      </p>
                    </div>
                  </>
                )}
              </div>

              {device.temperature && (
                <div className="mt-3 pt-3 border-t">
                  <p className="text-xs text-gray-500">目标温度</p>
                  <p className="text-lg font-semibold text-gray-900">{device.temperature}°C</p>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
