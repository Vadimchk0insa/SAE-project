from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def _display_name(db: Session, user: models.Utilisateur) -> str:
    if user.role == "PRATICIEN" and user.id_praticien:
        p = db.get(models.Praticien, user.id_praticien)
        if p:
            return p.nom
    if user.role == "PATIENT" and user.id_patient:
        p = db.get(models.Patient, user.id_patient)
        if p:
            return p.code_pseudonyme
    return user.login


@router.post("/login", response_model=schemas.LoginResponse)
def login(payload: schemas.LoginRequest, db: Session = Depends(get_db)):
    user = db.query(models.Utilisateur).filter_by(login=payload.login).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Identifiant ou mot de passe incorrect")
    return schemas.LoginResponse(nom=_display_name(db, user), role=user.role)
