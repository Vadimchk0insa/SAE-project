import {
    LayoutDashboard, Users, Stethoscope, DoorOpen, Activity, Clock,
    Route, Shield, Calendar, Save, CirclePlus, Settings,
} from 'lucide-react'

// The sidebar menu for each role
export const MENU = {
    ADMIN: [
        { label: 'Tableau de bord', to: '/admin/dashboard', icon: LayoutDashboard },
        { label: 'Patients', to: '/admin/patients', icon: Users },
        { label: 'Praticiens', to: '/admin/praticiens', icon: Stethoscope },
        { label: 'Salles', to: '/admin/salles', icon: DoorOpen },
        { label: 'Équipements', to: '/admin/equipements', icon: Activity },
        { label: 'Disponibilités', to: '/admin/disponibilites', icon: Clock },
        { label: 'Parcours', to: '/admin/parcours', icon: Route },
        { label: 'Utilisateurs', to: '/admin/utilisateurs', icon: Shield },
        { label: 'Planification', to: '/admin/planification', icon: Calendar },
        { label: 'Plannings sauvegardés', to: '/admin/plannings', icon: Save },
    ],
    PRATICIEN: [
        { label: 'Mon planning', to: '/praticien/planning', icon: Calendar },
        { label: 'Planifier un suivi', to: '/praticien/suivi', icon: CirclePlus },
    ],
    PATIENT: [
        { label: 'Mon parcours', to: '/patient/parcours', icon: Route },
        { label: 'Demander un rendez-vous', to: '/patient/rendez-vous', icon: CirclePlus },
        { label: 'Mes préférences', to: '/patient/preferences', icon: Settings },
    ],
}
