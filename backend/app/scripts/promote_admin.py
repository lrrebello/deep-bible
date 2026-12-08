"""Promove uma conta existente a administradora geral. Uso local e controlado."""
import sys
from sqlalchemy import text
from app.db.session import SessionLocal


def main():
    if len(sys.argv) != 2:
        print("Uso: python -m app.scripts.promote_admin email@exemplo.com")
        raise SystemExit(2)

    email = sys.argv[1].strip().lower()
    db = SessionLocal()
    try:
        user = db.execute(
            text("SELECT id, email, display_name FROM app_users WHERE lower(email)=:email"),
            {"email": email},
        ).mappings().first()
        if not user:
            print("Conta não encontrada. Primeiro cadastre essa conta pela tela /login.")
            raise SystemExit(1)

        role_id = db.execute(text("SELECT id FROM roles WHERE slug='superadmin'")).scalar_one_or_none()
        if role_id is None:
            print("Papel 'superadmin' não encontrado. Verifique se as migrações foram aplicadas.")
            raise SystemExit(1)

        db.execute(
            text("INSERT INTO user_roles (user_id, role_id) VALUES (:user, :role) ON CONFLICT DO NOTHING"),
            {"user": user["id"], "role": role_id},
        )
        # CAST explícito evita erro do PostgreSQL ao inferir o tipo do bind
        # usado como argumento de jsonb_build_object.
        db.execute(
            text("""
                INSERT INTO audit_logs (actor_user_id, action, entity_type, entity_id, details)
                VALUES (:user, 'bootstrap.superadmin_granted', 'app_user', :entity,
                        jsonb_build_object('email', CAST(:email AS text)))
            """),
            {"user": user["id"], "entity": str(user["id"]), "email": email},
        )
        db.commit()
        print(f"Conta {user['email']} promovida a Administrador geral.")
        print("Agora saia da conta no navegador, entre novamente e acesse http://localhost:3000/admin")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
