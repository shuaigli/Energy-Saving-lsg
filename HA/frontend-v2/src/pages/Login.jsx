import React, { useState } from 'react'
import { Lock, User, LogIn, Zap, Droplets } from 'lucide-react'

// 默认账号（演示用途，前端校验）
const DEFAULT_USER = 'admin'
const DEFAULT_PASS = 'Abcd@1234'

export default function Login({ onLogin }) {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')

    // 模拟登录校验延迟
    setTimeout(() => {
      if (username === DEFAULT_USER && password === DEFAULT_PASS) {
        onLogin(username)
      } else {
        setError('账号或密码错误，请重试')
        setLoading(false)
      }
    }, 500)
  }

  return (
    <div className="h-screen w-full flex items-center justify-center bg-grid relative overflow-hidden"
      style={{ background: '#060d1a' }}>
      {/* 背景光晕装饰 */}
      <div className="absolute w-[600px] h-[600px] rounded-full opacity-20"
        style={{ background: 'radial-gradient(circle, rgba(59,130,246,0.4) 0%, transparent 70%)', left: '10%', top: '-20%' }} />
      <div className="absolute w-[500px] h-[500px] rounded-full opacity-10"
        style={{ background: 'radial-gradient(circle, rgba(6,182,212,0.4) 0%, transparent 70%)', right: '8%', bottom: '-15%' }} />

      {/* 登录卡片 */}
      <div className="card-tech relative z-10 w-[400px] p-8"
        style={{ background: 'linear-gradient(180deg, rgba(14,28,52,0.95) 0%, rgba(10,20,40,0.92) 100%)' }}>
        <div className="card-corner" />

        {/* 标题 */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center gap-2 mb-3">
            <Zap size={26} className="text-blue-400" />
            <span className="text-2xl font-bold text-white tracking-wide">智慧小店</span>
          </div>
          <p className="text-xs text-slate-400 tracking-widest">AI 省电省水系统 v2.0</p>
        </div>

        {/* 表单 */}
        <form onSubmit={handleSubmit} className="space-y-5">
          <div>
            <label className="flex items-center gap-2 text-xs text-slate-400 mb-2">
              <User size={13} />
              账号
            </label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="请输入账号"
              className="w-full h-10 px-3 rounded bg-[#0a1428] border border-blue-500/20 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-blue-500/60 focus:shadow-[0_0_12px_rgba(59,130,246,0.15)] transition-all"
              autoComplete="username"
            />
          </div>

          <div>
            <label className="flex items-center gap-2 text-xs text-slate-400 mb-2">
              <Lock size={13} />
              密码
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="请输入密码"
              className="w-full h-10 px-3 rounded bg-[#0a1428] border border-blue-500/20 text-sm text-slate-200 placeholder-slate-500 focus:outline-none focus:border-blue-500/60 focus:shadow-[0_0_12px_rgba(59,130,246,0.15)] transition-all"
              autoComplete="current-password"
            />
          </div>

          {/* 错误提示 */}
          {error && (
            <div className="text-xs text-red-400 bg-red-500/10 border border-red-500/20 rounded px-3 py-2">
              {error}
            </div>
          )}

          {/* 登录按钮 */}
          <button
            type="submit"
            disabled={loading || !username || !password}
            className="w-full h-11 rounded flex items-center justify-center gap-2 text-sm font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            style={{
              background: 'linear-gradient(135deg, rgba(59,130,246,0.85), rgba(6,182,212,0.75))',
              color: '#fff',
              boxShadow: '0 0 20px rgba(59,130,246,0.25)',
            }}
          >
            <LogIn size={16} />
            {loading ? '登录中...' : '登 录'}
          </button>
        </form>

        {/* 底部提示 */}
        <div className="mt-8 pt-5 border-t border-blue-500/10 text-center">
          <p className="text-xs text-slate-500">
            <Droplets size={11} className="inline mr-1 text-cyan-400" />
            智慧小店 · 省电省水 · 智能闭环
          </p>
        </div>
      </div>
    </div>
  )
}
