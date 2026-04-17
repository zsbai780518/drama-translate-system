import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from 'antd'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import VideoUpload from './pages/VideoUpload'
import VideoList from './pages/VideoList'
import { useAuthStore } from './stores/auth'

const { Content } = Layout

// 需要认证的路由包装
function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore()
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  return <>{children}</>
}

// 主布局
function MainLayout({ children }: { children: React.ReactNode }) {
  const { user, logout } = useAuthStore()

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Layout.Header style={{ 
        display: 'flex', 
        alignItems: 'center', 
        justifyContent: 'space-between',
        background: '#fff',
        padding: '0 24px',
      }}>
        <h1 style={{ fontSize: '20px', margin: 0 }}>🎬 短剧多语种翻译系统</h1>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
          <span>欢迎，{user?.email}</span>
          <a onClick={logout}>退出登录</a>
        </div>
      </Layout.Header>
      <Layout.Content style={{ padding: '24px', background: '#f0f2f5' }}>
        {children}
      </Layout.Content>
    </Layout>
  )
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <MainLayout>
                <Dashboard />
              </MainLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/upload"
          element={
            <ProtectedRoute>
              <MainLayout>
                <VideoUpload />
              </MainLayout>
            </ProtectedRoute>
          }
        />
        <Route
          path="/videos"
          element={
            <ProtectedRoute>
              <MainLayout>
                <VideoList />
              </MainLayout>
            </ProtectedRoute>
          }
        />
      </Routes>
    </BrowserRouter>
  )
}

export default App
