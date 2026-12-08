import hashlib
from datetime import datetime, date, time, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import text

# Strict mapping of allowed API entities to PostgreSQL tables and primary keys
ENTITY_CONFIG = {
    "patients": {"table": "patient", "pk": "id_patient"},
    "praticiens": {"table": "praticien", "pk": "id_praticien"},
    "salles": {"table": "salle", "pk": "id_salle"},
    "equipements": {"table": "equipement", "pk": "id_equipement"},
    "disponibilites": {"table": "disponibilite", "pk": "id_disponibilite"},
    "parcours": {"table": "parcours", "pk": "id_parcours"},
    "utilisateurs": {"table": "utilisateur", "pk": "id_user"},
}


def _pick_col(cols: set, candidates: List[str]) -> Optional[str]:
    for c in candidates:
        if c in cols:
            return c
    return None


class BaseDAO:
    @staticmethod
    def _get_table_columns(db: Session, table_name: str) -> set:
        # Read actual DB schema columns to whitelist incoming JSON keys
        query = text("""
            SELECT column_name
            FROM information_schema.columns
            WHERE table_schema = 'public' AND table_name = :table
        """)
        return {r[0] for r in db.execute(query, {"table": table_name}).fetchall()}

    @staticmethod
    def get_user_for_auth(db: Session, login: str) -> Optional[dict]:
        pat_cols = BaseDAO._get_table_columns(db, "patient")
        pat_code_col = _pick_col(pat_cols, ["code_pseudonyme", "code", "nom"])

        pat_expr = f"p.{pat_code_col}" if pat_code_col else "NULL"
        pat_join = "LEFT JOIN patient p ON u.id_patient = p.id_patient" if pat_code_col else ""

        # Parameterized query (:login) prevents SQL injection during login
        query = text(f"""
            SELECT
                u.id_user,
                u.login,
                u.password_hash,
                u.role,
                u.id_praticien,
                u.id_patient,
                COALESCE(pr.nom, {pat_expr}, u.login) AS nom
            FROM utilisateur u
            LEFT JOIN praticien pr ON u.id_praticien = pr.id_praticien
            {pat_join}
            WHERE u.login = :login
        """)
        row = db.execute(query, {"login": login}).mappings().first()
        return dict(row) if row else None

    @staticmethod
    def get_all_users(db: Session) -> List[dict]:
        # Never select password_hash when listing users
        query = text("""
            SELECT id_user, login, role, id_praticien, id_patient
            FROM utilisateur
            ORDER BY id_user
        """)
        return [dict(r) for r in db.execute(query).mappings().all()]

    @staticmethod
    def get_rows(db: Session, entity: str) -> List[dict]:
        if entity == "utilisateurs":
            return BaseDAO.get_all_users(db)

        cfg = ENTITY_CONFIG[entity]
        query = text(f"SELECT * FROM {cfg['table']} ORDER BY {cfg['pk']}")
        return [dict(r) for r in db.execute(query).mappings().all()]

    @staticmethod
    def add_row(db: Session, entity: str, data: Dict[str, Any]) -> dict:
        cfg = ENTITY_CONFIG[entity]
        table = cfg["table"]
        pk = cfg["pk"]
        valid_cols = BaseDAO._get_table_columns(db, table)

        payload = dict(data)
        # Hash plain password with SHA-256 before inserting a new user into DB
        if entity == "utilisateurs" and "password" in payload:
            raw_pwd = str(payload.pop("password"))
            payload["password_hash"] = hashlib.sha256(raw_pwd.encode("utf-8")).hexdigest()

        # Filter keys against valid DB columns and bind values as parameters (prevents SQL injection)
        filtered = {k: v for k, v in payload.items() if k in valid_cols and k != pk}
        if not filtered:
            raise ValueError("No valid data for DB insert")

        cols_sql = ", ".join(filtered.keys())
        vals_sql = ", ".join(f":{k}" for k in filtered.keys())
        query = text(f"INSERT INTO {table} ({cols_sql}) VALUES ({vals_sql}) RETURNING *")

        created = dict(db.execute(query, filtered).mappings().first())
        db.commit()
        created.pop("password_hash", None)  # Strip hash before returning
        return created

    @staticmethod
    def update_row(db: Session, entity: str, row_id: int, data: Dict[str, Any]) -> Optional[dict]:
        cfg = ENTITY_CONFIG[entity]
        table = cfg["table"]
        pk = cfg["pk"]
        valid_cols = BaseDAO._get_table_columns(db, table)

        payload = dict(data)
        # If admin sets a new password, store its SHA-256 hash instead of plaintext
        if entity == "utilisateurs" and payload.get("password"):
            raw_pwd = str(payload.pop("password"))
            payload["password_hash"] = hashlib.sha256(raw_pwd.encode("utf-8")).hexdigest()

        filtered = {k: v for k, v in payload.items() if k in valid_cols and k != pk}
        if not filtered:
            return None

        set_sql = ", ".join(f"{k} = :{k}" for k in filtered.keys())
        filtered["row_id"] = row_id
        query = text(f"UPDATE {table} SET {set_sql} WHERE {pk} = :row_id RETURNING *")

        row = db.execute(query, filtered).mappings().first()
        db.commit()
        if not row:
            return None
        updated = dict(row)
        updated.pop("password_hash", None)
        return updated

    @staticmethod
    def delete_row(db: Session, entity: str, row_id: int) -> bool:
        cfg = ENTITY_CONFIG[entity]
        query = text(f"DELETE FROM {cfg['table']} WHERE {cfg['pk']} = :row_id")
        res = db.execute(query, {"row_id": row_id})
        db.commit()
        return res.rowcount > 0

    @staticmethod
    def get_all_appointments(db: Session) -> List[dict]:
        rdv_cols = BaseDAO._get_table_columns(db, "rendez_vous")
        if not rdv_cols:
            return []

        pat_cols = BaseDAO._get_table_columns(db, "patient")
        pat_code_col = _pick_col(pat_cols, ["code_pseudonyme", "code", "nom"]) or "id_patient"

        pk_col = _pick_col(rdv_cols, ["id_rdv", "id_rendez_vous", "id"]) or "id_rdv"
        start_col = _pick_col(rdv_cols, ["date_debut", "debut", "heure_debut", "creneau_debut", "date_rdv"])
        end_col = _pick_col(rdv_cols, ["date_fin", "fin", "heure_fin", "creneau_fin"])
        duree_col = _pick_col(rdv_cols, ["duree", "duree_minutes", "duration"])
        type_col = _pick_col(rdv_cols, ["type_rdv", "type_soin", "type", "libelle", "motif", "etape"])
        statut_col = _pick_col(rdv_cols, ["statut", "status", "etat"])

        joins = []
        if "id_patient" in rdv_cols:
            joins.append("LEFT JOIN patient p ON r.id_patient = p.id_patient")
            patient_id_expr = "r.id_patient"
        elif "id_parcours" in rdv_cols:
            joins.append("LEFT JOIN parcours pa ON r.id_parcours = pa.id_parcours")
            joins.append("LEFT JOIN patient p ON pa.id_patient = p.id_patient")
            patient_id_expr = "pa.id_patient"
        else:
            patient_id_expr = "NULL"

        if "id_praticien" in rdv_cols:
            joins.append("LEFT JOIN praticien pr ON r.id_praticien = pr.id_praticien")
            praticien_expr = "pr.nom"
            praticien_id_expr = "r.id_praticien"
        else:
            praticien_expr = "NULL"
            praticien_id_expr = "NULL"

        if "id_salle" in rdv_cols:
            joins.append("LEFT JOIN salle s ON r.id_salle = s.id_salle")
            salle_expr = "s.nom"
        else:
            salle_expr = "NULL"

        if "id_equipement" in rdv_cols:
            joins.append("LEFT JOIN equipement e ON r.id_equipement = e.id_equipement")
            equip_expr = "e.nom"
        else:
            equip_expr = "NULL"

        patient_expr = f"p.{pat_code_col}" if "patient" in " ".join(joins) else "NULL"

        query = text(f"""
            SELECT
                r.{pk_col} AS id,
                {patient_id_expr} AS id_patient,
                {praticien_id_expr} AS id_praticien,
                {patient_expr} AS patient_nom,
                {praticien_expr} AS praticien_nom,
                {salle_expr} AS salle_nom,
                {equip_expr} AS equipement_nom,
                {f'r.{type_col}' if type_col else "'Consultation'"} AS type_rdv,
                {f'r.{statut_col}' if statut_col else "'PLANIFIE'"} AS statut,
                {f'r.{start_col}' if start_col else 'NULL'} AS raw_start,
                {f'r.{end_col}' if end_col else 'NULL'} AS raw_end,
                {f'r.{duree_col}' if duree_col else 'NULL'} AS raw_duree
            FROM rendez_vous r
            {' '.join(joins)}
            ORDER BY r.{pk_col}
        """)

        rows = db.execute(query).mappings().all()
        formatted = []
        for row in rows:
            raw_start = row["raw_start"]
            raw_end = row["raw_end"]
            duree = int(row["raw_duree"]) if row["raw_duree"] is not None else 30

            day_idx = 0
            hour_str = "08:30"
            end_str = "09:00"

            if isinstance(raw_start, datetime):
                day_idx = min(raw_start.weekday(), 4)
                hour_str = raw_start.strftime("%H:%M")
                if isinstance(raw_end, datetime):
                    end_str = raw_end.strftime("%H:%M")
                    diff = int((raw_end - raw_start).total_seconds() // 60)
                    if diff > 0:
                        duree = diff
                else:
                    end_str = (raw_start + timedelta(minutes=duree)).strftime("%H:%M")
            elif isinstance(raw_start, time):
                hour_str = raw_start.strftime("%H:%M")
                if isinstance(raw_end, time):
                    end_str = raw_end.strftime("%H:%M")

            pid = row["id_patient"]
            patient_label = row["patient_nom"] or (f"PAT-{int(pid):03d}" if pid else "Patient")

            formatted.append({
                "id": row["id"],
                "id_patient": pid,
                "id_praticien": row["id_praticien"],
                "patient": patient_label,
                "praticien": row["praticien_nom"] or "Non assigné",
                "salle": row["salle_nom"] or "Salle à définir",
                "equipement": row["equipement_nom"],
                "type": row["type_rdv"] or "Consultation",
                "statut": row["statut"] or "PLANIFIE",
                "day": day_idx,
                "hour": hour_str,
                "end": end_str,
                "duree": duree,
            })

        return formatted

    @staticmethod
    def get_dashboard_summary(db: Session) -> dict:
        def count_table(t: str) -> int:
            return db.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar() or 0

        patients_cnt = count_table("patient")
        praticiens_cnt = count_table("praticien")
        salles_cnt = count_table("salle")

        parcours_rows = [
            dict(r) for r in db.execute(text("SELECT * FROM parcours ORDER BY id_parcours DESC LIMIT 10")).mappings().all()
        ]
        a_planifier = sum(1 for p in parcours_rows if p.get("statut") == "A_PLANIFIER")

        recents = []
        for p in parcours_rows[:5]:
            recents.append({
                "patient": p.get("code_pseudonyme") or f"PAT-{p.get('id_patient', p.get('id_parcours'))}",
                "etapes": p.get("libelle") or p.get("nom") or "Parcours de soins",
                "praticien": p.get("praticien") or "—",
                "prioritaire": bool(p.get("prioritaire", False)),
                "statut": p.get("statut") or "A_PLANIFIER",
            })

        return {
            "stats": {
                "patients": patients_cnt,
                "praticiens": praticiens_cnt,
                "salles": salles_cnt,
                "parcoursAPlanifier": a_planifier,
            },
            "planningActif": {
                "nom": "Planning Actif (PostgreSQL)",
                "periode": "Semaine en cours",
                "solveur": "Gurobi (Exact)",
                "tauxOccupation": "84 %",
                "derniereGeneration": "Synchronisé avec la BDD",
            },
            "parcoursRecents": recents,
        }