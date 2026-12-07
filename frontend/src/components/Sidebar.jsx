import { NavLink, useNavigate } from 'react-router-dom'
import { Cross, LogOut } from 'lucide-react'
import { useAuth } from '../auth/AuthContext'
import { MENU } from '../config/navigation'
import { ROLE_LABELS } from '../config/roles'

export default function Sidebar() {
    const { user, logout } = useAuth()
    const navigate = useNavigate()

    // menu that matches the role of the user
    const menuItems = MENU[user.role]

    function handleLogout() {
        logout()
        navigate('/login')
    }

    return (
        <aside className="sidebar">
            <div>
                <div className="sidebar-top">
                    <div className="logo-box">
                        <Cross size={18} />
                    </div>
                    <span className="sidebar-title">Parcours de soins</span>
                </div>

                <nav className="sidebar-menu">
                    {menuItems.map((item) => (
                        <NavLink
                            key={item.to}
                            to={item.to}
                            className={({ isActive }) => (isActive ? 'menu-link active' : 'menu-link')}
                        >
                            <item.icon size={16} />
                            {item.label}
                        </NavLink>
                    ))}
                </nav>
            </div>

            <div className="sidebar-bottom">
                <div className="user-row">
                    <span className="user-name">{user.nom}</span>
                    <span className="badge badge-role">{ROLE_LABELS[user.role]}</span>
                </div>
                <button className="logout-btn" onClick={handleLogout}>
                    <LogOut size={14} />
                    Déconnexion
                </button>
            </div>
        </aside>
    )
}
