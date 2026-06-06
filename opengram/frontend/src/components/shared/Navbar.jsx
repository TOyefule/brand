import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../../store/authStore'

export default function Navbar() {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()

  function handleLogout() {
    logout()
    navigate('/login')
  }

  return (
    <header className="fixed top-0 inset-x-0 z-40 bg-white border-b border-gray-200 h-14">
      <div className="max-w-screen-md mx-auto px-4 h-full flex items-center justify-between">
        <Link to="/" className="text-xl font-bold tracking-tight text-gray-900 font-serif italic">
          OpenGram
        </Link>

        <nav className="flex items-center gap-4">
          <Link to="/" title="Feed">
            <svg className="w-6 h-6 text-gray-700 hover:text-gray-900" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M3 9.75L12 3l9 6.75V21H15v-6H9v6H3V9.75z" />
            </svg>
          </Link>
          <Link to="/upload" title="New post">
            <svg className="w-6 h-6 text-gray-700 hover:text-gray-900" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
              <rect x="3" y="3" width="18" height="18" rx="2" />
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v8M8 12h8" />
            </svg>
          </Link>
          <Link to="/direct" title="Messages">
            <svg className="w-6 h-6 text-gray-700 hover:text-gray-900" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z" />
            </svg>
          </Link>
          {user && (
            <Link to={`/${user.username}`} title="Profile">
              {user.avatarUrl
                ? <img src={user.avatarUrl} alt="" className="w-7 h-7 rounded-full object-cover border" />
                : <div className="w-7 h-7 rounded-full bg-gray-300 flex items-center justify-center text-xs font-bold text-gray-600">
                    {user.username[0].toUpperCase()}
                  </div>
              }
            </Link>
          )}
          <button onClick={handleLogout} title="Log out" className="text-gray-500 hover:text-gray-900 text-sm">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" strokeWidth={2} viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h6a2 2 0 012 2v1" />
            </svg>
          </button>
        </nav>
      </div>
    </header>
  )
}
