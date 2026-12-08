# Backend (FastAPI + ta base PostgreSQL existante)

Ce backend se branche sur **ta** base de données (celle de `bdd_rempli.sql`), telle quelle.
Il ne crée, ne modifie et ne supprime aucune table : il lit/écrit uniquement à travers les
tables déjà en place (`patient`, `praticien`, `salle`, `equipement`, `disponibilite`,
`parcours`, `etape_parcours`, `type_rdv`, `praticien_type_rdv`, `planning`, `rendez_vous`,
`utilisateur`).

## 1. Restaurer ta base (si ce n'est pas déjà fait)

```bash
psql -U postgres -c "CREATE DATABASE sae_db;"
psql -U postgres -d sae_db -f bdd_rempli.sql
```

## 2. Installer les dépendances Python

```bash
cd backend
python -m venv venv
source venv/bin/activate        # sous Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Configurer la connexion

```bash
cp .env.example .env
```

Mets à jour `DATABASE_URL` dans `.env` avec tes identifiants Postgres et le nom de TA base :

```
DATABASE_URL=postgresql+psycopg2://postgres:MON_MOT_DE_PASSE@localhost:5432/sae_db
```

## 4. ⚠️ Mots de passe : à faire avant de te connecter

Les `password_hash` du dump (`hash_admin_123`, `hash_pat_0001`...) sont des **valeurs
factices**, pas de vrais hash bcrypt — personne ne peut se connecter avec tant qu'ils n'ont
pas été remplacés. Édite la liste `NEW_PASSWORDS` dans `app/reset_passwords.py` (logins et
mots de passe de ton choix), puis :

```bash
python -m app.reset_passwords
```

## 5. Lancer le serveur

```bash
uvicorn app.main:app --reload --port 8000
```

Vérifie sur `http://localhost:8000` → `{"status":"ok"}`. Doc interactive : `http://localhost:8000/docs`.

## 6. Lancer le frontend

```bash
cd ../frontend
npm install
npm run dev
```

Va sur `http://localhost:5173` et connecte-toi avec un des logins dont tu as défini le mot
de passe à l'étape 4 (ex. `admin` / le mot de passe que tu as choisi).

## Ce qui a changé côté frontend

Rien de visible : les fichiers `frontend/src/api/*.js` appellent ce backend exactement comme
avant (voir la conversation précédente). Seul le backend a changé, pour parler à ta vraie base
au lieu de l'ancien schéma simplifié.

## Limites connues (scope volontairement restreint à la connexion site ↔ BDD)

- **Parcours / étapes** : la page Admin → Parcours peut créer/modifier le libellé, le patient
  et le statut d'un parcours, mais pas sa séquence d'étapes détaillée (`etape_parcours`), car
  le formulaire actuel n'envoie qu'un texte libre ("Consultation initiale → Imagerie IRM...")
  alors que la vraie base attend des étapes structurées liées à `type_rdv`. La lecture, elle,
  reconstruit bien ce texte à partir des vraies étapes.
- **Rendez-vous (`rendez_vous`)** : la table est vide dans ton dump — c'est normal, elle est
  censée être remplie par le vrai solveur d'optimisation (Gurobi/heuristique), qui n'est pas
  branché ici. `POST /planning/run` renvoie toujours des résultats simulés
  (voir `app/routers/planning.py`, bloc marqué `NOTE`).
- Les demandes de rendez-vous patient (`/appointments/request`, `/appointments/follow-up`)
  créent un parcours + une étape "ad hoc" pour pouvoir rattacher le rendez-vous (la table
  `rendez_vous` exige une étape existante) — repérables par le libellé
  "Demande ponctuelle — ...".
- Le tableau de bord n'affiche plus de praticien référent par parcours (non déductible sans
  rendez-vous réellement planifiés) ni de taux d'occupation/période (non stockés dans
  `planning`).
