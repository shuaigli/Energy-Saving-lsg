import React, { useEffect, useState } from 'react'
import ReactECharts from 'echarts-for-react'
import { fetchDashboard } from '../services/api'

export default function Dashboard() {
  const [data, setData] = useState(null)

  useEffect(() => { fetchDashboard().then(setData).catch(() => {}) }, [])

  // 24h 功率对比曲线
  const powerChartOpt = {
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(8,18,36,0.9)', borderColor: 'rgba(59,130,246,0.3)', textStyle: { color: '#c8d6e5', fontSize: 11 } },
    legend: { data: ['优化前', '优化后'], textStyle: { color: '#94a3b8', fontSize: 11 }, top: 0, right: 0 },
    grid: { top: 35, right: 20, bottom: 25, left: 45 },
    xAxis: {
      type: 'category',
      data: ['00:00','02:00','04:00','06:00','08:00','10:00','12:00','14:00','16:00','18:00','20:00','22:00'],
      axisLine: { lineStyle: { color: 'rgba(59,130,246,0.15)' } },
      axisLabel: { color: '#64748b', fontSize: 10 },
    },
    yAxis: {
      type: 'value', name: 'kW', nameTextStyle: { color: '#64748b', fontSize: 10 },
      axisLine: { lineStyle: { color: 'rgba(59,130,246,0.15)' } },
      splitLine: { lineStyle: { color: 'rgba(59,130,246,0.06)' } },
      axisLabel: { color: '#64748b', fontSize: 10 },
    },
    series: [
      {
        name: '优化前', type: 'line', smooth: true, symbol: 'none',
        data: [2.6,2.3,2.0,1.8,2.2,3.5,4.8,5.5,5.8,6.0,5.6,4.8,4.2,3.8,3.5,3.2,3.0,2.8,2.6,2.4,2.5,2.7,2.8,2.6],
        lineStyle: { color: 'rgba(148,163,184,0.5)', type: 'dashed', width: 1.5 },
      },
      {
        name: '优化后', type: 'line', smooth: true, symbol: 'none',
        data: [2.2,1.9,1.6,1.4,1.8,2.8,3.8,4.4,4.6,4.8,4.5,3.8,3.4,3.0,2.8,2.6,2.4,2.2,2.1,1.9,2.0,2.2,2.2,2.1],
        lineStyle: { color: '#3b82f6', width: 2 },
        areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [{ offset: 0, color: 'rgba(59,130,246,0.15)' }, { offset: 1, color: 'rgba(59,130,246,0)' }] } },
      },
    ],
  }

  // 电量占比饼图
  const pieOpt = {
    tooltip: { trigger: 'item', backgroundColor: 'rgba(8,18,36,0.9)', borderColor: 'rgba(59,130,246,0.3)', textStyle: { color: '#c8d6e5', fontSize: 11 } },
    legend: { orient: 'vertical', right: 5, top: 'center', textStyle: { color: '#94a3b8', fontSize: 10 } },
    series: [{
      type: 'pie', radius: ['55%', '78%'], center: ['38%', '50%'], avoidLabelOverlap: false,
      itemStyle: { borderRadius: 3, borderColor: '#0a1628', borderWidth: 2 },
      label: { show: false },
      data: [
        { value: 42.8, name: '大厅空调', itemStyle: { color: '#3b82f6' } },
        { value: 27.6, name: '制冰机',   itemStyle: { color: '#06b6d4' } },
        { value: 18.4, name: '后厨空调', itemStyle: { color: '#8b5cf6' } },
        { value: 7.2,  name: '开水器',   itemStyle: { color: '#f59e0b' } },
        { value: 4.0,  name: '照明',     itemStyle: { color: '#34d399' } },
      ],
    }],
  }

  // 本周省电趋势
  const weekOpt = {
    tooltip: { trigger: 'axis', backgroundColor: 'rgba(8,18,36,0.9)', borderColor: 'rgba(59,130,246,0.3)', textStyle: { color: '#c8d6e5', fontSize: 11 } },
    grid: { top: 10, right: 20, bottom: 25, left: 40 },
    xAxis: {
      type: 'category', data: ['周一','周二','周三','周四','周五','周六','周日'],
      axisLine: { lineStyle: { color: 'rgba(59,130,246,0.15)' } },
      axisLabel: { color: '#64748b', fontSize: 10 },
    },
    yAxis: [
      { type: 'value', name: 'kWh', nameTextStyle: { color: '#64748b', fontSize: 10 },
        splitLine: { lineStyle: { color: 'rgba(59,130,246,0.06)' } },
        axisLabel: { color: '#64748b', fontSize: 10 } },
    ],
    series: [{
      type: 'bar', barWidth: 16, data: [14.5,15.2,16.8,14.9,15.5,18.2,17.1],
      itemStyle: { borderRadius: [3,3,0,0], color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
        colorStops: [{ offset: 0, color: '#3b82f6' }, { offset: 1, color: 'rgba(59,130,246,0.3)' }] } },
    }],
  }

  const devices = [
    { name: '制冰机',   power: 1200, state: 'on', stateLabel: '运行中', tagClass: 'tag-on' },
    { name: '大厅空调', power: 2800, state: 'on', stateLabel: '运行中', tagClass: 'tag-on' },
    { name: '后厨空调', power: 1800, state: 'on', stateLabel: '运行中', tagClass: 'tag-on' },
    { name: '大厅照明', power: 350,  state: 'on', stateLabel: '运行中', tagClass: 'tag-on' },
    { name: '开水器',   power: 800,  state: 'standby', stateLabel: '待机', tagClass: 'tag-warn' },
    { name: '主水阀',   power: 0,    state: 'normal', stateLabel: '正常', tagClass: 'tag-info' },
  ]

  const alerts = [
    { id: 1, severity: 'warn',  device: '大厅空调', msg: '功率异常突增', time: '14:32' },
    { id: 2, severity: 'error', device: '主水阀',   msg: '疑似漏水告警', time: '10:15' },
    { id: 3, severity: 'warn',  device: '制冰机',   msg: '功率异常下降', time: '03:45' },
  ]

  return (
    <div className="h-full flex gap-3 p-3">

      {/* ========== 左侧面板 ========== */}
      <aside className="w-72 flex-shrink-0 flex flex-col gap-3">
        {/* 店铺信息卡 */}
        <div className="card-tech p-4">
          <div className="card-corner" />
          <div className="title-bar">店铺概览</div>
          <div className="flex items-center gap-3 mb-3">
            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-blue-600/30 to-cyan-600/20 border border-blue-500/20 flex items-center justify-center text-lg">🏪</div>
            <div>
              <div className="text-sm font-semibold text-white">智慧小店</div>
              <div className="text-xs text-slate-500">商业用电 · 日均3000kWh</div>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <div className="bg-dark-800/60 rounded p-2.5 text-center">
              <div className="num-xl num-blue text-xl">94.2%</div>
              <div className="metric-label-tech">预测精度</div>
            </div>
            <div className="bg-dark-800/60 rounded p-2.5 text-center">
              <div className="num-xl num-green text-xl">8台</div>
              <div className="metric-label-tech">在线设备</div>
            </div>
          </div>
        </div>

        {/* 今日指标 */}
        <div className="card-tech p-4 flex-1">
          <div className="card-corner" />
          <div className="title-bar">今日实时指标</div>
          <div className="space-y-3">
            {[
              { label: '今日省电', value: '15.2 kWh', sub: '-18.5% vs 昨日', color: 'green' },
              { label: '今日省水', value: '0.8 m³',   sub: '-12.0% vs 昨日', color: 'blue' },
              { label: '今日省钱', value: '¥18.50',   sub: '累计节省 ¥892',  color: 'orange' },
            ].map((item) => (
              <div key={item.label} className="bg-dark-800/40 rounded p-3">
                <div className="text-xs text-slate-500 mb-1">{item.label}</div>
                <div className={`num-xl text-xl num-${item.color}`}>{item.value}</div>
                <div className="text-xs text-slate-600 mt-0.5">{item.sub}</div>
              </div>
            ))}
          </div>

          {/* 等值换算 */}
          <div className="mt-3 bg-dark-800/30 rounded p-3 flex items-center gap-3">
            <span className="text-lg">🧋</span>
            <div>
              <div className="text-xs text-slate-500">今日省了</div>
              <div className="num-xl num-orange text-lg">1.2 杯奶茶</div>
            </div>
            <span className="ml-auto text-lg">🌿</span>
            <div>
              <div className="text-xs text-slate-500">碳减排</div>
              <div className="num-xl num-green text-lg">11.9 kg</div>
            </div>
          </div>
        </div>
      </aside>

      {/* ========== 中间主区 ========== */}
      <section className="flex-1 flex flex-col gap-3 min-w-0">
        {/* 四指标卡 */}
        <div className="grid grid-cols-4 gap-3">
          {[
            { label: '总功率',   value: '4.85', unit: 'kW', change: '-18.5%', color: 'blue', icon: '⚡' },
            { label: '今日用电', value: '116.4', unit: 'kWh', change: '-15.2%', color: 'green', icon: '📊' },
            { label: '设备在线', value: '8/8',  unit: '台',  change: '100%',  color: 'white', icon: '🖥️' },
            { label: '本月节省', value: '¥892', unit: '',  change: '+12%',  color: 'orange', icon: '💰' },
          ].map((m) => (
            <div key={m.label} className="card-tech p-4">
              <div className="card-corner" />
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs text-slate-500">{m.label}</span>
                <span className="text-sm">{m.icon}</span>
              </div>
              <div className={`num-xl num-${m.color}`}>{m.value}<span className="text-sm font-normal text-slate-500 ml-1">{m.unit}</span></div>
              <div className="text-xs text-slate-600 mt-1">{m.change}</div>
            </div>
          ))}
        </div>

        {/* 图表区 */}
        <div className="grid grid-cols-3 gap-3 flex-1 min-h-0">
          <div className="col-span-2 card-tech p-4 flex flex-col min-h-0">
            <div className="card-corner" />
            <div className="title-bar">24小时功率对比曲线</div>
            <div className="flex-1 min-h-0">
              <ReactECharts option={powerChartOpt} style={{ height: '100%' }} />
            </div>
          </div>

          <div className="card-tech p-4 flex flex-col min-h-0">
            <div className="card-corner" />
            <div className="title-bar">设备用电占比</div>
            <div className="flex-1 min-h-0">
              <ReactECharts option={pieOpt} style={{ height: '100%' }} />
            </div>
          </div>
        </div>

        {/* 底部：周趋势 + 设��状态 */}
        <div className="grid grid-cols-2 gap-3" style={{ height: '160px' }}>
          <div className="card-tech p-4 flex flex-col min-h-0">
            <div className="card-corner" />
            <div className="title-bar">本周省电趋势</div>
            <div className="flex-1 min-h-0">
              <ReactECharts option={weekOpt} style={{ height: '100%' }} />
            </div>
          </div>

          <div className="card-tech p-4 flex flex-col min-h-0">
            <div className="card-corner" />
            <div className="title-bar">设备运行状态</div>
            <div className="flex-1 overflow-auto">
              <table className="tbl-tech">
                <thead><tr><th>设备</th><th>功率</th><th>状态</th></tr></thead>
                <tbody>
                  {devices.map((d) => (
                    <tr key={d.name}>
                      <td className="text-slate-300">{d.name}</td>
                      <td>{d.power > 0 ? `${d.power}W` : '-'}</td>
                      <td><span className={`tag ${d.tagClass}`}>{d.stateLabel}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </section>

      {/* ========== 右侧面板 ========== */}
      <aside className="w-72 flex-shrink-0 flex flex-col gap-3">
        {/* 告警列表 */}
        <div className="card-tech p-4">
          <div className="card-corner" />
          <div className="title-bar">实时告警</div>
          <div className="space-y-2">
            {alerts.map((a) => (
              <div key={a.id} className="bg-dark-800/40 rounded p-2.5 flex items-start gap-2.5">
                <span className={`mt-0.5 w-1.5 h-1.5 rounded-full flex-shrink-0 ${a.severity === 'error' ? 'bg-red-400 shadow-[0_0_6px_rgba(248,113,113,0.5)]' : 'bg-yellow-400 shadow-[0_0_6px_rgba(251,191,36,0.4)]'}`} />
                <div className="min-w-0">
                  <div className="text-xs text-slate-300 font-medium">{a.device}</div>
                  <div className="text-xs text-slate-500 truncate">{a.msg}</div>
                  <div className="text-xs text-slate-600 mt-0.5">{a.time}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* 优化建议 */}
        <div className="card-tech p-4 flex-1">
          <div className="card-corner" />
          <div className="title-bar">优化建议</div>
          <div className="space-y-2.5">
            {[
              { icon: '💡', text: '制冰机错峰策略效果显著，建议保持凌晨2-6点错峰运行' },
              { icon: '🌡️', text: '空调温度可再优化0.5°C，预计额外省电3%' },
              { icon: '📈', text: '周末客流波动大，建议动态调整策略参数' },
              { icon: '🔧', text: '开水器预热余量可降至15%，不影响使用体验' },
            ].map((item, i) => (
              <div key={i} className="flex gap-2.5 text-xs">
                <span className="flex-shrink-0 mt-0.5">{item.icon}</span>
                <span className="text-slate-400 leading-relaxed">{item.text}</span>
              </div>
            ))}
          </div>
        </div>

        {/* 系统信息 */}
        <div className="card-tech p-3">
          <div className="card-corner" />
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-500">控制模式</span>
            <span className="tag tag-info">SIMULATE</span>
          </div>
          <div className="flex items-center justify-between text-xs mt-2">
            <span className="text-slate-500">当前策略</span>
            <span className="text-blue-300 font-medium">平衡推荐</span>
          </div>
          <div className="flex items-center justify-between text-xs mt-2">
            <span className="text-slate-500">模型状态</span>
            <span className="flex items-center gap-1"><span className="dot-live" />就绪</span>
          </div>
        </div>
      </aside>

    </div>
  )
}
