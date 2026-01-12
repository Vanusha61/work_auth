from datetime import datetime, timedelta
from model import RefreshToken
from jwt_token import create_access_token, create_refresh_token
from sqlalchemy.orm import Session
from auth import verify_password
from model import User

def create_user(db: Session, first_name, last_name, email, password) -> User | bool:
    try:
        new_user = db.query(User).filter(User.email == email).first()
        if new_user:
            return False

        new_user = User(
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except Exception as e:
        print(e)
        raise

def update_user(db: Session, user_id: int, first_name: str, last_name: str, email: str, password, is_active: bool) -> User | bool:
    try:
        if not get_email(db, email, user_id):
            return False
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return False
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.password = password
        user.is_active = is_active
        db.commit()
        db.refresh(user)
        return user
    except Exception as e:
        print(e)
        raise

def get_email(db: Session, email: str, user_id: int) -> bool:
    try:
        email = db.query(User).filter(User.email == email, User.id != user_id).first()
        if not email:
            return True
        return False
    except Exception as e:
        print(e)
        raise

def auth_user(db: Session, email: str, password: str) -> User | bool:
    try:
        user = db.query(User).filter(User.email == email, User.is_active == True).first()
        if not user:
            return False

        if not verify_password(
            plain_password=password,
            hashed_password=user.password
        ):
            return False

        return user
    except Exception as e:
        print(e)
        raise

def delete_user(db: Session, user_id: int) -> bool:
    try:
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if not user:
            return False
        user.is_active = False
        db.commit()
        db.refresh(user)
        return True
    except Exception as e:
        print(e)
        raise

def add_refresh_token(db: Session, user_id: int, token: str) -> RefreshToken | bool:
    try:
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if not user:
            return False
        expires_at = datetime.utcnow() + timedelta(days=15)

        db_token = RefreshToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )

        db.add(db_token)
        db.commit()
        db.refresh(db_token)
        return db_token
    except Exception as e:
        print(e)
        raise

def update_token(db: Session, refresh_token: str) -> str | bool:
    try:
        refresh_token = (db.query(RefreshToken).join(User, RefreshToken.user_id == User.id)
                         .filter(RefreshToken.token == refresh_token, User.is_active == True
                                 ).first())
        if not refresh_token:
            return False
        expires_at = datetime.utcnow()

        if refresh_token.expires_at < expires_at:
            db.delete(refresh_token)
            db.commit()
            return False


        create_token = create_access_token(data={"sub": str(refresh_token.user_id)})
        create_refresh_tok = create_refresh_token()
        new_refresh_token = RefreshToken(
            user_id=refresh_token.user_id,
            token=create_refresh_tok,
            expires_at = datetime.utcnow() + timedelta(days=15)
        )

        db.delete(refresh_token)

        db.add(new_refresh_token)
        db.commit()
        db.refresh(new_refresh_token)
        return {
            "access_token": create_token,
            "refresh_token": create_refresh_tok,
            "token_type": "Bearer"
        }
    except Exception as e:
        print(e)
        raise

def get_user(db: Session, user_id: int) -> User | None:
    try:
        user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
        if not user:
            return None
        return user
    except Exception as e:
        print(e)
        raise

def all_users(db: Session) -> list[User]:
    try:
        user = db.query(User).filter(User.is_active == True).all()
        return user
    except Exception as e:
        print(e)
        raise

def logout_user(db: Session, user_id: int) -> bool:
    try:
        if db.query(RefreshToken).filter(RefreshToken.user_id == user_id).delete():
            db.commit()
            return True
        return False
    except Exception as e:
        print(e)
        raise