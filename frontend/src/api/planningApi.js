import { apiFetch } from './client'

export async function runPlanning({ dataset, method, simulateInfeasible }) {
    return apiFetch('/planning/run', {
        method: 'POST',
        body: JSON.stringify({ dataset, method, simulateInfeasible: !!simulateInfeasible }),
    })
}

export async function getSavedPlannings() {
    return apiFetch('/planning/saved')
}

export async function savePlanning({ dataset, methode, objectif }, makeActive = false) {
    return apiFetch('/planning/save', {
        method: 'POST',
        body: JSON.stringify({ dataset, methode, objectif, makeActive }),
    })
}

export async function activatePlanning(id) {
    return apiFetch(`/planning/activate/${id}`, { method: 'POST' })
}
