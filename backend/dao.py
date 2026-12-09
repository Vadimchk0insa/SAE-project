import hashlib
import re
from datetime import datetime, date, time, timedelta
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import text

ENTITY_CONFIG = {
    "patients": {"table": "patient", "pk": "id_patient"},
    "praticiens": {"table": "praticien", "pk": "id_praticien"},
    "salles": {"table": "salle", "pk": "id_salle"},
    "equipements": {"table": "equipement", "pk": "id_equipement"},
    "disponibilites": {"table": "disponibilite", "pk": "id_dispo"},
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
        if entity == "utilisateurs" and "password" in payload:
            raw_pwd = str(payload.pop("password"))
            payload["password_hash"] = hashlib.sha256(raw_pwd.encode("utf-8")).hexdigest()

        filtered = {k: v for k, v in payload.items() if k in valid_cols and k != pk}
        if not filtered:
            raise ValueError("No valid date in BD")

        cols_sql = ", ".join(filtered.keys())
        vals_sql = ", ".join(f":{k}" for k in filtered.keys())
        query = text(f"INSERT INTO {table} ({cols_sql}) VALUES ({vals_sql}) RETURNING *")

        created = dict(db.execute(query, filtered).mappings().first())
        db.commit()
        created.pop("password_hash", None)
        return created

    @staticmethod
    def update_row(db: Session, entity: str, row_id: int, data: Dict[str, Any]) -> Optional[dict]:
        cfg = ENTITY_CONFIG[entity]
        table = cfg["table"]
        pk = cfg["pk"]
        valid_cols = BaseDAO._get_table_columns(db, table)

        payload = dict(data)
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
    def get_saved_plannings(db: Session) -> List[dict]:
        rows = db.execute(text("""
            SELECT id_planning, nom_scenario, date_generation, statut_solveur,
                   valeur_objectif, temps_execution_sec, est_actif
            FROM planning
            ORDER BY id_planning DESC
        """)).mappings().all()

        out = []
        for r in rows:
            match = re.match(r"^Scénario (\w+) \((.+)\)$", r["nom_scenario"] or "")
            dataset = match.group(1) if match else ""
            methode = match.group(2) if match else r["statut_solveur"]
            objectif = r["valeur_objectif"]
            out.append({
                "id": r["id_planning"],
                "nom": r["nom_scenario"],
                "date": r["date_generation"].strftime("%d/%m/%Y %H:%M") if r["date_generation"] else "",
                "dataset": dataset,
                "methode": methode,
                "objectif": f"{float(objectif):.1f}".replace(".", ",") if objectif is not None else "",
                "actif": r["est_actif"],
            })
        return out

    @staticmethod
    def save_planning(db: Session, dataset: str, methode: str, objectif_text: str, make_active: bool) -> dict:
        if make_active:
            db.execute(text("UPDATE planning SET est_actif = false"))

        objectif_value = None
        if objectif_text:
            try:
                objectif_value = float(str(objectif_text).replace(" ", "").replace(",", "."))
            except ValueError:
                objectif_value = None

        nom_scenario = f"Scénario {dataset} ({methode})"
        row = db.execute(text("""
            INSERT INTO planning (nom_scenario, date_generation, statut_solveur, valeur_objectif, est_actif)
            VALUES (:nom, now(), :methode, :objectif, :actif)
            RETURNING id_planning, nom_scenario, date_generation, statut_solveur, valeur_objectif, est_actif
        """), {"nom": nom_scenario, "methode": methode, "objectif": objectif_value, "actif": make_active}).mappings().first()
        db.commit()

        return {
            "id": row["id_planning"],
            "nom": row["nom_scenario"],
            "date": row["date_generation"].strftime("%d/%m/%Y %H:%M"),
            "dataset": dataset,
            "methode": methode,
            "objectif": objectif_text,
            "actif": row["est_actif"],
        }

    @staticmethod
    def activate_planning(db: Session, planning_id: int) -> Optional[dict]:
        exists = db.execute(text("SELECT 1 FROM planning WHERE id_planning = :id"), {"id": planning_id}).first()
        if not exists:
            return None
        db.execute(text("UPDATE planning SET est_actif = false"))
        db.execute(text("UPDATE planning SET est_actif = true WHERE id_planning = :id"), {"id": planning_id})
        db.commit()
        saved = BaseDAO.get_saved_plannings(db)
        return next((p for p in saved if p["id"] == planning_id), None)

    # ---- Ad hoc appointment creation (patient request / praticien follow-up) ----
    # `rendez_vous` requires a real id_etape, so we attach each ad hoc request to
    # a small parcours+etape created on the fly (labelled "Demande ponctuelle").
    SPECIALTY_TO_TYPE_RDV = {
        "Je ne sais pas → Médecine générale": "Consultation initiale",
        "Imagerie médicale (IRM / Échographie)": "Imagerie IRM",
        "Cardiologie ambulatoire": "Échographie cardiaque",
        "Consultation de suivi": "Consultation de suivi",
    }

    @staticmethod
    def _active_planning_id(db: Session) -> int:
        row = db.execute(text("SELECT id_planning FROM planning WHERE est_actif = true LIMIT 1")).first()
        if not row:
            row = db.execute(text("SELECT id_planning FROM planning ORDER BY id_planning LIMIT 1")).first()
        if not row:
            raise ValueError("Aucun planning disponible pour rattacher ce rendez-vous.")
        return row[0]

    @staticmethod
    def _is_free(db: Session, column: str, resource_id: int, start_dt: datetime, fin_dt: datetime) -> bool:
        """True if `resource_id` (a praticien or a salle) has no rendez_vous
        overlapping [start_dt, fin_dt). Two intervals overlap when
        existing.debut < new.fin AND existing.fin > new.debut."""
        conflict = db.execute(text(f"""
            SELECT 1 FROM rendez_vous
            WHERE {column} = :rid AND debut < :fin AND fin > :debut
            LIMIT 1
        """), {"rid": resource_id, "debut": start_dt, "fin": fin_dt}).first()
        return conflict is None

    @staticmethod
    def _equipement_has_capacity(db: Session, id_equipement: int, quantite: int, start_dt: datetime, fin_dt: datetime) -> bool:
        used = db.execute(text("""
            SELECT COUNT(*) FROM rendez_vous
            WHERE id_equipement = :eid AND debut < :fin AND fin > :debut
        """), {"eid": id_equipement, "debut": start_dt, "fin": fin_dt}).scalar() or 0
        return used < quantite

    @staticmethod
    def _create_ad_hoc_appointment(db: Session, *, id_patient: int, type_rdv_libelle: str, start_dt: datetime, origine: str) -> dict:
        type_rdv = db.execute(
            text("SELECT * FROM type_rdv WHERE libelle = :lib"), {"lib": type_rdv_libelle}
        ).mappings().first()
        if not type_rdv:
            raise ValueError(f"Type de rendez-vous « {type_rdv_libelle} » introuvable.")

        fin_dt = start_dt + timedelta(minutes=type_rdv["duree_minutes"])

        # All compatible praticiens, then keep only the ones actually free on this slot.
        candidate_praticiens = db.execute(text("""
            SELECT pr.* FROM praticien pr
            JOIN praticien_type_rdv ptr ON ptr.id_praticien = pr.id_praticien
            WHERE ptr.id_type_rdv = :tid
        """), {"tid": type_rdv["id_type_rdv"]}).mappings().all()
        if not candidate_praticiens:
            raise ValueError(f"Aucun praticien habilité pour « {type_rdv_libelle} ».")
        praticien = next(
            (p for p in candidate_praticiens if BaseDAO._is_free(db, "id_praticien", p["id_praticien"], start_dt, fin_dt)),
            None,
        )
        if praticien is None:
            raise ValueError(f"Tous les praticiens habilités pour « {type_rdv_libelle} » sont déjà pris sur ce créneau.")

        # Same idea for the room.
        candidate_salles = db.execute(
            text("SELECT * FROM salle WHERE type_salle = :t"), {"t": type_rdv["type_salle_requis"]}
        ).mappings().all()
        if not candidate_salles:
            raise ValueError(f"Aucune salle de type « {type_rdv['type_salle_requis']} ».")
        salle = next(
            (s for s in candidate_salles if BaseDAO._is_free(db, "id_salle", s["id_salle"], start_dt, fin_dt)),
            None,
        )
        if salle is None:
            raise ValueError(f"Toutes les salles de type « {type_rdv['type_salle_requis']} » sont déjà prises sur ce créneau.")

        # Equipment tracks a quantity rather than one-at-a-time, so compare
        # how many overlapping rendez_vous already use it against the stock.
        equipement = None
        if type_rdv["type_equipement_requis"]:
            candidate_equipements = db.execute(
                text("SELECT * FROM equipement WHERE type_equipement = :t"),
                {"t": type_rdv["type_equipement_requis"]},
            ).mappings().all()
            equipement = next(
                (e for e in candidate_equipements
                 if BaseDAO._equipement_has_capacity(db, e["id_equipement"], e["quantite_disponible"], start_dt, fin_dt)),
                None,
            )
            if equipement is None:
                raise ValueError(f"Aucun(e) « {type_rdv['type_equipement_requis']} » disponible sur ce créneau.")

        id_planning = BaseDAO._active_planning_id(db)

        parcours = db.execute(text("""
            INSERT INTO parcours (id_patient, libelle, statut)
            VALUES (:pid, :lib, 'PLANIFIE') RETURNING id_parcours
        """), {"pid": id_patient, "lib": f"Demande ponctuelle — {type_rdv_libelle}"}).mappings().first()

        etape = db.execute(text("""
            INSERT INTO etape_parcours (id_parcours, id_type_rdv, ordre)
            VALUES (:pc, :tid, 1) RETURNING id_etape
        """), {"pc": parcours["id_parcours"], "tid": type_rdv["id_type_rdv"]}).mappings().first()

        rdv = db.execute(text("""
            INSERT INTO rendez_vous (id_planning, id_etape, id_patient, id_praticien, id_salle, id_equipement, debut, fin, origine)
            VALUES (:planning, :etape, :patient, :praticien, :salle, :equipement, :debut, :fin, :origine)
            RETURNING id_rdv
        """), {
            "planning": id_planning,
            "etape": etape["id_etape"],
            "patient": id_patient,
            "praticien": praticien["id_praticien"],
            "salle": salle["id_salle"],
            "equipement": equipement["id_equipement"] if equipement else None,
            "debut": start_dt,
            "fin": fin_dt,
            "origine": origine,
        }).mappings().first()
        db.commit()

        return {
            "id_rdv": rdv["id_rdv"],
            "praticien_nom": praticien["nom"],
            "salle_nom": salle["nom"],
        }

    @staticmethod
    def request_appointment(db: Session, *, id_patient: int, specialty: str, date_str: str, slot: str) -> dict:
        type_rdv_libelle = BaseDAO.SPECIALTY_TO_TYPE_RDV.get(specialty)
        if not type_rdv_libelle:
            raise ValueError(f"Spécialité « {specialty} » inconnue.")
        start_dt = BaseDAO._parse_slot(date_str, slot)
        return BaseDAO._create_ad_hoc_appointment(
            db, id_patient=id_patient, type_rdv_libelle=type_rdv_libelle, start_dt=start_dt, origine="DEMANDE_PATIENT"
        )

    @staticmethod
    def plan_follow_up(db: Session, *, patient_code: str, type_label: str, date_str: str, slot: str) -> dict:
        patient = db.execute(
            text("SELECT id_patient FROM patient WHERE code_pseudonyme = :c"), {"c": patient_code}
        ).mappings().first()
        if not patient:
            raise ValueError(f"Patient « {patient_code} » introuvable.")
        start_dt = BaseDAO._parse_slot(date_str, slot)
        return BaseDAO._create_ad_hoc_appointment(
            db, id_patient=patient["id_patient"], type_rdv_libelle=type_label, start_dt=start_dt, origine="AJOUT_PRATICIEN"
        )

    @staticmethod
    def _parse_slot(date_str: str, slot: str) -> datetime:
        try:
            start_text, _end_text = [s.strip() for s in slot.split("–")]
        except ValueError:
            start_text = slot.strip()
        return datetime.fromisoformat(f"{date_str}T{start_text}")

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