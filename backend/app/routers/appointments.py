from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/appointments", tags=["appointments"])

# UI label (what the patient picks) -> type_rdv.libelle (what actually exists in the DB).
# Adjust this if your type_rdv table uses different wording.
SPECIALTY_TO_TYPE_RDV = {
    "Je ne sais pas → Médecine générale": "Consultation initiale",
    "Imagerie médicale (IRM / Échographie)": "Imagerie IRM",
    "Cardiologie ambulatoire": "Échographie cardiaque",
    "Consultation de suivi": "Consultation de suivi",
}

# Rough color per type, purely cosmetic (frontend calendar coloring).
TYPE_COLOR = {
    "Consultation initiale": "teal",
    "Consultation de suivi": "indigo",
    "Imagerie IRM": "blue",
    "Échographie cardiaque": "amber",
}


def _slot_to_times(date_str: str, slot: str) -> tuple[datetime, str, str]:
    try:
        start_text, end_text = [s.strip() for s in slot.split("–")]
    except ValueError:
        start_text = end_text = slot.strip()
    start_dt = datetime.fromisoformat(f"{date_str}T{start_text}")
    return start_dt, start_text, end_text


def _rendez_vous_out(db: Session, rdv: models.RendezVous) -> dict:
    etape = db.get(models.EtapeParcours, rdv.id_etape)
    type_rdv = db.get(models.TypeRdv, etape.id_type_rdv) if etape else None
    patient = db.get(models.Patient, rdv.id_patient)
    praticien = db.get(models.Praticien, rdv.id_praticien)
    salle = db.get(models.Salle, rdv.id_salle)
    equipement = db.get(models.Equipement, rdv.id_equipement) if rdv.id_equipement else None
    type_libelle = type_rdv.libelle if type_rdv else ""

    return {
        "id": rdv.id_rdv,
        "day": rdv.debut.weekday(),
        "hour": rdv.debut.strftime("%H:%M"),
        "end": rdv.fin.strftime("%H:%M"),
        "duree": int((rdv.fin - rdv.debut).total_seconds() // 60),
        "patient": patient.code_pseudonyme if patient else "?",
        "praticien": praticien.nom if praticien else "?",
        "salle": salle.nom if salle else "?",
        "equipement": equipement.nom if equipement else "",
        "type": type_libelle,
        "color": TYPE_COLOR.get(type_libelle, "teal"),
        "statut": "PLANIFIE",
    }


@router.get("")
def list_appointments(db: Session = Depends(get_db)):
    rdvs = db.query(models.RendezVous).order_by(models.RendezVous.id_rdv).all()
    return [_rendez_vous_out(db, r) for r in rdvs]


def _active_planning(db: Session) -> models.Planning:
    planning = db.query(models.Planning).filter_by(est_actif=True).first() or db.query(models.Planning).first()
    if planning is None:
        raise HTTPException(status_code=400, detail="Aucun planning disponible pour rattacher ce rendez-vous.")
    return planning


def _pick_praticien(db: Session, type_rdv: models.TypeRdv) -> models.Praticien:
    praticien = (
        db.query(models.Praticien)
        .join(models.PraticienTypeRdv, models.PraticienTypeRdv.id_praticien == models.Praticien.id_praticien)
        .filter(models.PraticienTypeRdv.id_type_rdv == type_rdv.id_type_rdv)
        .first()
    )
    if praticien is None:
        raise HTTPException(status_code=400, detail=f"Aucun praticien habilité pour « {type_rdv.libelle} ».")
    return praticien


def _pick_salle(db: Session, type_rdv: models.TypeRdv) -> models.Salle:
    salle = db.query(models.Salle).filter_by(type_salle=type_rdv.type_salle_requis).first()
    if salle is None:
        raise HTTPException(status_code=400, detail=f"Aucune salle de type « {type_rdv.type_salle_requis} ».")
    return salle


def _pick_equipement(db: Session, type_rdv: models.TypeRdv) -> models.Equipement | None:
    if not type_rdv.type_equipement_requis:
        return None
    return db.query(models.Equipement).filter_by(type_equipement=type_rdv.type_equipement_requis).first()


def _create_ad_hoc_appointment(
    db: Session, *, patient_code: str, type_rdv_libelle: str, start_dt: datetime, origine: str
) -> models.RendezVous:
    patient = db.query(models.Patient).filter_by(code_pseudonyme=patient_code).first()
    if patient is None:
        raise HTTPException(status_code=400, detail=f"Patient « {patient_code} » introuvable.")

    type_rdv = db.query(models.TypeRdv).filter_by(libelle=type_rdv_libelle).first()
    if type_rdv is None:
        raise HTTPException(status_code=400, detail=f"Type de rendez-vous « {type_rdv_libelle} » introuvable.")

    praticien = _pick_praticien(db, type_rdv)
    salle = _pick_salle(db, type_rdv)
    equipement = _pick_equipement(db, type_rdv)
    planning = _active_planning(db)

    # Ad hoc parcours/étape to attach this appointment to (rendez_vous requires
    # a real id_etape). Marked clearly so it's easy to tell apart from parcours
    # built by the real planning process.
    parcours = models.Parcours(id_patient=patient.id_patient, libelle=f"Demande ponctuelle — {type_rdv_libelle}", statut="PLANIFIE")
    db.add(parcours)
    db.flush()
    etape = models.EtapeParcours(id_parcours=parcours.id_parcours, id_type_rdv=type_rdv.id_type_rdv, ordre=1)
    db.add(etape)
    db.flush()

    rdv = models.RendezVous(
        id_planning=planning.id_planning,
        id_etape=etape.id_etape,
        id_patient=patient.id_patient,
        id_praticien=praticien.id_praticien,
        id_salle=salle.id_salle,
        id_equipement=equipement.id_equipement if equipement else None,
        debut=start_dt,
        fin=start_dt + timedelta(minutes=type_rdv.duree_minutes),
        origine=origine,
    )
    db.add(rdv)
    db.commit()
    db.refresh(rdv)
    return rdv


@router.post("/request")
def request_appointment(payload: schemas.RequestAppointmentBody, db: Session = Depends(get_db)):
    type_rdv_libelle = SPECIALTY_TO_TYPE_RDV.get(payload.specialty)
    if type_rdv_libelle is None:
        raise HTTPException(status_code=400, detail=f"Spécialité « {payload.specialty} » inconnue.")
    if not payload.patient:
        raise HTTPException(status_code=400, detail="Patient non identifié (reconnectez-vous).")

    start_dt, _start_text, _end_text = _slot_to_times(payload.date, payload.slot)
    rdv = _create_ad_hoc_appointment(
        db, patient_code=payload.patient, type_rdv_libelle=type_rdv_libelle, start_dt=start_dt, origine="DEMANDE_PATIENT"
    )
    praticien = db.get(models.Praticien, rdv.id_praticien)
    salle = db.get(models.Salle, rdv.id_salle)
    date_text = start_dt.strftime("%d/%m/%Y")

    return {
        "message": f"Rendez-vous confirmé le {date_text} ({payload.slot}) avec {praticien.nom}, {salle.nom}.",
        "appointment": _rendez_vous_out(db, rdv),
    }


@router.post("/follow-up")
def plan_follow_up(payload: schemas.FollowUpBody, db: Session = Depends(get_db)):
    start_dt, _start_text, _end_text = _slot_to_times(payload.date, payload.slot)
    rdv = _create_ad_hoc_appointment(
        db, patient_code=payload.patient, type_rdv_libelle=payload.type, start_dt=start_dt, origine="AJOUT_PRATICIEN"
    )
    date_text = start_dt.strftime("%d/%m/%Y")

    return {
        "message": f"{payload.type} planifié pour {payload.patient} le {date_text} ({payload.slot}).",
        "appointment": _rendez_vous_out(db, rdv),
    }
