import { Navigate, Route, Routes } from 'react-router-dom'
import { useAuth } from './auth/AuthContext'
import ProtectedRoute from './auth/ProtectedRoute'
import Layout from './components/Layout'
import { ROLE_HOME } from './config/roles'

import LoginPage from './pages/LoginPage'
import DashboardPage from './pages/DashboardPage'
import EntityPage from './pages/EntityPage'
import PlanificationPage from './pages/PlanificationPage'
import SavedPlanningsPage from './pages/SavedPlanningsPage'
import PraticienPlanningPage from './pages/PraticienPlanningPage'
import FollowUpPage from './pages/FollowUpPage'
import PatientParcoursPage from './pages/PatientParcoursPage'
import RequestPage from './pages/RequestPage'
import PreferencesPage from './pages/PreferencesPage'

export default function App() {
    const { user } = useAuth()

    return (
        <Routes>
            {/* Public page */}
            <Route path="/login" element={<LoginPage />} />

            {/* ===== ADMIN pages ===== */}
            <Route element={<ProtectedRoute role="ADMIN" />}>
                <Route element={<Layout />}>
                    <Route path="/admin/dashboard" element={<DashboardPage />} />

                    {/*  */}
                    <Route path="/admin/patients" element={<EntityPage entity="patients" />} />
                    <Route path="/admin/praticiens" element={<EntityPage entity="praticiens" />} />
                    <Route path="/admin/salles" element={<EntityPage entity="salles" />} />
                    <Route path="/admin/equipements" element={<EntityPage entity="equipements" />} />
                    <Route path="/admin/disponibilites" element={<EntityPage entity="disponibilites" />} />
                    <Route path="/admin/parcours" element={<EntityPage entity="parcours" />} />
                    <Route path="/admin/utilisateurs" element={<EntityPage entity="utilisateurs" />} />

                    <Route path="/admin/planification" element={<PlanificationPage />} />
                    <Route path="/admin/plannings" element={<SavedPlanningsPage />} />
                </Route>
            </Route>

            {/* ===== PRATICIEN pages ===== */}
            <Route element={<ProtectedRoute role="PRATICIEN" />}>
                <Route element={<Layout />}>
                    <Route path="/praticien/planning" element={<PraticienPlanningPage />} />
                    <Route path="/praticien/suivi" element={<FollowUpPage />} />
                </Route>
            </Route>

            {/* ===== PATIENT pages ===== */}
            <Route element={<ProtectedRoute role="PATIENT" />}>
                <Route element={<Layout />}>
                    <Route path="/patient/parcours" element={<PatientParcoursPage />} />
                    <Route path="/patient/rendez-vous" element={<RequestPage />} />
                    <Route path="/patient/preferences" element={<PreferencesPage />} />
                </Route>
            </Route>

            {/* other address */}
            <Route
                path="*"
                element={<Navigate to={user ? ROLE_HOME[user.role] : '/login'} replace />}
            />
        </Routes>
    )
}
