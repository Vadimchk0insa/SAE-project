"""Small translation helpers shared by several routers: the frontend was
built against a simplified mock schema, so these convert its labels/shapes
to and from the real DB's column values.
"""

from fastapi import HTTPException
from sqlalchemy.orm import Session

from . import models

# Frontend shows 'Patient' | 'Praticien' | 'Salle' | 'Équipement'
# DB check constraint requires 'PATIENT' | 'PRATICIEN' | 'SALLE' | 'EQUIPEMENT'
RESOURCE_TYPE_TO_DB = {
    "Patient": "PATIENT",
    "Praticien": "PRATICIEN",
    "Salle": "SALLE",
    "Équipement": "EQUIPEMENT",
    "Equipement": "EQUIPEMENT",
}
RESOURCE_TYPE_FROM_DB = {
    "PATIENT": "Patient",
    "PRATICIEN": "Praticien",
    "SALLE": "Salle",
    "EQUIPEMENT": "Équipement",
}

_RESOURCE_MODEL = {
    "PATIENT": (models.Patient, "id_patient", "code_pseudonyme"),
    "PRATICIEN": (models.Praticien, "id_praticien", "nom"),
    "SALLE": (models.Salle, "id_salle", "nom"),
    "EQUIPEMENT": (models.Equipement, "id_equipement", "nom"),
}


def resource_name_to_id(db: Session, type_ressource_db: str, name: str) -> int:
    """'Dr Martin' + 'PRATICIEN' -> praticien.id_praticien, etc."""
    model, id_col, name_col = _RESOURCE_MODEL[type_ressource_db]
    obj = db.query(model).filter(getattr(model, name_col) == name).first()
    if obj is None:
        raise HTTPException(status_code=400, detail=f"Ressource « {name} » introuvable ({type_ressource_db}).")
    return getattr(obj, id_col)


def resource_id_to_name(db: Session, type_ressource_db: str, resource_id: int) -> str:
    model, id_col, name_col = _RESOURCE_MODEL[type_ressource_db]
    obj = db.get(model, resource_id)
    return getattr(obj, name_col) if obj else "?"


def french_number_to_float(text: str) -> float | None:
    """'842,5' -> 842.5. Returns None if it can't be parsed."""
    if not text:
        return None
    try:
        return float(text.replace(" ", "").replace("\u202f", "").replace(",", "."))
    except ValueError:
        return None


def float_to_french_number(value) -> str:
    if value is None:
        return ""
    return f"{float(value):.1f}".replace(".", ",")
