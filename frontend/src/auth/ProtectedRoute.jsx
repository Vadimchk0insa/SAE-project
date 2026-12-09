import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from './AuthContext'
import { ROLE_HOME } from '../config/roles'

// Security
export default function ProtectedRoute({ role }) {
    const { user } = useAuth()

    // Not logged in => go to login
    if (!user) {
        return <Navigate to="/login" replace />
    }
    // Logged in but wrong role -> go back to your own home page
    if (user.role !== role) {
        return <Navigate to={ROLE_HOME[user.role]} replace />
    }
    // if OK than show the page
    return <Outlet />
}
