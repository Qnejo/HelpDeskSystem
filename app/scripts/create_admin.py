import os

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import User, UserRole


def main():
    db = SessionLocal()
    try:
        email = os.getenv("ADMIN_EMAIL", "admin@example.com")
        password = os.getenv("ADMIN_PASSWORD", "admin12345")

        existing = db.query(User).filter(User.email == email).first()
        if existing:
            print(f"Пользователь {email} уже существует (id={existing.id}, role={existing.role.value})")
            return

        admin = User(
            email=email,
            first_name="Admin",
            last_name="Adminov",
            password_hash=hash_password(password),
            role=UserRole.ADMIN,
            is_active=True,
        )
        db.add(admin)
        db.commit()
        print(f"Админ создан: {email} / {password}")
    finally:
        db.close()


if __name__ == "__main__":
    main()

# docker compose exec web python -m app.scripts.create_admin
# или
# python -m app.scripts.create_admin
