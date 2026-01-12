from fastapi import FastAPI, HTTPException, status, Depends, APIRouter

from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from auth import hash_password
from shemas import UserResponse, User, UserAuth, UserGetResponse, UserUpdate, UserUpdateResponse
from db import SessionLocal
import crud
from jwt_token import create_access_token, create_refresh_token, jwt, SECRET_KEY, ALGORITHM
from typing import List

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


app = FastAPI()

oauth2_scheme = HTTPBearer()

def get_current_token(credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
                      db: Session = Depends(get_db)):
    token = credentials.credentials
    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = decoded.get("sub")
        if not user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Невалидный токен")

        user = crud.get_user(db=db, user_id=user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Пользователь не найден")
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Токен истек")
    except jwt.PyJWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Ошибка токена")



@app.post("/create_user/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def creates_user(user: User, db: Session = Depends(get_db)):

    try:
        hash_pass = hash_password(user.password)

        user = crud.create_user(
            db=db,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            password=hash_pass,
        )
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Такой пользователь уже есть")
        return user
    except Exception as e:
        print(str(e))
        raise

@app.post("/login/")
def login_user(user: UserAuth, db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        user_active = crud.auth_user(
            db=db,
            email=user.email,
            password=user.password,
        )
        if not user_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный пароль или почта")

        access_token = create_access_token(data={"sub": str(user_active.id)})

        refresh_token = create_refresh_token()

        crud.add_refresh_token(
            db=db,
            user_id=user_active.id,
            token=refresh_token,
        )

        return {
            "access_token":access_token,
            "refresh_token":refresh_token,
            "token_type":"Bearer",
        }

    except Exception as e:
        print(str(e))
        raise


@app.post("/restart_access_token/")
def restart_access_token(refresh_token: str, db: Session = Depends(get_db)):
    try:
        token = crud.update_token(
            db=db,
            refresh_token=refresh_token,
        )
        if not token:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Неверный токен")
        return token
    except Exception as e:
        print(str(e))
        raise
protected_router = APIRouter(
    dependencies=[Depends(get_current_token)]
)
@protected_router.get("/users/{user_id}", response_model=UserGetResponse, status_code=status.HTTP_200_OK)
def read_user(user_id: int, db: Session = Depends(get_db)):
    try:
        user = crud.get_user(
            db=db,
            user_id=user_id,
        )
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="По данному айди нет пользователя")
        return user
    except Exception as e:
        print(str(e))
        raise

@protected_router.get("/users/", response_model=List[UserGetResponse], status_code=status.HTTP_200_OK)
def read_users(db: Session = Depends(get_db)):
    try:
        user = crud.all_users(
            db=db,
        )
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Неизвестная ошибка")
        return user
    except Exception as e:
        print(str(e))
        raise

@protected_router.delete("/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db)):
    try:
        user = crud.delete_user(db=db,user_id=user_id,)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="С таким айди нет пользователя")
        return {"status": "ok",
                "messenger": "Аккаунт удален"}
    except Exception as e:
        print(str(e))
        raise

@protected_router.put("/users_update/", response_model=UserUpdateResponse, status_code=status.HTTP_200_OK)
def update_user(user: UserUpdate, current_id: User = Depends(get_current_token), db: Session = Depends(get_db)):
    try:
        hashed_password = hash_password(user.password)
        user = crud.update_user(
            db=db,
            user_id=current_id.id,
            first_name=user.first_name,
            last_name=user.last_name,
            email=user.email,
            password=hashed_password,
            is_active= user.is_active,
        )
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Пользователя с такми айди или почта занята")
        return user
    except Exception as e:
        print(str(e))
        raise

@protected_router.get("/me/", response_model=UserGetResponse, status_code=status.HTTP_200_OK)
def read_own_profile(current_user: User = Depends(get_current_token)):
    return current_user

@protected_router.post("/logout/")
def logout(current_user: User = Depends(get_current_token), db: Session = Depends(get_db)):
    try:
        user = crud.logout_user(
            db=db,
            user_id=current_user.id
        )
        if not user:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="С таким айди нет пользователя")
        return {"status": "ok",
                "messenger": "Вы вышли из системы"}
    except Exception as e:
        print(str(e))
        raise

app.include_router(protected_router)
