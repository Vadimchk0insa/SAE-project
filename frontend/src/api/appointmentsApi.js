import { apiFetch } from './client'

// Real rendez-vous, read from the DB (GET /api/rendez-vous).
// Each doctor/patient only sees what's theirs - filtering happens in the
// pages (PraticienPlanningPage / PatientParcoursPage) using id_praticien /
// id_patient, which are included on every row returned by the backend.
export async function getAppointments() {
    const rows = await apiFetch('/rendez-vous')
    return rows.map(withColor)
}

// Purely cosmetic: the calendar colors a chip based on the appointment type.
// The DB doesn't store a color, so we derive one from the care-step label.
const TYPE_COLOR = {
    'Consultation initiale': 'teal',
    'Consultation de suivi': 'indigo',
    'Imagerie IRM': 'blue',
    'Échographie cardiaque': 'amber',
}

function withColor(appointment) {
    return { ...appointment, color: TYPE_COLOR[appointment.type] || 'teal' }
}

// Time slots proposed to the user. MUST start at a time that exists in
// config/week.js HOURS, otherwise the calendar has no row to show it in.
export const SLOTS = ['09:30 – 10:00', '10:30 – 11:00', '14:00 – 14:30', '16:00 – 16:30']

// Keep these keys in sync with BaseDAO.SPECIALTY_TO_TYPE_RDV in backend/dao.py.
export const SPECIALTIES = [
    'Je ne sais pas → Médecine générale',
    'Imagerie médicale (IRM / Échographie)',
    'Cardiologie ambulatoire',
    'Consultation de suivi',
]

export async function requestAppointment({ specialty, date, slot }) {
    const { message } = await apiFetch('/rendez-vous/request', {
        method: 'POST',
        body: JSON.stringify({ specialty, date, slot }),
    })
    return message
}

export async function planFollowUp({ patient, type, date, slot }) {
    const { message } = await apiFetch('/rendez-vous/follow-up', {
        method: 'POST',
        body: JSON.stringify({ patient, type, date, slot }),
    })
    return message
}

export async function savePreferences(text) {
    // TODO: wire to a real endpoint once the backend exposes one
    // (e.g. PUT /api/patients/{id}/preferences) - not needed for the
    // planning module, left as-is for now.
    console.log('Saved preferences:', text)
    return 'Préférences enregistrées.'
}