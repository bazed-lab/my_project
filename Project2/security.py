import os
import jwt
from uuid import UUID
from fastapi import Request, HTTPException, Depends
from sqlalchemy.orm import Session
from authx import AuthX, AuthXConfig

# Импортируем модели, crud и зависимость для БД (абсолютные импорты)
import models
import crud
from database import get_db

# Конфигурация JWT
config = AuthXConfig()
config.JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "supersecretkeythatisatleast32byteslong!!")
config.JWT_ALGORITHM = "HS256"
config.JWT_TOKEN_LOCATION = ["cookies"]
config.JWT_ACCESS_COOKIE_NAME = "access_token"

security = AuthX(config=config)

def get_current_user(
    request: Request,
    db: Session = Depends(get_db)
) -> models.User:
    """
    Извлекает текущего пользователя из JWT-токена в куке.
    """
    token_str = request.cookies.get(config.JWT_ACCESS_COOKIE_NAME)
    if not token_str:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    try:
        payload = jwt.decode(
            token_str,
            config.JWT_SECRET_KEY,
            algorithms=["HS256"]
        )
    except (jwt.InvalidTokenError, jwt.ExpiredSignatureError):
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    user = crud.get_user_by_id(db, user_uuid)
    if not user:
        raise HTTPException(status_code=401, detail="Вы не авторизованы")

    return user