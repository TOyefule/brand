import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'
import Navbar from './components/shared/Navbar'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import FeedPage from './pages/FeedPage'
import ProfilePage from './pages/ProfilePage'
import PostPage from './pages/PostPage'
import InboxPage from './pages/InboxPage'
import ChatPage from './pages/ChatPage'
import UploadPage from './pages/UploadPage'

function PrivateRoute({ children }) {
  const token = useAuthStore(s => s.token)
  return token ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-50">
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/*" element={
            <PrivateRoute>
              <Navbar />
              <main className="pt-14 pb-16 md:pb-0 max-w-screen-md mx-auto px-0 md:px-4">
                <Routes>
                  <Route index element={<FeedPage />} />
                  <Route path="p/:id" element={<PostPage />} />
                  <Route path="upload" element={<UploadPage />} />
                  <Route path="direct" element={<InboxPage />} />
                  <Route path="direct/:id" element={<ChatPage />} />
                  <Route path=":username" element={<ProfilePage />} />
                </Routes>
              </main>
            </PrivateRoute>
          } />
        </Routes>
      </div>
    </BrowserRouter>
  )
}
