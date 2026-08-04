import React from 'react'
import { Power, Thermometer, Droplets } from 'lucide-react'

const devices = [
  { id: 'ice_maker_01', name: '制冰机', type: 'power', power: 1200, state: 'on', stateLabel: '运行中', tagClass: 'tag-on', icon: Power },
  { id: 'ac_01', name: '大厅空调', type: 'power', power: 2800, state: 'on', stateLabel: '运行中', tagClass: 'tag-on', temperature: 26, icon: Thermometer },
  { id: 'ac_02', name: '后厨空调', type: 'power', power: 1800, state: 'on', stateLabel: '运行中', tagClass: 'tag-on', temperature: 26, icon: Thermometer },
  { id: 'lighting_01', name: '大厅照明', type: 'power', power: 350, state: 'on', stateLabel: '运行中', tagClass: 'tag-on', icon: Power },
  { id: 'boiler_01', name: '开水器', type: 'power', power: 800, state: 'standby', stateLabel: '待机', tagClass: 'tag-warn', icon: Power },
  { id: 'water_valve_main', name: '主水阀', type: 'water', flow: 25, state: 'normal', stateLabel: '正常', tagClass: 'tag-info', icon: Droplets },
  { id: 'water_valve_ice', name: '制冰机水阀', type: 'water', flow: 8, state: 'offpeak', stateLabel: '错峰运行', tagClass: 'tag-info', icon: Droplets },
]

export default function Devices() {
  return (
    <div className="h-full overflow-auto p-6">
      <div className="mb-5">
        <h2 className="text-lg font-bold text-white mb-1">设备实时监控</h2>
        <p className="text-xs text-slate-500">店铺设备状态与实时数据采集</p>
      </div>

      <div className="grid grid-cols-2 gap-5">
        {devices.map((d) => {
          const Icon = d.icon
          return (
            <div key={d.id} className="card-tech p-5">
              <div className="card-corner" />
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-lg bg-dark-800 flex items-center justify-center border border-slate-700/50">
                    <Icon size={18} className="text-slate-400" />
                  </div>
                  <div>
                    <div className="text-sm font-semibold text-white">{d.name}</div>
                    <div className="text-xs text-slate-600">{d.id}</div>
                  </div>
                </div>
                <span className={`tag ${d.tagClass}`}>{d.stateLabel}</span>
              </div>

              <div className="grid grid-cols-2 gap-4">
                {d.type === 'power' && (
                  <>
                    <div className="bg-dark-800/50 rounded p-3">
                      <div className="text-xs text-slate-500 mb-1">实时功率</div>
                      <div className="num-xl num-blue text-xl">{d.power} <span className="text-xs text-slate-500 font-normal">W</span></div>
                    </div>
                    <div className="bg-dark-800/50 rounded p-3">
                      <div className="text-xs text-slate-500 mb-1">今日用电</div>
                      <div className="num-xl num-green text-xl">{(d.power * 0.8 / 1000).toFixed(1)} <span className="text-xs text-slate-500 font-normal">kWh</span></div>
                    </div>
                  </>
                )}
                {d.type === 'water' && (
                  <>
                    <div className="bg-dark-800/50 rounded p-3">
                      <div className="text-xs text-slate-500 mb-1">实时流量</div>
                      <div className="num-xl num-blue text-xl">{d.flow} <span className="text-xs text-slate-500 font-normal">L/min</span></div>
                    </div>
                    <div className="bg-dark-800/50 rounded p-3">
                      <div className="text-xs text-slate-500 mb-1">今日用水</div>
                      <div className="num-xl num-green text-xl">{(d.flow * 0.6).toFixed(1)} <span className="text-xs text-slate-500 font-normal">m³</span></div>
                    </div>
                  </>
                )}
              </div>

              {d.temperature && (
                <div className="mt-4 pt-3 border-t border-slate-700/50 flex items-center justify-between">
                  <span className="text-xs text-slate-500">目标温度</span>
                  <span className="num-xl num-orange text-lg">{d.temperature}°C</span>
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
