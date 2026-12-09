import { apiFetch } from "./client";

// Time slots proposed to the user
export const SLOTS = ["09:00 – 09:30", "10:30 – 11:00", "14:00 – 14:30", "16:00 – 16:30"];

const SPECIALTY_DOCTOR = {
    "Je ne sais pas → Médecine générale": "Dr Martin",
    "Imagerie médicale (IRM / Échographie)": "Dr Leroy",
    "Cardiologie ambulatoire": "Dr Dubois",
    "Consultation de suivi": "Dr Martin",
};

export const SPECIALTIES = Object.keys(SPECIALTY_DOCTOR);

// Fetch all appointments from PostgreSQL (filtered by role on each page)
export async function getAppointments() {
    return apiFetch("/rendez-vous");
}

// Patient requests an appointment from their dashboard
export async function requestAppointment({ specialty, date, slot }) {
    const doctor = SPECIALTY_DOCTOR[specialty] || "Dr Martin";
    const currentUser = JSON.parse(localStorage.getItem("user") || "{}");

    const created = await apiFetch("/rendez-vous", {
        method: "POST",
        body: JSON.stringify({
            id_patient: currentUser.id_patient,
            patient: currentUser.nom || currentUser.login,
            praticien: doctor,
            type: specialty,
            date,
            slot,
        }),
    });

    const dateText = new Date(date).toLocaleDateString("fr-FR");
    return `Rendez-vous confirmé le ${dateText} (${slot}) avec ${created.praticien || doctor}, ${created.salle || "Salle A1"}.`;
}

// Practitioner schedules a follow-up appointment
export async function planFollowUp({ patient, type, date, slot }) {
    const created = await apiFetch("/rendez-vous", {
        method: "POST",
        body: JSON.stringify({
            patient,
            type,
            date,
            slot,
        }),
    });

    const dateText = new Date(date).toLocaleDateString("fr-FR");
    return `${type} planifié pour ${created.patient || patient} le ${dateText} (${slot}).`;
}

export async function savePreferences(text) {
    console.log("Saved preferences:", text);
    return "Préférences enregistrées.";
}