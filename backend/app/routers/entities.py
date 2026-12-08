from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..mapping import (
    RESOURCE_TYPE_FROM_DB,
    RESOURCE_TYPE_TO_DB,
    resource_id_to_name,
    resource_name_to_id,
)

router = APIRouter()


# ============================= Patients =============================
# patient table has no "parcours"/"statut" column anymore (those moved to
# the `parcours` table). We attach the patient's most recent parcours, if
# any, so the admin table still shows something meaningful.

def _patient_out(db: Session, patient: models.Patient) -> dict:
    parcours = (
        db.query(models.Parcours)
        .filter_by(id_patient=patient.id_patient)
        .order_by(models.Parcours.id_parcours.desc())
        .first()
    )
    return {
        "id": patient.id_patient,
        "code_pseudonyme": patient.code_pseudonyme,
        "prioritaire": patient.prioritaire,
        "preferences": patient.preferences or "",
        "parcours": parcours.libelle if parcours else "—",
        "statut": parcours.statut if parcours else "A_PLANIFIER",
    }


@router.get("/patients")
def list_patients(db: Session = Depends(get_db)):
    patients = db.query(models.Patient).order_by(models.Patient.id_patient).all()
    return [_patient_out(db, p) for p in patients]


@router.post("/patients", status_code=201)
def create_patient(payload: schemas.PatientCreate, db: Session = Depends(get_db)):
    patient = models.Patient(**payload.model_dump())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return _patient_out(db, patient)


