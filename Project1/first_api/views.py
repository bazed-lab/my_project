from uuid import UUID
from datetime import timedelta
from fastapi import APIRouter, HTTPException, Depends, status, Response, Request
from sqlalchemy.orm import Session
from typing import List
import jwt
from jwt.exceptions import InvalidTokenError, ExpiredSignatureError

from authx import AuthX, AuthXConfig

import crud
from schemes import UserRegister, UserLogin, User
from database import SessionLocal
from models import UserModel

from redis_client import rate_limit, cache_get, cache_set, cache_delete

config = AuthXConfig()
config.JWT_SECRET_KEY = "koderksen123"
config.JWT_ACCESS_COOKIE_NAME = "access_token"
config.JWT_TOKEN_LOCATION = ["cookies"]
config.JWT_COOKIE_CSRF_PROTECT = False
config.JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)

security = AuthX(config=config)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

router = APIRouter()

def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
) -> UserModel:
    token_str = request.cookies.get(config.JWT_ACCESS_COOKIE_NAME)
    if not token_str:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    try:
        payload = jwt.decode(
            token_str,
            config.JWT_SECRET_KEY,
            algorithms=["HS256"]
        )
    except (InvalidTokenError, ExpiredSignatureError):
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    # Ищем пользователя в БД
    user = crud.get_user_by_id(db, user_uuid)
    if not user:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    return user

@router.post("/register", response_model=User, status_code=status.HTTP_201_CREATED)
def register(
    request: Request,
    user_data: UserRegister,
    response: Response,
    db: Session = Depends(get_db)
):
    rate_limit(request)
    db_user = crud.get_user_by_email(db, email=user_data.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email уже зарегистрирован")

    new_user = crud.create_user_with_password(db, user_data)
    token = security.create_access_token(uid=str(new_user.id))

    response.set_cookie(
        key=config.JWT_ACCESS_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return new_user

@router.post("/login")
def login(
    request: Request,
    credentials: UserLogin,
    response: Response,
    db: Session = Depends(get_db)
):
    rate_limit(request)
    user = crud.get_user_by_email(db, email=credentials.email)
    if not user or not crud.verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    token = security.create_access_token(uid=str(user.id))

    response.set_cookie(
        key=config.JWT_ACCESS_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return {"message": "Вход выполнен успешно", "access_token": token}

@router.get("/me", response_model=User)
def read_current_user(
    request: Request,
    current_user: UserModel = Depends(get_current_user)
):
    rate_limit(request, str(current_user.id))
    cache_key = f"user:{current_user.id}"
    cached = cache_get(cache_key)
    if cached:
        return User.model_validate_json(cached)
    user_schema = User.model_validate(current_user)
    cache_set(cache_key, user_schema.model_dump_json(), expire=60)
    return current_user

@router.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_account(
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_user)
):
    rate_limit(request, str(current_user.id))
    cache_delete(f"user:{current_user.id}")
    deleted = crud.delete_user(db, current_user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return

@router.get("/users", response_model=List[User])
def read_users(
    request: Request,
    db: Session = Depends(get_db)
):
    rate_limit(request)
    return crud.get_all_users(db)