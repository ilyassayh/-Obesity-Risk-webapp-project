"""
Idempotent admin seeder:
- Creates admin if it doesn't exist
- If it exists: updates email, sets role='admin', and resets password
Usage:
  python create_admin.py <username> <email> <password>
"""
import sys
from sqlalchemy.orm import Session
from app.database import Base, engine, SessionLocal
from app.crud import get_user_by_username
from app.models import User
from app.utils import hash_password


def main():
    if len(sys.argv) != 4:
        print("Usage: python create_admin.py <username> <email> <password>")
        raise SystemExit(1)

    username, email, password = sys.argv[1:4]
    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()
    try:
        u = get_user_by_username(db, username)
        if u is None:
            # create
            u = User(
                username=username,
                email=email,
                password_hash=hash_password(password),
                role="admin",
            )
            db.add(u)
            db.commit()
            db.refresh(u)
            print(f"✅ Admin user created: {u.username} (id={u.id})")
        else:
            # update
            u.email = email
            u.role = "admin"
            u.password_hash = hash_password(password)
            db.add(u)
            db.commit()
            print(f"♻️  Admin user updated: {u.username} (id={u.id})")
    finally:
        db.close()


if __name__ == "__main__":
    main()
