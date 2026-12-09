// FAKE data for the dashboard. Later: fetch('http://localhost:8000/dashboard')
// statut can be: 'PLANIFIE', 'A_PLANIFIER' or 'INFAISABLE'

import { apiFetch } from "./client";

export async function getDashboardData() {
    return apiFetch("/dashboard");
}
