export const ROLE_LABELS = {
    ADMIN: 'Admin',
    PRATICIEN: 'Praticien',
    PATIENT: 'Patient',
}

// The first page each role sees after login
export const ROLE_HOME = {
    ADMIN: '/admin/dashboard',
    PRATICIEN: '/praticien/planning',
    PATIENT: '/patient/parcours',
}
