from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..security import hash_password

router = APIRouter(prefix="/utilisateurs", tags=["utilisateurs"])


def _user_out(db: Session, u: models.Utilisateur) -> dict:
    lie_a = "—"
    if u.role == "PRATICIEN" and u.id_praticien:
        p = db.get(models.Praticien, u.id_praticien)
        lie_a = p.nom if p else "—"
    elif u.role == "PATIENT" and u.id_patient:
        p = db.get(models.Patient, u.id_patient)
        lie_a = p.code_pseudonyme if p else "—"
    return {"id": u.id_user, "login": u.login, "role": u.role, "lie_a": lie_a}


def _resolve_lie_a(db: Session, role: str, lie_a: str) -> dict:
    """Returns {'id_praticien': ..., 'id_patient': ...} per the DB's CHECK constraint."""
    if role == "PRATICIEN":
        p = db.query(models.Praticien).filter_by(nom=lie_a).first()
        if p is None:
            raise HTTPException(status_code=400, detail=f"Praticien « {lie_a} » introuvable.")
        return {"id_praticien": p.id_praticien, "id_patient": None}
    if role == "PATIENT":
        p = db.query(models.Patient).filter_by(code_pseudonyme=lie_a).first()
        if p is None:
            raise HTTPException(status_code=400, detail=f"Patient « {lie_a} » introuvable.")
        return {"id_praticien": None, "id_patient": p.id_patient}
    return {"id_praticien": None, "id_patient": None}  # ADMIN


@router.get("")
def list_users(db: Session = Depends(get_db)):
    return [_user_out(db, u) for u in db.query(models.Utilisateur).order_by(models.Utilisateur.id_user).all()]


@router.post("", status_code=201)
def create_user(payload: schemas.UtilisateurCreate, db: Session = Depends(get_db)):
    if db.query(models.Utilisateur).filter_by(login=payload.login).first():
        raise HTTPException(status_code=409, detail="Ce login existe déjà")

    links = _resolve_lie_a(db, payload.role, payload.lie_a)
    user = models.Utilisateur(
        login=payload.login,
        role=payload.role,
        password_hash=hash_password(payload.password),
        **links,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return _user_out(db, user)


@router.put("/{item_id}")
def update_user(item_id: int, payload: schemas.UtilisateurUpdate, db: Session = Depends(get_db)):
    user = db.get(models.Utilisateur, item_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")

    data = payload.model_dump(exclude_unset=True)
    password = data.pop("password", None)
    role = data.get("role", user.role)
    lie_a = data.pop("lie_a", None)

    if lie_a is not None or "role" in data:
        links = _resolve_lie_a(db, role, lie_a if lie_a is not None else "")
        user.id_praticien = links["id_praticien"]
        user.id_patient = links["id_patient"]

    for field, value in data.items():
        setattr(user, field, value)
    if password:
        user.password_hash = hash_password(password)

    db.commit()
    db.refresh(user)
    return _user_out(db, user)


@router.delete("/{item_id}", status_code=204)
def delete_user(item_id: int, db: Session = Depends(get_db)):
    user = db.get(models.Utilisateur, item_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    db.delete(user)
    db.commit()
