import { apiFetch } from "./client";

// Authenticate user against the FastAPI backend and store the returned JWT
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

    // Return user object with { nom, role } expected by the UI router
    return {
        ...data.user,
        nom: data.user.nom || data.user.login,
        role: data.user.role,
    };
}

// Clear JWT and user profile from browser storage on sign-out
export function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
}