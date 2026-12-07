// FAKE data for the dashboard. Later: fetch('http://localhost:8000/dashboard')
// statut can be: 'PLANIFIE', 'A_PLANIFIER' or 'INFAISABLE'

export async function getDashboardData() {
  return {
    stats: {
      patients: 124,
      praticiens: 18,
      salles: 12,
      parcoursAPlanifier: 14,
    },
    planningActif: {
      nom: 'Planning Semaine 50',
      periode: '07/12 – 11/12/2026',
      solveur: 'Gurobi (Exact)',
      tauxOccupation: '84 %',
      derniereGeneration: '06/12/2026 · 14:30',
    },
    parcoursRecents: [
      { patient: 'PAT-001', etapes: 'Consultation initiale → Imagerie IRM → Consultation de suivi', praticien: 'Dr Martin', prioritaire: true,  statut: 'PLANIFIE' },
      { patient: 'PAT-002', etapes: 'Consultation initiale → Échographie',                           praticien: 'Dr Leroy',  prioritaire: false, statut: 'PLANIFIE' },
      { patient: 'PAT-003', etapes: 'Consultation spécialisée → Imagerie IRM → Suivi',               praticien: 'Dr Martin', prioritaire: true,  statut: 'A_PLANIFIER' },
      { patient: 'PAT-005', etapes: 'Consultation initiale → Échographie → Suivi',                   praticien: 'Dr Leroy',  prioritaire: false, statut: 'INFAISABLE' },
    ],
  }
}
