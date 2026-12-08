// TEMP DATA
//   getRows  -> fetch('http://localhost:8000/patients')              (GET)
//   addRow   -> fetch('http://localhost:8000/patients', POST)
//   updateRow-> fetch('http://localhost:8000/patients/ID', PUT)
//   deleteRow-> fetch('http://localhost:8000/patients/ID', DELETE)

import { apiFetch } from "./client";

// Приводимо первинні ключі PostgreSQL (id_patient, id_user тощо) до єдиного поля `id` для таблиць UI
function normalizeRow(entity, row) {
    const id =
        row.id ??
        row.id_patient ??
        row.id_praticien ??
        row.id_salle ??
        row.id_equipement ??
        row.id_disponibilite ??
        row.id_parcours ??
        row.id_user;

    if (entity === "utilisateurs") {
        let lie_a = "—";
        if (row.id_praticien) lie_a = `Praticien #${row.id_praticien}`;
        else if (row.id_patient) lie_a = `Patient #${row.id_patient}`;

        return { ...row, id, lie_a };
    }

    return { ...row, id };
}

export async function getRows(entity) {
    const rows = await apiFetch(`/${entity}`);
    return rows.map((row) => normalizeRow(entity, row));
}

export async function addRow(entity, data) {
    const created = await apiFetch(`/${entity}`, {
        method: "POST",
        body: JSON.stringify(data),
    });
    return normalizeRow(entity, created);
}

export async function updateRow(entity, id, data) {
    const updated = await apiFetch(`/${entity}/${id}`, {
        method: "PUT",
        body: JSON.stringify(data),
    });
    return normalizeRow(entity, updated);
}

export async function deleteRow(entity, id) {
    return apiFetch(`/${entity}/${id}`, {
        method: "DELETE",
    });
}