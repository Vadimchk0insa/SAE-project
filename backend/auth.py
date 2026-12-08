import os
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

# Load secret key from environment (fallback kept only for local dev)
SECRET_KEY = os.getenv("JWT_SECRET", "sae-parcours-soins-dev-secret-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 12

# Extracts "Authorization: Bearer <token>" header from incoming requests
security = HTTPBearer()


def verify_password(plain_password: str, stored_hash: str) -> bool:
    # Hash input with SHA-256; also allow raw seed strings from initial SQL script for testing
    sha256_hash = hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
    return plain_password == stored_hash or sha256_hash == stored_hash


def create_access_token(user: dict) -> str:
    # Generate a signed JWT with user role and expiration time
    expire = datetime.now(timezone.utc) + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    payload = {
        "sub": str(user["id_user"]),
        "login": user["login"],
        "role": user["role"],
        "id_praticien": user.get("id_praticien"),
        "id_patient": user.get("id_patient"),
        "exp": expire,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    # Decode and verify JWT signature + expiration on every protected route
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token expired",
        )
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )


def require_roles(*allowed_roles: str):
    # RBAC (Role-Based Access Control): block request if user role is not allowed
    def role_checker(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Forbidden, required role: {', '.join(allowed_roles)}",
            )
        return current_user

    return role_checker