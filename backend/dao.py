import hashlib
from datetime import datetime, date, time, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import text
import re
import hashlib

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
    def _resolve_user_links(
        db: Session,
        payload: Dict[str, Any],
        is_create: bool = True,
        exclude_user_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        # Hash plain password with SHA-256 before saving user credentials in DB
        if payload.get("password"):
            raw_pwd = str(payload.pop("password"))
            payload["password_hash"] = hashlib.sha256(raw_pwd.encode("utf-8")).hexdigest()
        elif is_create:
            raise ValueError("Mot de passe obligatoire.")

        role = payload.get("role")
        lie_a = str(payload.pop("lie_a", "") or "").strip()
        if lie_a == "—":
            lie_a = ""

        if role == "ADMIN":
            payload["id_praticien"] = None
            payload["id_patient"] = None

        elif role == "PRATICIEN":
            if not lie_a and not payload.get("id_praticien"):
                raise ValueError("Indiquez le nom ou l'ID du praticien dans 'Lié à'.")
            if lie_a:
                match_id = re.search(r"(?:^|#)(\d+)$", lie_a)
                if match_id:
                    prat_id = int(match_id.group(1))
                    row = db.execute(
                        text("SELECT id_praticien FROM praticien WHERE id_praticien = :id"),
                        {"id": prat_id},
                    ).first()
                    if not row:
                        raise ValueError(f"Praticien #{prat_id} introuvable.")
                else:
                    row = db.execute(
                        text("SELECT id_praticien FROM praticien WHERE LOWER(nom) = LOWER(:nom)"),
                        {"nom": lie_a},
                    ).first()
                    if row:
                        prat_id = row[0]
                    else:
                        # Auto-create practitioner profile if it does not exist yet
                        prat_cols = BaseDAO._get_table_columns(db, "praticien")
                        new_prat = {"nom": lie_a}
                        if "specialite" in prat_cols:
                            new_prat["specialite"] = "Médecine générale"
                        if "capacite_max_jour" in prat_cols:
                            new_prat["capacite_max_jour"] = 8
                        cols_s = ", ".join(new_prat.keys())
                        vals_s = ", ".join(f":{k}" for k in new_prat.keys())
                        prat_id = db.execute(
                            text(f"INSERT INTO praticien ({cols_s}) VALUES ({vals_s}) RETURNING id_praticien"),
                            new_prat,
                        ).scalar()

                # Ensure 1-to-1 link is not already taken by another user account
                dup_sql = "SELECT login FROM utilisateur WHERE id_praticien = :pid"
                params = {"pid": prat_id}
                if exclude_user_id is not None:
                    dup_sql += " AND id_user != :uid"
                    params["uid"] = exclude_user_id
                existing = db.execute(text(dup_sql), params).first()
                if existing:
                    raise ValueError(f"Ce praticien est déjà lié au compte '{existing[0]}'.")

                payload["id_praticien"] = prat_id
            payload["id_patient"] = None

        elif role == "PATIENT":
            if not lie_a and not payload.get("id_patient"):
                raise ValueError("Indiquez le code ou l'ID du patient dans 'Lié à'.")
            if lie_a:
                pat_cols = BaseDAO._get_table_columns(db, "patient")
                pat_code_col = _pick_col(pat_cols, ["code_pseudonyme", "code", "nom"])
                match_id = re.search(r"(?:^|#)(\d+)$", lie_a)
                if match_id:
                    pat_id = int(match_id.group(1))
                    row = db.execute(
                        text("SELECT id_patient FROM patient WHERE id_patient = :id"),
                        {"id": pat_id},
                    ).first()
                    if not row:
                        raise ValueError(f"Patient #{pat_id} introuvable.")
                else:
                    row = None
                    if pat_code_col:
                        row = db.execute(
                            text(f"SELECT id_patient FROM patient WHERE LOWER({pat_code_col}) = LOWER(:code)"),
                            {"code": lie_a},
                        ).first()
                    if row:
                        pat_id = row[0]
                    elif pat_code_col:
                        # Auto-create patient record if code does not exist yet
                        new_pat = {pat_code_col: lie_a}
                        if "prioritaire" in pat_cols:
                            new_pat["prioritaire"] = False
                        if "statut" in pat_cols:
                            new_pat["statut"] = "A_PLANIFIER"
                        cols_s = ", ".join(new_pat.keys())
                        vals_s = ", ".join(f":{k}" for k in new_pat.keys())
                        pat_id = db.execute(
                            text(f"INSERT INTO patient ({cols_s}) VALUES ({vals_s}) RETURNING id_patient"),
                            new_pat,
                        ).scalar()
                    else:
                        raise ValueError(f"Patient '{lie_a}' introuvable.")

                # Ensure 1-to-1 link is not already taken by another user account
                dup_sql = "SELECT login FROM utilisateur WHERE id_patient = :pid"
                params = {"pid": pat_id}
                if exclude_user_id is not None:
                    dup_sql += " AND id_user != :uid"
                    params["uid"] = exclude_user_id
                existing = db.execute(text(dup_sql), params).first()
                if existing:
                    raise ValueError(f"Ce patient est déjà lié au compte '{existing[0]}'.")

                payload["id_patient"] = pat_id
            payload["id_praticien"] = None

        return payload

    @staticmethod
    def add_row(db: Session, entity: str, data: Dict[str, Any]) -> dict:
        cfg = ENTITY_CONFIG[entity]
        table = cfg["table"]
        pk = cfg["pk"]
        valid_cols = BaseDAO._get_table_columns(db, table)

        payload = dict(data)
        if entity == "utilisateurs":
            payload = BaseDAO._resolve_user_links(db, payload, is_create=True)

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
        if entity == "utilisateurs":
            payload = BaseDAO._resolve_user_links(
                db, payload, is_create=False, exclude_user_id=row_id
            )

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

    @staticmethod
    def create_appointment(db: Session, data: Dict[str, Any], current_user: dict) -> dict:
        rdv_cols = BaseDAO._get_table_columns(db, "rendez_vous")
        if not rdv_cols:
            raise ValueError("Table 'rendez_vous' introuvable dans la base.")

        # 1. Resolve patient ID (from id_patient or code like "PAT-001")
        pat_id = data.get("id_patient")
        if not pat_id and data.get("patient"):
            pat_cols = BaseDAO._get_table_columns(db, "patient")
            pat_code_col = _pick_col(pat_cols, ["code_pseudonyme", "code", "nom"])
            if pat_code_col:
                pat_id = db.execute(
                    text(f"SELECT id_patient FROM patient WHERE LOWER({pat_code_col}) = LOWER(:code)"),
                    {"code": str(data["patient"]).strip()},
                ).scalar()
        if not pat_id:
            raise ValueError("Patient introuvable dans la base.")

        # 2. Resolve practitioner ID (from payload or logged-in PRATICIEN token)
        prat_id = data.get("id_praticien") or current_user.get("id_praticien")
        if not prat_id and data.get("praticien"):
            prat_id = db.execute(
                text("SELECT id_praticien FROM praticien WHERE LOWER(nom) = LOWER(:nom)"),
                {"nom": str(data["praticien"]).strip()},
            ).scalar()
        if not prat_id:
            prat_id = db.execute(text("SELECT id_praticien FROM praticien ORDER BY id_praticien LIMIT 1")).scalar()

        # 3. Parse date and time slot (supports "09:00 – 09:30" or separate hour/end)
        date_str = str(data.get("date") or datetime.now().strftime("%Y-%m-%d")).strip()
        if "." in date_str:
            parts = date_str.split(".")
            if len(parts) == 3:
                date_str = f"{parts[2]}-{parts[1]}-{parts[0]}"

        slot_str = str(data.get("slot") or data.get("creneau") or "")
        if "-" in slot_str or "–" in slot_str:
            sep = "–" if "–" in slot_str else "-"
            h_start, h_end = [s.strip() for s in slot_str.split(sep, 1)]
        else:
            h_start = str(data.get("hour") or "09:00").strip()
            h_end = str(data.get("end") or "09:30").strip()

        start_dt = datetime.fromisoformat(f"{date_str}T{h_start}")
        end_dt = datetime.fromisoformat(f"{date_str}T{h_end}")
        duree_min = max(15, int((end_dt - start_dt).total_seconds() // 60))

        # 4. Build insert dictionary matching existing DB columns
        insert_data: Dict[str, Any] = {}

        if "id_planning" in rdv_cols:
            planning_id = data.get("id_planning") or db.execute(
                text("SELECT id_planning FROM planning ORDER BY id_planning DESC LIMIT 1")
            ).scalar()
            if not planning_id:
                plan_cols_info = db.execute(text("""
                    SELECT column_name, data_type, is_nullable, column_default
                    FROM information_schema.columns
                    WHERE table_schema = 'public' AND table_name = 'planning'
                """)).mappings().all()
                p_insert: Dict[str, Any] = {}
                for col in plan_cols_info:
                    cname = col["column_name"]
                    if cname == "id_planning" or col["column_default"] is not None:
                        continue
                    if cname in ("nom", "libelle", "titre"):
                        p_insert[cname] = "Planning Manuel"
                    elif cname in ("statut", "status", "etat"):
                        p_insert[cname] = "ACTIF"
                    elif cname in ("solveur", "algorithme", "methode"):
                        p_insert[cname] = "MANUEL"
                    elif col["is_nullable"] == "NO":
                        dtype = col["data_type"]
                        if "timestamp" in dtype or "date" in dtype:
                            p_insert[cname] = start_dt.date() if dtype == "date" else start_dt
                        elif "int" in dtype or "numeric" in dtype:
                            p_insert[cname] = 1
                        elif "bool" in dtype:
                            p_insert[cname] = True
                        else:
                            p_insert[cname] = "Manuel"
                if p_insert:
                    c_p = ", ".join(p_insert.keys())
                    v_p = ", ".join(f":{k}" for k in p_insert.keys())
                    planning_id = db.execute(
                        text(f"INSERT INTO planning ({c_p}) VALUES ({v_p}) RETURNING id_planning"),
                        p_insert,
                    ).scalar()
                else:
                    planning_id = db.execute(
                        text("INSERT INTO planning DEFAULT VALUES RETURNING id_planning")
                    ).scalar()
            insert_data["id_planning"] = planning_id

        if "id_patient" in rdv_cols:
            insert_data["id_patient"] = pat_id

        if "id_parcours" in rdv_cols:
            parcours_id = db.execute(
                text("SELECT id_parcours FROM parcours WHERE id_patient = :pid ORDER BY id_parcours DESC LIMIT 1"),
                {"pid": pat_id},
            ).scalar()
            if not parcours_id:
                p_cols = BaseDAO._get_table_columns(db, "parcours")
                p_payload = {"id_patient": pat_id}
                if "libelle" in p_cols:
                    p_payload["libelle"] = data.get("type") or "Parcours de suivi"
                if "statut" in p_cols:
                    p_payload["statut"] = "PLANIFIE"
                c_s = ", ".join(p_payload.keys())
                v_s = ", ".join(f":{k}" for k in p_payload.keys())
                parcours_id = db.execute(
                    text(f"INSERT INTO parcours ({c_s}) VALUES ({v_s}) RETURNING id_parcours"),
                    p_payload,
                ).scalar()
            insert_data["id_parcours"] = parcours_id

        if "id_etape" in rdv_cols:
            etape_id = data.get("id_etape")
            if not etape_id:
                etape_table = db.execute(text("""
                    SELECT table_name
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                      AND column_name = 'id_etape'
                      AND table_name != 'rendez_vous'
                    LIMIT 1
                """)).scalar()

                if etape_table:
                    etape_cols_info = db.execute(text("""
                        SELECT column_name, data_type, is_nullable, column_default
                        FROM information_schema.columns
                        WHERE table_schema = 'public' AND table_name = :t
                    """), {"t": etape_table}).mappings().all()
                    etape_col_names = {c["column_name"] for c in etape_cols_info}

                    label_col = _pick_col(etape_col_names, ["libelle", "nom", "type_soin", "type", "titre", "description"])
                    if label_col and data.get("type"):
                        etape_id = db.execute(
                            text(f"SELECT id_etape FROM {etape_table} WHERE LOWER({label_col}) = LOWER(:lbl) LIMIT 1"),
                            {"lbl": str(data["type"]).strip()},
                        ).scalar()

                    if not etape_id:
                        etape_id = db.execute(
                            text(f"SELECT id_etape FROM {etape_table} ORDER BY id_etape LIMIT 1")
                        ).scalar()

                    if not etape_id:
                        e_insert: Dict[str, Any] = {}
                        for col in etape_cols_info:
                            cname = col["column_name"]
                            if cname == "id_etape" or col["column_default"] is not None:
                                continue
                            if cname == "id_parcours":
                                p_id = insert_data.get("id_parcours") or db.execute(
                                    text("SELECT id_parcours FROM parcours ORDER BY id_parcours LIMIT 1")
                                ).scalar()
                                if p_id:
                                    e_insert["id_parcours"] = p_id
                            elif cname in ("libelle", "nom", "type_soin", "type", "titre"):
                                e_insert[cname] = data.get("type") or "Consultation de suivi"
                            elif col["is_nullable"] == "NO":
                                dtype = col["data_type"]
                                if "int" in dtype or "numeric" in dtype:
                                    e_insert[cname] = 1
                                elif "bool" in dtype:
                                    e_insert[cname] = False
                                else:
                                    e_insert[cname] = "Suivi"
                        if e_insert:
                            c_e = ", ".join(e_insert.keys())
                            v_e = ", ".join(f":{k}" for k in e_insert.keys())
                            etape_id = db.execute(
                                text(f"INSERT INTO {etape_table} ({c_e}) VALUES ({v_e}) RETURNING id_etape"),
                                e_insert,
                            ).scalar()

            if etape_id:
                insert_data["id_etape"] = etape_id

        if "id_praticien" in rdv_cols and prat_id:
            insert_data["id_praticien"] = prat_id

        if "id_salle" in rdv_cols:
            salle_id = data.get("id_salle") or db.execute(
                text("SELECT id_salle FROM salle ORDER BY id_salle LIMIT 1")
            ).scalar()
            if salle_id:
                insert_data["id_salle"] = salle_id

        start_col = _pick_col(rdv_cols, ["date_debut", "debut", "heure_debut", "creneau_debut", "date_rdv"])
        end_col = _pick_col(rdv_cols, ["date_fin", "fin", "heure_fin", "creneau_fin"])
        duree_col = _pick_col(rdv_cols, ["duree", "duree_minutes", "duration"])
        type_col = _pick_col(rdv_cols, ["type_rdv", "type_soin", "type", "libelle", "motif", "etape"])
        statut_col = _pick_col(rdv_cols, ["statut", "status", "etat"])

        if start_col:
            insert_data[start_col] = start_dt
        if end_col:
            insert_data[end_col] = end_dt
        if duree_col:
            insert_data[duree_col] = duree_min
        if type_col:
            insert_data[type_col] = data.get("type") or "Consultation de suivi"
        if statut_col:
            insert_data[statut_col] = "PLANIFIE"

        cols_sql = ", ".join(insert_data.keys())
        vals_sql = ", ".join(f":{k}" for k in insert_data.keys())
        db.execute(text(f"INSERT INTO rendez_vous ({cols_sql}) VALUES ({vals_sql})"), insert_data)
        db.commit()

        all_rdvs = BaseDAO.get_all_appointments(db)
        return all_rdvs[-1] if all_rdvs else {"status": "created"}
