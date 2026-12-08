// TEMP DATA
//   getRows  -> fetch('http://localhost:8000/patients')              (GET)
//   addRow   -> fetch('http://localhost:8000/patients', POST)
//   updateRow-> fetch('http://localhost:8000/patients/ID', PUT)
//   deleteRow-> fetch('http://localhost:8000/patients/ID', DELETE)

const database = {
    patients: [
        { id: 1, code_pseudonyme: 'PAT-001', prioritaire: true, parcours: 'Consultation initiale → Imagerie IRM → Consultation de suivi', statut: 'PLANIFIE', preferences: 'Créneau le matin de préférence, continuité avec Dr Martin si disponible.' },
        { id: 2, code_pseudonyme: 'PAT-002', prioritaire: false, parcours: 'Consultation initiale → Échographie', statut: 'PLANIFIE', preferences: 'Aucune préférence.' },
        { id: 3, code_pseudonyme: 'PAT-003', prioritaire: true, parcours: 'Consultation spécialisée → Imagerie IRM → Consultation de suivi', statut: 'A_PLANIFIER', preferences: "Disponible seulement l'après-midi." },
        { id: 4, code_pseudonyme: 'PAT-004', prioritaire: false, parcours: 'Consultation initiale → Consultation de suivi', statut: 'PLANIFIE', preferences: '' },
        { id: 5, code_pseudonyme: 'PAT-005', prioritaire: false, parcours: 'Consultation initiale → Échographie → Suivi', statut: 'INFAISABLE', preferences: '' },
        { id: 6, code_pseudonyme: 'PAT-006', prioritaire: false, parcours: 'Imagerie IRM → Consultation', statut: 'PLANIFIE', preferences: '' },
        { id: 7, code_pseudonyme: 'PAT-007', prioritaire: true, parcours: 'Consultation unique', statut: 'PLANIFIE', preferences: '' },
    ],
    praticiens: [
        { id: 1, nom: 'Dr Martin', specialite: 'Médecine générale', capacite_max_jour: 8 },
        { id: 2, nom: 'Dr Leroy', specialite: 'Imagerie médicale', capacite_max_jour: 6 },
        { id: 3, nom: 'Dr Dubois', specialite: 'Cardiologie', capacite_max_jour: 7 },
    ],
    salles: [
        { id: 1, nom: 'Salle A1', type_salle: 'Consultation' },
        { id: 2, nom: 'Salle B2', type_salle: 'Imagerie' },
        { id: 3, nom: 'Salle C1', type_salle: 'Examen' },
    ],
    equipements: [
        { id: 1, nom: 'IRM', type_equipement: 'Imagerie', quantite_disponible: 1, salle_fixe: 'Salle B2' },
        { id: 2, nom: 'Échographe', type_equipement: 'Imagerie', quantite_disponible: 2, salle_fixe: 'Salle B2' },
        { id: 3, nom: 'Électrocardiographe', type_equipement: 'Cardiologie', quantite_disponible: 1, salle_fixe: 'Salle C1' },
    ],
    disponibilites: [
        { id: 1, ressource_type: 'Praticien', ressource: 'Dr Martin', debut: '2026-12-07T08:00', fin: '2026-12-07T12:00' },
        { id: 2, ressource_type: 'Praticien', ressource: 'Dr Leroy', debut: '2026-12-07T09:00', fin: '2026-12-07T17:00' },
        { id: 3, ressource_type: 'Salle', ressource: 'Salle A1', debut: '2026-12-07T08:00', fin: '2026-12-07T18:00' },
        { id: 4, ressource_type: 'Équipement', ressource: 'IRM', debut: '2026-12-07T09:00', fin: '2026-12-07T16:00' },
        { id: 5, ressource_type: 'Patient', ressource: 'PAT-001', debut: '2026-12-07T08:00', fin: '2026-12-11T18:00' },
    ],
    parcours: [
        { id: 1, libelle: 'Bilan complet', patient: 'PAT-001', etapes: 'Consultation initiale → Imagerie IRM → Consultation de suivi', statut: 'PLANIFIE' },
        { id: 2, libelle: 'Suivi échographique', patient: 'PAT-002', etapes: 'Consultation initiale → Échographie', statut: 'PLANIFIE' },
        { id: 3, libelle: 'Bilan spécialisé', patient: 'PAT-003', etapes: 'Consultation spécialisée → Imagerie IRM → Suivi', statut: 'A_PLANIFIER' },
        { id: 4, libelle: 'Contrôle', patient: 'PAT-005', etapes: 'Consultation initiale → Échographie → Suivi', statut: 'INFAISABLE' },
    ],
    utilisateurs: [
        { id: 1, login: 's.laurent', role: 'ADMIN', lie_a: '—' },
        { id: 2, login: 'dr.martin', role: 'PRATICIEN', lie_a: 'Dr Martin' },
        { id: 3, login: 'PAT-001', role: 'PATIENT', lie_a: 'PAT-001' },
    ],
}

let nextId = 100

export async function getRows(entity) {
    return [...database[entity]]
}

export async function addRow(entity, data) {
    const row = { ...data, id: nextId++ }
    delete row.password // backend will hash password
    database[entity].push(row)
    return row
}

export async function updateRow(entity, id, data) {
    database[entity] = database[entity].map((row) => (row.id === id ? { ...row, ...data } : row))
}

export async function deleteRow(entity, id) {
    database[entity] = database[entity].filter((row) => row.id !== id)
}
