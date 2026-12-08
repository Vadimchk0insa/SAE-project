"""Request-body schemas only. Responses are built as plain dicts in the
routers (see app/mapping.py) because every entity needs a translation step
between the real DB columns and the shape the frontend already expects
(e.g. a generic "id", or a resource name instead of a foreign key).
Pydantic still validates everything coming IN from the browser.
"""

from typing import Optional

from pydantic import BaseModel, ConfigDict


class _Lenient(BaseModel):
    """Base for inputs: ignores any extra field the frontend sends that we
    don't have a column for (e.g. the frontend sends newDefaults like
    parcours/statut when creating a patient, which now live in another table).
    """

    model_config = ConfigDict(extra="ignore")


# ---------- Patients ----------
class PatientCreate(_Lenient):
    code_pseudonyme: str
    prioritaire: bool = False
    preferences: str = ""


class PatientUpdate(_Lenient):
    code_pseudonyme: Optional[str] = None
    prioritaire: Optional[bool] = None
    preferences: Optional[str] = None


# ---------- Praticiens ----------
class PraticienCreate(_Lenient):
    nom: str
    specialite: str = ""
    capacite_max_jour: int = 8


class PraticienUpdate(_Lenient):
    nom: Optional[str] = None
    specialite: Optional[str] = None
    capacite_max_jour: Optional[int] = None


# ---------- Salles ----------
class SalleCreate(_Lenient):
    nom: str
    type_salle: str = ""


class SalleUpdate(_Lenient):
    nom: Optional[str] = None
    type_salle: Optional[str] = None


# ---------- Equipements ----------
class EquipementCreate(_Lenient):
    nom: str
    type_equipement: str = ""
    quantite_disponible: int = 1
    salle_fixe: str = ""  # resolved to id_salle_fixe by looking up salle.nom


class EquipementUpdate(_Lenient):
    nom: Optional[str] = None
    type_equipement: Optional[str] = None
    quantite_disponible: Optional[int] = None
    salle_fixe: Optional[str] = None


# ---------- Disponibilites ----------
class DisponibiliteCreate(_Lenient):
    ressource_type: str  # 'Patient' | 'Praticien' | 'Salle' | 'Équipement' (as shown in the UI)
    ressource: str  # resource NAME, resolved to id_ressource server-side
    debut: str
    fin: str


class DisponibiliteUpdate(_Lenient):
    ressource_type: Optional[str] = None
    ressource: Optional[str] = None
    debut: Optional[str] = None
    fin: Optional[str] = None


# ---------- Parcours ----------
class ParcoursCreate(_Lenient):
    libelle: str = ""
    patient: str  # code_pseudonyme, resolved to id_patient
    statut: str = "A_PLANIFIER"
    # NOTE: "etapes" (the free-text step sequence) is read-only here - see
    # README "Limites connues". Creating one from the admin form only creates
    # the parcours row itself, not its structured steps.


class ParcoursUpdate(_Lenient):
    libelle: Optional[str] = None
    patient: Optional[str] = None
    statut: Optional[str] = None


# ---------- Utilisateurs ----------
class UtilisateurCreate(_Lenient):
    login: str
    role: str
    lie_a: str = "—"  # praticien.nom or patient.code_pseudonyme, resolved server-side
    password: str


class UtilisateurUpdate(_Lenient):
    login: Optional[str] = None
    role: Optional[str] = None
    lie_a: Optional[str] = None
    password: Optional[str] = None


# ---------- Auth ----------
class LoginRequest(BaseModel):
    login: str
    password: str


class LoginResponse(BaseModel):
    nom: str
    role: str


# ---------- Appointments ----------
class RequestAppointmentBody(_Lenient):
    specialty: str
    date: str
    slot: str
    patient: str = ""


class FollowUpBody(_Lenient):
    patient: str
    type: str
    date: str
    slot: str
    praticien: str = ""


# ---------- Planning ----------
class RunPlanningRequest(_Lenient):
    dataset: str
    method: str
    simulateInfeasible: bool = False


class SavePlanningRequest(_Lenient):
    dataset: str
    methode: str
    objectif: str
    makeActive: bool = False
