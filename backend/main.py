from typing import Optional, Dict, Any
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from database import get_db
from dao import BaseDAO, ENTITY_CONFIG
from auth import verify_password, create_access_token, get_current_user, require_roles

app = FastAPI(title="SAE Parcours de Soins API")

# Restrict CORS so only our React frontend can call the API from a browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class LoginRequest(BaseModel):
    login: str
    password: str


# Output schema (DTO): filters out password_hash so it is never leaked in API responses
class UserOut(BaseModel):
    id_user: int
    login: str
    nom: Optional[str] = None
    role: str
    id_praticien: Optional[int] = None
    id_patient: Optional[int] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


@app.get("/api/health")
def health_check():
    return {"status": "ok", "database": "sae_parcours_soins"}


@app.post("/api/auth/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = BaseDAO.get_user_for_auth(db, data.login)
    # Use a generic error message so we don't leak whether the login exists
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiant ou mot de passe incorrect",
        )

    token = create_access_token(user)
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
    }


@app.get("/api/auth/me", response_model=UserOut)
def read_me(current_user: dict = Depends(get_current_user)):
    return {
        "id_user": int(current_user["sub"]),
        "login": current_user["login"],
        "nom": current_user["login"],
        "role": current_user["role"],
        "id_praticien": current_user.get("id_praticien"),
        "id_patient": current_user.get("id_patient"),
    }


# Authenticated endpoints: require a valid JWT (any logged-in role)
@app.get("/api/dashboard")
def read_dashboard(
    db: Session = Depends(get_db),
    _: dict = Depends(get_current_user),
):
    return BaseDAO.get_dashboard_summary(db)


@app.get("/api/rendez-vous")
def read_appointments(
    db: Session = Depends(get_db),
    _: dict = Depends(get_current_user),
):
    return BaseDAO.get_all_appointments(db)

@app.post("/api/rendez-vous")
def create_appointment(
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_roles("ADMIN", "PRATICIEN")),
):
    try:
        return BaseDAO.create_appointment(db, payload, current_user)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))

# Admin-only endpoint (RBAC)
@app.get("/api/users", response_model=list[UserOut])
def read_users(
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    return BaseDAO.get_all_users(db)


# Whitelist check to prevent access to arbitrary tables
def _validate_entity(entity: str):
    if entity not in ENTITY_CONFIG:
        raise HTTPException(status_code=404, detail=f"Entité inconnue: {entity}")


@app.get("/api/{entity}")
def list_entity(
    entity: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user),
):
    _validate_entity(entity)
    # Extra check: only ADMIN can list user accounts
    if entity == "utilisateurs" and current_user.get("role") != "ADMIN":
        raise HTTPException(status_code=403, detail="Accès réservé aux administrateurs")
    return BaseDAO.get_rows(db, entity)


# Write operations (Create / Update / Delete) are restricted to ADMIN role
@app.post("/api/{entity}")
def create_entity(
    entity: str,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    _validate_entity(entity)
    try:
        return BaseDAO.add_row(db, entity, payload)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/{entity}/{row_id}")
def edit_entity(
    entity: str,
    row_id: int,
    payload: Dict[str, Any],
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    _validate_entity(entity)
    updated = BaseDAO.update_row(db, entity, row_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Enregistrement introuvable")
    return updated


@app.delete("/api/{entity}/{row_id}")
def remove_entity(
    entity: str,
    row_id: int,
    db: Session = Depends(get_db),
    _: dict = Depends(require_roles("ADMIN")),
):
    _validate_entity(entity)
    if not BaseDAO.delete_row(db, entity, row_id):
        raise HTTPException(status_code=404, detail="Enregistrement introuvable")
    return {"deleted": True, "id": row_id}