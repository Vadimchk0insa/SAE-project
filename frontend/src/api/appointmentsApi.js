// TEMP DATA

const APPOINTMENTS = [
    { id: 1, day: 0, hour: '08:30', end: '09:00', duree: 30, patient: 'PAT-001', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation initiale', color: 'teal', statut: 'PLANIFIE' },
    { id: 2, day: 1, hour: '08:30', end: '09:00', duree: 30, patient: 'PAT-004', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation de suivi', color: 'indigo', statut: 'PLANIFIE' },
    { id: 3, day: 3, hour: '08:30', end: '09:00', duree: 30, patient: 'PAT-006', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation initiale', color: 'teal', statut: 'PLANIFIE' },
    { id: 4, day: 0, hour: '09:30', end: '10:15', duree: 45, patient: 'PAT-001', praticien: 'Dr Leroy', salle: 'Salle B2', equipement: 'IRM', type: 'Imagerie IRM', color: 'blue', statut: 'PLANIFIE' },
    { id: 5, day: 2, hour: '09:30', end: '10:00', duree: 30, patient: 'PAT-002', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation initiale', color: 'teal', statut: 'PLANIFIE' },
    { id: 6, day: 3, hour: '09:30', end: '10:15', duree: 45, patient: 'PAT-006', praticien: 'Dr Leroy', salle: 'Salle B2', equipement: 'IRM', type: 'Imagerie IRM', color: 'blue', statut: 'PLANIFIE' },
    { id: 7, day: 4, hour: '09:30', end: '10:00', duree: 30, patient: 'PAT-007', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation de suivi', color: 'indigo', statut: 'PLANIFIE' },
    { id: 8, day: 1, hour: '10:30', end: '11:00', duree: 30, patient: 'PAT-002', praticien: 'Dr Leroy', salle: 'Salle B2', equipement: 'Échographe', type: 'Échographie', color: 'amber', statut: 'PLANIFIE' },
    { id: 9, day: 2, hour: '10:30', end: '11:15', duree: 45, patient: 'PAT-003', praticien: 'Dr Leroy', salle: 'Salle B2', equipement: 'IRM', type: 'Imagerie IRM', color: 'blue', statut: 'PLANIFIE' },
    { id: 10, day: 0, hour: '14:00', end: '14:30', duree: 30, patient: 'PAT-004', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation initiale', color: 'teal', statut: 'PLANIFIE' },
    { id: 11, day: 3, hour: '14:00', end: '14:30', duree: 30, patient: 'PAT-001', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation de suivi', color: 'indigo', statut: 'A_PLANIFIER' },
    { id: 12, day: 4, hour: '14:00', end: '14:30', duree: 30, patient: 'PAT-007', praticien: 'Dr Leroy', salle: 'Salle B2', equipement: 'Échographe', type: 'Échographie', color: 'amber', statut: 'PLANIFIE' },
    { id: 13, day: 1, hour: '15:00', end: '15:30', duree: 30, patient: 'PAT-003', praticien: 'Dr Martin', salle: 'Salle A1', equipement: '', type: 'Consultation spécialisée', color: 'teal', statut: 'PLANIFIE' },
]

export async function getAppointments() {
    return APPOINTMENTS
}

// time slots proposed to the user
export const SLOTS = ['09:00 – 09:30', '10:30 – 11:00', '14:00 – 14:30', '16:00 – 16:30']

// "Médecine générale" by default
const SPECIALTY_DOCTOR = {
    'Je ne sais pas → Médecine générale': 'Dr Martin',
    'Imagerie médicale (IRM / Échographie)': 'Dr Leroy',
    'Cardiologie ambulatoire': 'Dr Dubois',
    'Consultation de suivi': 'Dr Martin',
}
export const SPECIALTIES = Object.keys(SPECIALTY_DOCTOR)

export async function requestAppointment({ specialty, date, slot }) {
    const doctor = SPECIALTY_DOCTOR[specialty]
    const dateText = new Date(date).toLocaleDateString('fr-FR')
    return `Rendez-vous confirmé le ${dateText} (${slot}) avec ${doctor}, Salle A1.`
}

export async function planFollowUp({ patient, type, date, slot }) {
    const dateText = new Date(date).toLocaleDateString('fr-FR')
    return `${type} planifié pour ${patient} le ${dateText} (${slot}).`
}

export async function savePreferences(text) {
    console.log('Saved preferences:', text) // later: PUT to the backend
    return 'Préférences enregistrées.'
}
