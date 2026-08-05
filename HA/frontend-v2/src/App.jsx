import React, { useState, useEffect } from 'react'
import { Routes, Route, NavLink } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Strategy from './pages/Strategy'
import Prediction from './pages/Prediction'
import Devices from './pages/Devices'
import Alerts from './pages/Alerts'
import Reports from './pages/Reports'
import Login from './pages/Login'
import {
  LayoutDashboard, Zap, TrendingUp, Cpu, Bell, FileText, LogOut,
} from 'lucide-react'

const navItems = [
  { path: '/', label: '仪表盘', icon: LayoutDashboard },
  { path: '/strategy', label: '策略中心', icon: Zap },
  { path: '/prediction', label: '预测分析', icon: TrendingUp },
  { path: '/devices', label: '设备监控', icon: Cpu },
  { path: '/alerts', label: '告警中心', icon: Bell },
  { path: '/reports', label: '省钱报告', icon: FileText },
]

// 会话存储键
const SESSION_KEY = 'smartshop_auth'

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false)
  const [username, setUsername] = useState('')

  // 启动时恢复会话
  useEffect(() => {
    try {
      const saved = localStorage.getItem(SESSION_KEY)
      if (saved) {
        setIsLoggedIn(true)
        setUsername(saved)
      }
    } catch (e) {
      // localStorage 不可用时忽略
    }
  }, [])

  // 未登录 → 显示登录页
  if (!isLoggedIn) {
    return <Login onLogin={(u) => { setIsLoggedIn(true); setUsername(u); try { localStorage.setItem(SESSION_KEY, u) } catch (e) {} }} />
  }

  const handleLogout = () => {
    setIsLoggedIn(false)
    setUsername('')
    try { localStorage.removeItem(SESSION_KEY) } catch (e) {}
  }

  return (
    <div className="h-screen flex flex-col bg-dark-950 text-slate-300 overflow-hidden">
      {/* ====== 顶部导航栏 ====== */}
      <header className="top-nav flex-shrink-0 h-14 flex items-center justify-between px-6 z-20"
        style={{
          background: 'linear-gradient(180deg, rgba(8,18,36,0.98) 0%, rgba(10,22,40,0.92) 100%)',
          borderBottom: '1px solid rgba(59,130,246,0.18)',
        }}>
        {/* 左侧 */}
        <div className="flex items-center gap-4 w-72">
          <div className="flex items-center gap-2">
            <span className="text-xl">⚡</span>
            <span className="text-base font-bold text-white tracking-wide">智慧小店</span>
          </div>
          <span className="text-xs text-slate-500 border-l border-slate-700 pl-3">AI省电省水 v2.0</span>
        </div>

        {/* 中间 - 页面切换标签 */}
        <nav className="flex items-center gap-1">
          {navItems.map(({ path, label, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              end={path === '/'}
              className={({ isActive }) =>
                `flex items-center gap-1.5 px-4 py-1.5 rounded text-xs font-medium transition-all duration-200 ${
                  isActive
                    ? 'bg-gradient-to-r from-blue-600/30 to-cyan-600/20 text-blue-300 border border-blue-500/30'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-white/5 border border-transparent'
                }`
              }
            >
              <Icon size={14} />
              {label}
            </NavLink>
          ))}
        </nav>

        {/* 右侧 - 状态信息 */}
        <div className="flex items-center gap-4 w-72 justify-end">
          <div className="flex items-center gap-2 text-xs text-slate-400">
            <span className="dot-live" />
            系统运行中
          </div>
          <span className="text-xs text-slate-500">
            {new Date().toLocaleDateString('zh-CN', { year:'numeric', month:'2-digit', day:'2-digit' })}
          </span>
          <button
            onClick={handleLogout}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded text-xs text-slate-400 border border-slate-600/40 hover:text-red-400 hover:border-red-500/40 hover:bg-red-500/5 transition-all"
            title="退出登录"
          >
            <LogOut size={13} />
            退出
          </button>
        </div>
      </header>

      {/* ====== 主内容区 ====== */}
      <main className="flex-1 overflow-hidden bg-grid">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/strategy" element={<Strategy />} />
          <Route path="/prediction" element={<Prediction />} />
          <Route path="/devices" element={<Devices />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/reports" element={<Reports />} />
        </Routes>
      </main>
    </div>
  )
}
