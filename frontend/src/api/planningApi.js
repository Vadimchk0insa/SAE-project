// TEMP DATA
import { getAppointments } from './appointmentsApi'

const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms))

const FAKE_RESULTS = {
    small: { Gurobi: { temps: '1,42 s', objectif: '842,5', gap: '0,00 %' }, Heuristique: { temps: '0,18 s', objectif: '861,3', gap: '2,23 %' } },
    medium: { Gurobi: { temps: '38,70 s', objectif: '2 310,4', gap: '1,10 %' }, Heuristique: { temps: '1,05 s', objectif: '2 402,9', gap: '4,00 %' } },
    large: { Gurobi: { temps: '300 s (limite)', objectif: '6 905,0', gap: '9,80 %' }, Heuristique: { temps: '6,40 s', objectif: '6 480,2', gap: '—' } },
}

export async function runPlanning({ dataset, method, simulateInfeasible }) {
    await wait(1200)

    if (simulateInfeasible) {
        return {
            status: 'INFAISABLE',
            message: 'Instance infaisable : ajustez les disponibilités ou les contraintes.',
            details: "Le parcours de PAT-005 n'a aucun créneau commun avec un praticien habilité.",
        }
    }

    const fake = FAKE_RESULTS[dataset][method]
    return {
        status: 'PLANIFIE',
        tempsExecution: fake.temps,
        valeurObjectif: fake.objectif,
        gap: fake.gap,
        attenteMoyenne: '14 min',
        tauxOccupation: '84 %',
        delaiGlobal: '2h 15m',
        appointments: await getAppointments(),
    }
}

// ---- Saved plannings (in memory) ----
let savedPlannings = [
    { id: 1, nom: 'Planning Semaine 50', date: '06/12/2026 14:30', dataset: 'small', methode: 'Gurobi', objectif: '842,5', actif: true },
    { id: 2, nom: 'Planning Semaine 49', date: '29/11/2026 10:12', dataset: 'medium', methode: 'Heuristique', objectif: '2 402,9', actif: false },
]
let nextId = 3

export async function getSavedPlannings() {
    return [...savedPlannings]
}

export async function savePlanning({ dataset, methode, objectif }, makeActive = false) {
    if (makeActive) {
        savedPlannings = savedPlannings.map((p) => ({ ...p, actif: false }))
    }
    const newPlanning = {
        id: nextId++,
        nom: `Scénario ${dataset} (${methode})`,
        date: new Date().toLocaleString('fr-FR', { dateStyle: 'short', timeStyle: 'short' }),
        dataset,
        methode,
        objectif,
        actif: makeActive,
    }
    savedPlannings.push(newPlanning)
    return newPlanning
}

export async function activatePlanning(id) {
    savedPlannings = savedPlannings.map((p) => ({ ...p, actif: p.id === id }))
}
