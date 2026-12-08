import re
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..mapping import float_to_french_number, french_number_to_float

router = APIRouter(prefix="/planning", tags=["planning"])

# NOTE: no real solver is wired in yet. Replace this block with a call into
# your Gurobi / heuristic module when it's ready; everything below it
# (saving, activating, reading back) already talks to the real `planning`
# table, it just needs a real valeur_objectif / temps_execution_sec.
FAKE_RESULTS = {
    "small": {
        "Gurobi": {"temps": "1,42 s", "objectif": "842,5", "gap": "0,00 %"},
        "Heuristique": {"temps": "0,18 s", "objectif": "861,3", "gap": "2,23 %"},
    },
    "medium": {
        "Gurobi": {"temps": "38,70 s", "objectif": "2 310,4", "gap": "1,10 %"},
        "Heuristique": {"temps": "1,05 s", "objectif": "2 402,9", "gap": "4,00 %"},
    },
    "large": {
        "Gurobi": {"temps": "300 s (limite)", "objectif": "6 905,0", "gap": "9,80 %"},
        "Heuristique": {"temps": "6,40 s", "objectif": "6 480,2", "gap": "—"},
    },
}

_NOM_RE = re.compile(r"^Scénario (\w+) \((.+)\)$")


def _planning_out(p: models.Planning) -> dict:
    match = _NOM_RE.match(p.nom_scenario or "")
    dataset = match.group(1) if match else ""
    methode = match.group(2) if match else p.statut_solveur
    return {
        "id": p.id_planning,
        "nom": p.nom_scenario,
        "date": p.date_generation.strftime("%d/%m/%Y %H:%M") if p.date_generation else "",
        "dataset": dataset,
        "methode": methode,
        "objectif": float_to_french_number(p.valeur_objectif),
        "actif": p.est_actif,
    }


@router.post("/run")
def run_planning(payload: schemas.RunPlanningRequest, db: Session = Depends(get_db)):
    if payload.simulateInfeasible:
        return {
            "status": "INFAISABLE",
            "message": "Instance infaisable : ajustez les disponibilités ou les contraintes.",
            "details": "Au moins un parcours n'a aucun créneau commun avec un praticien habilité.",
        }

    dataset_results = FAKE_RESULTS.get(payload.dataset)
    if dataset_results is None:
        raise HTTPException(status_code=400, detail="dataset inconnu (small | medium | large)")
    result = dataset_results.get(payload.method)
    if result is None:
        raise HTTPException(status_code=400, detail="method inconnue (Gurobi | Heuristique)")

    from .appointments import _rendez_vous_out  # local import to avoid a circular import at module load

    appointments = [_rendez_vous_out(db, r) for r in db.query(models.RendezVous).order_by(models.RendezVous.id_rdv).all()]

    return {
        "status": "PLANIFIE",
        "tempsExecution": result["temps"],
        "valeurObjectif": result["objectif"],
        "gap": result["gap"],
        "attenteMoyenne": "14 min",
        "tauxOccupation": "84 %",
        "delaiGlobal": "2h 15m",
        "appointments": appointments,
    }


@router.get("/saved")
def get_saved_plannings(db: Session = Depends(get_db)):
    plannings = db.query(models.Planning).order_by(models.Planning.id_planning.desc()).all()
    return [_planning_out(p) for p in plannings]


@router.post("/save", status_code=201)
def save_planning(payload: schemas.SavePlanningRequest, db: Session = Depends(get_db)):
    if payload.makeActive:
        db.query(models.Planning).update({models.Planning.est_actif: False})

    planning = models.Planning(
        nom_scenario=f"Scénario {payload.dataset} ({payload.methode})",
        date_generation=datetime.now(),
        statut_solveur=payload.methode,
        valeur_objectif=french_number_to_float(payload.objectif),
        est_actif=payload.makeActive,
    )
    db.add(planning)
    db.commit()
    db.refresh(planning)
    return _planning_out(planning)


@router.post("/activate/{planning_id}")
def activate_planning(planning_id: int, db: Session = Depends(get_db)):
    planning = db.get(models.Planning, planning_id)
    if planning is None:
        raise HTTPException(status_code=404, detail="Planning introuvable")
    db.query(models.Planning).update({models.Planning.est_actif: False})
    planning.est_actif = True
    db.commit()
    db.refresh(planning)
    return _planning_out(planning)
