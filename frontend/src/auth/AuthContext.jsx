import { createContext, useContext, useState } from 'react'
import { login as loginRequest, logout as logoutRequest } from '../api/authApi'

const AuthContext = createContext()

// Global auth state provider shared across all pages (Admin, Praticien, Patient)
export function AuthProvider({ children }) {
    const [user, setUser] = useState(() => JSON.parse(sessionStorage.getItem('user')))

    async function login(identifiant, motDePasse) {
        const loggedUser = await loginRequest(identifiant, motDePasse)
        setUser(loggedUser)
        sessionStorage.setItem('user', JSON.stringify(loggedUser))
        return loggedUser
    }

    function logout() {
        logoutRequest() // Also remove JWT token from localStorage
        setUser(null)
        sessionStorage.removeItem('user')
    }

    return (
        <AuthContext.Provider value={{ user, login, logout }}>
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth() {
    return useContext(AuthContext)
}