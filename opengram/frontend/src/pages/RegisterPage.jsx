import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { register } from '../api/auth'
import { useAuthStore } from '../store/authStore'

export default function RegisterPage() {
  const [form, setForm] = useState({ username: '', email: '', password: '' })
  const [errors, setErrors] = useState({})
  const [loading, setLoading] = useState(false)
  const setAuth = useAuthStore(s => s.setAuth)
  const navigate = useNavigate()

  function validate() {
    const e = {}
    if (!/^[a-zA-Z0-9_]{3,30}$/.test(form.username))
      e.username = 'Alphanumeric and underscores, 3-30 chars'
    if (!form.email.includes('@')) e.email = 'Enter a valid email'
    if (form.password.length < 8) e.password = 'Minimum 8 characters'
    setErrors(e)
    return Object.keys(e).length === 0
  }

  async function handleSubmit(e) {
    e.preventDefault()
    if (!validate()) return
    setLoading(true)
    try {
      const { token, user } = await register(form)
      setAuth(token, user)
      navigate('/')
    } catch (err) {
      setErrors({ general: err.response?.data?.error ?? 'Registration failed.' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm">
        <div className="bg-white border border-gray-200 rounded-lg p-8 mb-3">
          <h1 className="text-4xl font-bold italic text-center mb-2 font-serif">OpenGram</h1>
          <p className="text-center text-gray-500 text-sm mb-6">Sign up to see photos from your friends.</p>
          {errors.general && <p className="text-red-500 text-sm text-center mb-3">{errors.general}</p>}
          <form onSubmit={handleSubmit} className="space-y-3">
            {[
              { key: 'email', type: 'email', placeholder: 'Email' },
              { key: 'username', type: 'text', placeholder: 'Username' },
              { key: 'password', type: 'password', placeholder: 'Password' },
            ].map(({ key, type, placeholder }) => (
              <div key={key}>
                <input
                  type={type}
                  placeholder={placeholder}
                  value={form[key]}
                  onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))}
                  className={`w-full px-3 py-2 text-sm border rounded bg-gray-50 focus:outline-none ${errors[key] ? 'border-red-400' : 'border-gray-300 focus:border-gray-400'}`}
                  required
                />
                {errors[key] && <p className="text-red-500 text-xs mt-1">{errors[key]}</p>}
              </div>
            ))}
            <button
              type="submit"
              disabled={loading}
              className="w-full py-2 rounded bg-blue-500 text-white text-sm font-semibold hover:bg-blue-600 disabled:opacity-60"
            >
              {loading ? 'Creating account…' : 'Sign up'}
            </button>
          </form>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-4 text-center text-sm">
          Have an account?{' '}
          <Link to="/login" className="text-blue-500 font-semibold">Log in</Link>
        </div>
      </div>
    </div>
  )
}
