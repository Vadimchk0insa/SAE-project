// Description of every table managed by the Admin
// ONE generic page (EntityPage.jsx) reads this file and builds the table + form.
// To add a new table: copy one block below and change the names.
//
//  columns -> what is shown in the table
//     type: 'bold' | 'yesno' | 'status' | 'datetime' | (nothing = plain text)
//  fields  -> what is shown in the form (Add / Edit)
//     type: 'text' | 'number' | 'textarea' | 'select' | 'toggle' | 'password' | 'datetime-local'
//  validate(form) -> returns an error text, or '' if everything is OK
//  newDefaults -> extra values for a new row (not typed in the form)

export const ENTITIES = {
    patients: {
        title: 'Patients',
        addTitle: 'Ajouter un patient',
        editTitle: 'Modifier le patient',
        searchPlaceholder: 'Rechercher par code pseudonyme ou parcours...',
        columns: [
            { key: 'code_pseudonyme', label: 'Code pseudonyme', type: 'bold' },
            { key: 'prioritaire', label: 'Prioritaire', type: 'yesno' },
            { key: 'parcours', label: 'Parcours' },
            { key: 'statut', label: 'Statut', type: 'status' },
        ],
        fields: [
            { key: 'code_pseudonyme', label: 'Code pseudonyme', type: 'text', required: true, placeholder: 'PAT-008' },
            { key: 'preferences', label: 'Préférences', type: 'textarea', placeholder: 'Ex. créneau le matin de préférence' },
            { key: 'prioritaire', label: 'Prioritaire', type: 'toggle', hint: 'Accès prioritaire lors de la planification' },
        ],
        newDefaults: { parcours: '—', statut: 'A_PLANIFIER' },
    },

    praticiens: {
        title: 'Praticiens',
        addTitle: 'Ajouter un praticien',
        editTitle: 'Modifier le praticien',
        searchPlaceholder: 'Rechercher un praticien...',
        columns: [
            { key: 'nom', label: 'Nom', type: 'bold' },
            { key: 'specialite', label: 'Spécialité' },
            { key: 'capacite_max_jour', label: 'Capacité max / jour' },
        ],
        fields: [
            { key: 'nom', label: 'Nom', type: 'text', required: true, placeholder: 'Dr Dupont' },
            { key: 'specialite', label: 'Spécialité', type: 'text', required: true, placeholder: 'Médecine générale' },
            { key: 'capacite_max_jour', label: 'Capacité max par jour', type: 'number', required: true },
        ],
        validate: (form) => (Number(form.capacite_max_jour) > 0 ? '' : 'La capacité doit être supérieure à 0.'),
    },

    salles: {
        title: 'Salles',
        addTitle: 'Ajouter une salle',
        editTitle: 'Modifier la salle',
        searchPlaceholder: 'Rechercher une salle...',
        columns: [
            { key: 'nom', label: 'Nom', type: 'bold' },
            { key: 'type_salle', label: 'Type de salle' },
        ],
        fields: [
            { key: 'nom', label: 'Nom', type: 'text', required: true, placeholder: 'Salle D1' },
            { key: 'type_salle', label: 'Type de salle', type: 'select', options: ['Consultation', 'Imagerie', 'Examen'] },
        ],
    },

    equipements: {
        title: 'Équipements',
        addTitle: 'Ajouter un équipement',
        editTitle: "Modifier l'équipement",
        searchPlaceholder: 'Rechercher un équipement...',
        columns: [
            { key: 'nom', label: 'Nom', type: 'bold' },
            { key: 'type_equipement', label: "Type d'équipement" },
            { key: 'quantite_disponible', label: 'Quantité' },
            { key: 'salle_fixe', label: 'Salle fixe' },
        ],
        fields: [
            { key: 'nom', label: 'Nom', type: 'text', required: true, placeholder: 'Scanner' },
            { key: 'type_equipement', label: "Type d'équipement", type: 'text', required: true, placeholder: 'Imagerie' },
            { key: 'quantite_disponible', label: 'Quantité disponible', type: 'number', required: true },
            { key: 'salle_fixe', label: 'Salle fixe (optionnel)', type: 'text', placeholder: 'Salle B2' },
        ],
        validate: (form) => (Number(form.quantite_disponible) > 0 ? '' : 'La quantité doit être supérieure à 0.'),
    },

    disponibilites: {
        title: 'Disponibilités',
        addTitle: 'Ajouter une disponibilité',
        editTitle: 'Modifier la disponibilité',
        searchPlaceholder: 'Rechercher une ressource...',
        columns: [
            { key: 'ressource_type', label: 'Type' },
            { key: 'ressource', label: 'Ressource', type: 'bold' },
            { key: 'debut', label: 'Début', type: 'datetime' },
            { key: 'fin', label: 'Fin', type: 'datetime' },
        ],
        fields: [
            { key: 'ressource_type', label: 'Type de ressource', type: 'select', options: ['Patient', 'Praticien', 'Salle', 'Équipement'] },
            { key: 'ressource', label: 'Ressource', type: 'text', required: true, placeholder: 'Dr Martin' },
            { key: 'debut', label: 'Début', type: 'datetime-local', required: true },
            { key: 'fin', label: 'Fin', type: 'datetime-local', required: true },
        ],
        // Same rule as the SQL CHECK: fin > debut
        validate: (form) => (form.fin > form.debut ? '' : 'La fin doit être après le début (fin > début).'),
    },

    parcours: {
        title: 'Parcours',
        addTitle: 'Ajouter un parcours',
        editTitle: 'Modifier le parcours',
        searchPlaceholder: 'Rechercher un parcours...',
        columns: [
            { key: 'libelle', label: 'Libellé', type: 'bold' },
            { key: 'patient', label: 'Patient' },
            { key: 'etapes', label: "Séquence d'étapes" },
            { key: 'statut', label: 'Statut', type: 'status' },
        ],
        fields: [
            { key: 'libelle', label: 'Libellé', type: 'text', required: true, placeholder: 'Bilan complet' },
            { key: 'patient', label: 'Patient (code)', type: 'text', required: true, placeholder: 'PAT-001' },
            { key: 'etapes', label: "Séquence d'étapes", type: 'text', required: true, placeholder: 'Consultation initiale → Imagerie IRM' },
            { key: 'statut', label: 'Statut', type: 'select', options: ['A_PLANIFIER', 'PLANIFIE', 'INFAISABLE'] },
        ],
    },

    utilisateurs: {
        title: 'Utilisateurs',
        addTitle: 'Ajouter un utilisateur',
        editTitle: "Modifier l'utilisateur",
        searchPlaceholder: 'Rechercher un utilisateur...',
        columns: [
            { key: 'login', label: 'Identifiant', type: 'bold' },
            { key: 'role', label: 'Rôle' },
            { key: 'lie_a', label: 'Lié à' },
        ],
        fields: [
            { key: 'login', label: 'Identifiant', type: 'text', required: true, placeholder: 'dr.dupont' },
            { key: 'role', label: 'Rôle', type: 'select', options: ['ADMIN', 'PRATICIEN', 'PATIENT'] },
            { key: 'lie_a', label: 'Lié à (patient ou praticien)', type: 'text', placeholder: 'PAT-001 ou Dr Martin' },
            // The admin sets a temporary password only when creating the account.
            // Nobody can read it afterwards (the backend stores only a hash).
            { key: 'password', label: 'Mot de passe temporaire', type: 'password', required: true, onlyOnAdd: true },
        ],
    },
}
