import { createContext, useContext, useState } from 'react'
import { login as loginRequest } from '../api/authApi'

const AuthContext = createContext()

export function AuthProvider({ children }) {
    const [user, setUser] = useState(() => JSON.parse(sessionStorage.getItem('user')))

    async function login(identifiant, motDePasse) {
        const loggedUser = await loginRequest(identifiant, motDePasse) // throws an error if wrong
        setUser(loggedUser)
        sessionStorage.setItem('user', JSON.stringify(loggedUser))
        return loggedUser
    }

    function logout() {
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