@router.put("/patients/{item_id}")
def update_patient(item_id: int, payload: schemas.PatientUpdate, db: Session = Depends(get_db)):
    patient = db.get(models.Patient, item_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient introuvable")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)
    db.commit()
    db.refresh(patient)
    return _patient_out(db, patient)


@router.delete("/patients/{item_id}", status_code=204)
def delete_patient(item_id: int, db: Session = Depends(get_db)):
    patient = db.get(models.Patient, item_id)
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient introuvable")
    db.delete(patient)  # cascades to parcours/utilisateur link
    db.commit()


# Patient-facing "preferences" page: saves free text tied to the logged-in
# patient's code_pseudonyme (sent as a query param by the frontend).
@router.put("/patients/by-code/{code_pseudonyme}/preferences")
def save_patient_preferences(code_pseudonyme: str, preferences: str, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter_by(code_pseudonyme=code_pseudonyme).first()
    if patient is None:
        raise HTTPException(status_code=404, detail="Patient introuvable")
    patient.preferences = preferences
    db.commit()
    db.refresh(patient)
    return _patient_out(db, patient)


# ============================= Praticiens =============================
def _praticien_out(p: models.Praticien) -> dict:
    return {
        "id": p.id_praticien,
        "nom": p.nom,
        "specialite": p.specialite,
        "capacite_max_jour": p.capacite_max_jour,
    }


@router.get("/praticiens")
def list_praticiens(db: Session = Depends(get_db)):
    return [_praticien_out(p) for p in db.query(models.Praticien).order_by(models.Praticien.id_praticien).all()]


@router.post("/praticiens", status_code=201)
def create_praticien(payload: schemas.PraticienCreate, db: Session = Depends(get_db)):
    p = models.Praticien(**payload.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return _praticien_out(p)


@router.put("/praticiens/{item_id}")
def update_praticien(item_id: int, payload: schemas.PraticienUpdate, db: Session = Depends(get_db)):
    p = db.get(models.Praticien, item_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Praticien introuvable")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(p, field, value)
    db.commit()
    db.refresh(p)
    return _praticien_out(p)


@router.delete("/praticiens/{item_id}", status_code=204)
def delete_praticien(item_id: int, db: Session = Depends(get_db)):
    p = db.get(models.Praticien, item_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Praticien introuvable")
    db.delete(p)
    db.commit()


# ============================= Salles =============================
def _salle_out(s: models.Salle) -> dict:
    return {"id": s.id_salle, "nom": s.nom, "type_salle": s.type_salle}


@router.get("/salles")
def list_salles(db: Session = Depends(get_db)):
    return [_salle_out(s) for s in db.query(models.Salle).order_by(models.Salle.id_salle).all()]


@router.post("/salles", status_code=201)
def create_salle(payload: schemas.SalleCreate, db: Session = Depends(get_db)):
    s = models.Salle(**payload.model_dump())
    db.add(s)
    db.commit()
    db.refresh(s)
    return _salle_out(s)


@router.put("/salles/{item_id}")
def update_salle(item_id: int, payload: schemas.SalleUpdate, db: Session = Depends(get_db)):
    s = db.get(models.Salle, item_id)
    if s is None:
        raise HTTPException(status_code=404, detail="Salle introuvable")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(s, field, value)
    db.commit()
    db.refresh(s)
    return _salle_out(s)


@router.delete("/salles/{item_id}", status_code=204)
def delete_salle(item_id: int, db: Session = Depends(get_db)):
    s = db.get(models.Salle, item_id)
    if s is None:
        raise HTTPException(status_code=404, detail="Salle introuvable")
    db.delete(s)
    db.commit()


# ============================= Equipements =============================
def _equipement_out(db: Session, e: models.Equipement) -> dict:
    salle = db.get(models.Salle, e.id_salle_fixe) if e.id_salle_fixe else None
    return {
        "id": e.id_equipement,
        "nom": e.nom,
        "type_equipement": e.type_equipement,
        "quantite_disponible": e.quantite_disponible,
        "salle_fixe": salle.nom if salle else "",
    }


def _resolve_salle_fixe(db: Session, salle_name: str) -> int | None:
    if not salle_name:
        return None
    salle = db.query(models.Salle).filter_by(nom=salle_name).first()
    if salle is None:
        raise HTTPException(status_code=400, detail=f"Salle « {salle_name} » introuvable.")
    return salle.id_salle


@router.get("/equipements")
def list_equipements(db: Session = Depends(get_db)):
    return [_equipement_out(db, e) for e in db.query(models.Equipement).order_by(models.Equipement.id_equipement).all()]


@router.post("/equipements", status_code=201)
def create_equipement(payload: schemas.EquipementCreate, db: Session = Depends(get_db)):
    data = payload.model_dump()
    salle_fixe = data.pop("salle_fixe", "")
    e = models.Equipement(**data, id_salle_fixe=_resolve_salle_fixe(db, salle_fixe))
    db.add(e)
    db.commit()
    db.refresh(e)
    return _equipement_out(db, e)


@router.put("/equipements/{item_id}")
def update_equipement(item_id: int, payload: schemas.EquipementUpdate, db: Session = Depends(get_db)):
    e = db.get(models.Equipement, item_id)
    if e is None:
        raise HTTPException(status_code=404, detail="Équipement introuvable")
    data = payload.model_dump(exclude_unset=True)
    if "salle_fixe" in data:
        e.id_salle_fixe = _resolve_salle_fixe(db, data.pop("salle_fixe"))
    for field, value in data.items():
        setattr(e, field, value)
    db.commit()
    db.refresh(e)
    return _equipement_out(db, e)


@router.delete("/equipements/{item_id}", status_code=204)
def delete_equipement(item_id: int, db: Session = Depends(get_db)):
    e = db.get(models.Equipement, item_id)
    if e is None:
        raise HTTPException(status_code=404, detail="Équipement introuvable")
    db.delete(e)
    db.commit()


# ============================= Disponibilites =============================
def _dispo_out(db: Session, d: models.Disponibilite) -> dict:
    return {
        "id": d.id_dispo,
        "ressource_type": RESOURCE_TYPE_FROM_DB.get(d.type_ressource, d.type_ressource),
        "ressource": resource_id_to_name(db, d.type_ressource, d.id_ressource),
        "debut": d.debut.isoformat(),
        "fin": d.fin.isoformat(),
    }


@router.get("/disponibilites")
def list_disponibilites(db: Session = Depends(get_db)):
    return [_dispo_out(db, d) for d in db.query(models.Disponibilite).order_by(models.Disponibilite.id_dispo).all()]


@router.post("/disponibilites", status_code=201)
def create_disponibilite(payload: schemas.DisponibiliteCreate, db: Session = Depends(get_db)):
    type_db = RESOURCE_TYPE_TO_DB.get(payload.ressource_type, payload.ressource_type.upper())
    id_ressource = resource_name_to_id(db, type_db, payload.ressource)
    d = models.Disponibilite(
        type_ressource=type_db,
        id_ressource=id_ressource,
        debut=payload.debut,
        fin=payload.fin,
    )
    db.add(d)
    db.commit()
    db.refresh(d)
    return _dispo_out(db, d)


@router.put("/disponibilites/{item_id}")
def update_disponibilite(item_id: int, payload: schemas.DisponibiliteUpdate, db: Session = Depends(get_db)):
    d = db.get(models.Disponibilite, item_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Disponibilité introuvable")
    data = payload.model_dump(exclude_unset=True)
    new_type_db = RESOURCE_TYPE_TO_DB.get(data.get("ressource_type"), d.type_ressource) if "ressource_type" in data else d.type_ressource
    if "ressource" in data:
        d.id_ressource = resource_name_to_id(db, new_type_db, data["ressource"])
    d.type_ressource = new_type_db
    if "debut" in data:
        d.debut = data["debut"]
    if "fin" in data:
        d.fin = data["fin"]
    db.commit()
    db.refresh(d)
    return _dispo_out(db, d)


@router.delete("/disponibilites/{item_id}", status_code=204)
def delete_disponibilite(item_id: int, db: Session = Depends(get_db)):
    d = db.get(models.Disponibilite, item_id)
    if d is None:
        raise HTTPException(status_code=404, detail="Disponibilité introuvable")
    db.delete(d)
    db.commit()


# ============================= Parcours =============================
def _parcours_out(db: Session, p: models.Parcours) -> dict:
    patient = db.get(models.Patient, p.id_patient)
    etapes = (
        db.query(models.EtapeParcours, models.TypeRdv)
        .join(models.TypeRdv, models.TypeRdv.id_type_rdv == models.EtapeParcours.id_type_rdv)
        .filter(models.EtapeParcours.id_parcours == p.id_parcours)
        .order_by(models.EtapeParcours.ordre)
        .all()
    )
    return {
        "id": p.id_parcours,
        "libelle": p.libelle or "",
        "patient": patient.code_pseudonyme if patient else "?",
        "etapes": " → ".join(type_rdv.libelle for _etape, type_rdv in etapes) or "—",
        "statut": p.statut,
    }


@router.get("/parcours")
def list_parcours(db: Session = Depends(get_db)):
    return [_parcours_out(db, p) for p in db.query(models.Parcours).order_by(models.Parcours.id_parcours).all()]


@router.post("/parcours", status_code=201)
def create_parcours(payload: schemas.ParcoursCreate, db: Session = Depends(get_db)):
    patient = db.query(models.Patient).filter_by(code_pseudonyme=payload.patient).first()
    if patient is None:
        raise HTTPException(status_code=400, detail=f"Patient « {payload.patient} » introuvable.")
    p = models.Parcours(id_patient=patient.id_patient, libelle=payload.libelle, statut=payload.statut)
    db.add(p)
    db.commit()
    db.refresh(p)
    return _parcours_out(db, p)


@router.put("/parcours/{item_id}")
def update_parcours(item_id: int, payload: schemas.ParcoursUpdate, db: Session = Depends(get_db)):
    p = db.get(models.Parcours, item_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Parcours introuvable")
    data = payload.model_dump(exclude_unset=True)
    if "patient" in data:
        patient = db.query(models.Patient).filter_by(code_pseudonyme=data.pop("patient")).first()
        if patient is None:
            raise HTTPException(status_code=400, detail="Patient introuvable.")
        p.id_patient = patient.id_patient
    for field, value in data.items():
        setattr(p, field, value)
    db.commit()
    db.refresh(p)
    return _parcours_out(db, p)


@router.delete("/parcours/{item_id}", status_code=204)
def delete_parcours(item_id: int, db: Session = Depends(get_db)):
    p = db.get(models.Parcours, item_id)
    if p is None:
        raise HTTPException(status_code=404, detail="Parcours introuvable")
    db.delete(p)
    db.commit()
