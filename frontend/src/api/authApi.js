// TEMP LOGIN
//
//   const response = await fetch('http://localhost:8000/auth/login', {
//     method: 'POST',
//     headers: { 'Content-Type': 'application/json' },
//     body: JSON.stringify({ login: identifiant, password: motDePasse }),
//   })
//   if (!response.ok) throw new Error('Identifiant ou mot de passe incorrect')
//   return await response.json()   // must give { nom, role }

// Role: ADMIN, PRACTICIEN, PATIENT

import { apiFetch } from "./client";

export async function login(identifiant, motDePasse) {
    const data = await apiFetch("/auth/login", {
        method: "POST",
        body: JSON.stringify({
            login: identifiant,
            password: motDePasse,
        }),
    });

    localStorage.setItem("token", data.access_token);
    localStorage.setItem("user", JSON.stringify(data.user));

    // Повертаємо формат { nom, role }, який очікує форма входу, плюс дані користувача
    return {
        ...data.user,
        nom: data.user.login,
        role: data.user.role,
    };
}

export function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
}
