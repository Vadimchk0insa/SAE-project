"""The utilisateur.password_hash values in bdd_rempli.sql are placeholders
("hash_admin_123", "hash_pat_0001"...), not real bcrypt hashes - nobody can
log in with them as-is. Run this once to set real, working passwords for a
few accounts you choose (everyone else keeps their placeholder hash and just
can't log in until you do the same for them).

    cd backend
    python -m app.reset_passwords
"""

from .database import SessionLocal
from .models import Utilisateur
from .security import hash_password

# login -> new plain-text password. Edit this list, then run the script.
NEW_PASSWORDS = {
    "admin": "admin123",
    "prat01": "praticien123",
    "pat0001": "patient123",
}

db = SessionLocal()
try:
    for login, plain_password in NEW_PASSWORDS.items():
        user = db.query(Utilisateur).filter_by(login=login).first()
        if user is None:
            print(f"⚠️  Login « {login} » introuvable, ignoré.")
            continue
        user.password_hash = hash_password(plain_password)
        print(f"✅ Mot de passe mis à jour pour « {login} ».")
    db.commit()
finally:
    db.close()
