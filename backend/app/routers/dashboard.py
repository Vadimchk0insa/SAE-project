from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models
from ..database import get_db
from ..mapping import float_to_french_number

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard")
def get_dashboard_data(db: Session = Depends(get_db)):
    patients_count = db.query(models.Patient).count()
    praticiens_count = db.query(models.Praticien).count()
    salles_count = db.query(models.Salle).count()
    parcours_a_planifier = db.query(models.Parcours).filter_by(statut="A_PLANIFIER").count()

    planning_actif = db.query(models.Planning).filter_by(est_actif=True).first()

    recents = (
        db.query(models.Parcours, models.Patient)
        .join(models.Patient, models.Patient.id_patient == models.Parcours.id_patient)
        .order_by(models.Parcours.id_parcours.desc())
        .limit(4)
        .all()
    )

    def etapes_text(parcours_id: int) -> str:
        steps = (
            db.query(models.EtapeParcours, models.TypeRdv)
            .join(models.TypeRdv, models.TypeRdv.id_type_rdv == models.EtapeParcours.id_type_rdv)
            .filter(models.EtapeParcours.id_parcours == parcours_id)
            .order_by(models.EtapeParcours.ordre)
            .all()
        )
        return " → ".join(t.libelle for _e, t in steps) or "—"

    return {
        "stats": {
            "patients": patients_count,
            "praticiens": praticiens_count,
            "salles": salles_count,
            "parcoursAPlanifier": parcours_a_planifier,
        },
        "planningActif": (
            {
                "nom": planning_actif.nom_scenario,
                "periode": "—",
                "solveur": planning_actif.statut_solveur,
                "tauxOccupation": "—",
                "derniereGeneration": planning_actif.date_generation.strftime("%d/%m/%Y · %H:%M"),
                "valeurObjectif": float_to_french_number(planning_actif.valeur_objectif),
            }
            if planning_actif
            else None
        ),
        "parcoursRecents": [
            {
                "patient": patient.code_pseudonyme,
                "etapes": etapes_text(parcours.id_parcours),
                "praticien": "—",  # not derivable without a solved rendez_vous yet
                "prioritaire": patient.prioritaire,
                "statut": parcours.statut,
            }
            for parcours, patient in recents
        ],
    }
