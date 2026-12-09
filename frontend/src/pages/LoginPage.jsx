import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { Cross, CircleAlert } from 'lucide-react'
import { useAuth } from '../auth/AuthContext'
import { ROLE_HOME } from '../config/roles'

export default function LoginPage() {
    const { user, login } = useAuth()
    const navigate = useNavigate()

    // What the person typed + state of the form
    const [identifiant, setIdentifiant] = useState('')
    const [motDePasse, setMotDePasse] = useState('')
    const [error, setError] = useState('')
    const [loading, setLoading] = useState(false)

    // Already logged in? Go straight to your page.
    if (user) {
        return <Navigate to={ROLE_HOME[user.role]} replace />
    }

    async function handleSubmit(event) {
        event.preventDefault() // do not reload the page
        setError('')
        setLoading(true)

        try {
            const loggedUser = await login(identifiant, motDePasse)
            navigate(ROLE_HOME[loggedUser.role])
        } catch (err) {
            setError(err.message)
        }

        setLoading(false)
    }

    return (
        <div className="login-page">
            <form className="card login-card" onSubmit={handleSubmit}>
                <div className="login-header">
                    <div className="logo-box logo-box-big">
                        <Cross size={24} />
                    </div>
                    <div>
                        <h1>Parcours de soins</h1>
                        <p>Planification hospitalière ambulatoire</p>
                    </div>
                </div>

                {/* Show the error only if there is one */}
                {error && (
                    <div className="error-box">
                        <CircleAlert size={16} />
                        <span>{error}</span>
                    </div>
                )}

                <div className="login-fields">
                    <div>
                        <label className="label">Identifiant</label>
                        <input
                            type="text"
                            className="input"
                            placeholder="ex. s.laurent ou PAT-001"
                            value={identifiant}
                            onChange={(e) => setIdentifiant(e.target.value)}
                            required
                        />
                    </div>

                    <div>
                        <label className="label">Mot de passe</label>
                        <input
                            type="password"
                            className="input"
                            value={motDePasse}
                            onChange={(e) => setMotDePasse(e.target.value)}
                            required
                        />
                    </div>

                    <button type="submit" className="btn btn-primary btn-full" disabled={loading}>
                        {loading ? 'Connexion...' : 'Se connecter'}
                    </button>
                </div>
            </form>

            <p className="login-note">Les comptes sont créés par l'administrateur.</p>

            {/* DELETE DELETE DELETE */}
            {import.meta.env.DEV && (
                <p className="login-test-accounts">
                    Test : admin / hash_admin_123 - dr_test /test - prat01 / hash_prat_01
                </p>
            )}
        </div>
    )
}
