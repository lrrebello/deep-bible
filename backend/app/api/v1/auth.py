from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.db.session import get_db
from app.schemas.accounts import LoginRequest, RegisterRequest

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    exists = db.execute(text("SELECT 1 FROM app_users WHERE lower(email)=:email"), {"email": email}).first()
    if exists:
        raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")
    row = db.execute(text("""
        INSERT INTO app_users (email, display_name, password_hash)
        VALUES (:email, :display_name, :password_hash)
        RETURNING id, email, display_name
    """), {"email": email, "display_name": payload.display_name.strip(), "password_hash": hash_password(payload.password)}).mappings().one()
    db.commit()
    roles = db.execute(text("SELECT r.slug FROM roles r JOIN user_roles ur ON ur.role_id=r.id WHERE ur.user_id=:id"), {"id": row["id"]}).scalars().all()
    return {"access_token": create_access_token(row["id"]), "token_type": "bearer", "user": {**dict(row), "roles": list(roles)}}


@router.post("/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    row = db.execute(text("SELECT id, email, display_name, password_hash, is_active FROM app_users WHERE lower(email)=:email"), {"email": payload.email.lower().strip()}).mappings().first()
    if not row or not verify_password(payload.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="E-mail ou senha incorretos.")
    if not row["is_active"]:
        raise HTTPException(status_code=403, detail="Esta conta está desativada.")
    roles = db.execute(text("SELECT r.slug FROM roles r JOIN user_roles ur ON ur.role_id=r.id WHERE ur.user_id=:id ORDER BY r.slug"), {"id": row["id"]}).scalars().all()
    user = {"id": row["id"], "email": row["email"], "display_name": row["display_name"], "roles": list(roles)}
    return {"access_token": create_access_token(row["id"]), "token_type": "bearer", "user": user}


@router.get("/me")
def me(user=Depends(get_current_user)):
    return {"id": user["id"], "email": user["email"], "display_name": user["display_name"], "roles": user["roles"]}
