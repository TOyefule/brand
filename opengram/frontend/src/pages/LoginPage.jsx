import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { login } from '../api/auth'
import { useAuthStore } from '../store/authStore'

export default function LoginPage() {
  const [form, setForm] = useState({ usernameOrEmail: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const setAuth = useAuthStore(s => s.setAuth)
  const navigate = useNavigate()

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      const { token, user } = await login(form)
      setAuth(token, user)
      navigate('/')
    } catch (err) {
      setError(err.response?.data?.error ?? 'Login failed. Check your credentials.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm">
        <div className="bg-white border border-gray-200 rounded-lg p-8 mb-3">
          <h1 className="text-4xl font-bold italic text-center mb-8 font-serif">OpenGram</h1>
          {error && <p className="text-red-500 text-sm text-center mb-4">{error}</p>}
          <form onSubmit={handleSubmit} className="space-y-3">
            <input
              type="text"
              placeholder="Username or email"
              value={form.usernameOrEmail}
              onChange={e => setForm(f => ({ ...f, usernameOrEmail: e.target.value }))}
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded bg-gray-50 focus:outline-none focus:border-gray-400"
              required
            />
            <input
              type="password"
              placeholder="Password"
              value={form.password}
              onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded bg-gray-50 focus:outline-none focus:border-gray-400"
              required
            />
            <button
              type="submit"
              disabled={loading}
              className="w-full py-2 rounded bg-blue-500 text-white text-sm font-semibold hover:bg-blue-600 disabled:opacity-60"
            >
              {loading ? 'Logging in…' : 'Log in'}
            </button>
          </form>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-4 text-center text-sm">
          Don't have an account?{' '}
          <Link to="/register" className="text-blue-500 font-semibold">Sign up</Link>
        </div>
      </div>
    </div>
  )
}
