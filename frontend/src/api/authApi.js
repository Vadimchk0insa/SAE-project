// TEMP LOGIN
//
//   const response = await fetch('http://localhost:8000/auth/login', {
//     method: 'POST',
//     headers: { 'Content-Type': 'application/json' },
//     body: JSON.stringify({ login: identifiant, password: motDePasse }),
//   })
//   if (!response.ok) throw new Error('Identifiant ou mot de passe incorrect')
//   return await response.json()   // must give { nom, role }
//

const FAKE_USERS = [
    { identifiant: 's.laurent', motDePasse: 'admin123', nom: 'Sophie Laurent', role: 'ADMIN' },
    { identifiant: 'dr.martin', motDePasse: 'doc123', nom: 'Dr Martin', role: 'PRATICIEN' },
    { identifiant: 'PAT-001', motDePasse: 'pat123', nom: 'PAT-001', role: 'PATIENT' },
]

export async function login(identifiant, motDePasse) {
    const found = FAKE_USERS.find(
        (u) => u.identifiant === identifiant && u.motDePasse === motDePasse
    )
    if (!found) {
        throw new Error('Identifiant ou mot de passe incorrect')
    }
    return { nom: found.nom, role: found.role }
}
