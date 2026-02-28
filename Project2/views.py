from fastapi import APIRouter, Depends, HTTPException, Form, Response, Request, status
from sqlalchemy.orm import Session
from database import get_db
from security import get_current_user, security, config
from redis_client import cache_get, cache_set, cache_delete_pattern
import crud
import models
from schemes import UserResponse, UserCreate, BookResponse, BookCreate

router = APIRouter()

# ---------- Пользователи ----------
@router.get("/users", response_model=list[UserResponse], tags=["Получение данных"])
def read_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    cache_key = f"users:list:{skip}:{limit}"
    cached = cache_get(cache_key)
    if cached is not None:
        return cached

    users = crud.get_users(db, skip=skip, limit=limit)
    users_pydantic = [UserResponse.model_validate(u) for u in users]
    cache_set(cache_key, [u.model_dump() for u in users_pydantic])
    return users_pydantic

@router.post("/register", response_model=UserResponse, tags=["Регистрирование"])
def create_user(
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    existing = crud.get_user_by_email(db, email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    user_data = UserCreate(name=name, email=email, password=password)
    user = crud.create_user(db, user_data)

    cache_delete_pattern("users:list:*")
    return user

@router.post("/login", tags=["Регистрирование"])
def login_user(
    response: Response,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = crud.get_user_by_email(db, email)
    if not user or not crud.verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Неверный email или пароль")

    token = security.create_access_token(uid=str(user.id))

    response.set_cookie(
        key=config.JWT_ACCESS_COOKIE_NAME,
        value=token,
        httponly=True,
        secure=False,
        samesite="lax"
    )
    return {"message": f"Вы успешно вошли как {user.name}"}

# ---------- Защищённые эндпоинты ----------
@router.get("/me", response_model=UserResponse, tags=["Получение данных"])
def read_current_user(
    current_user: models.User = Depends(get_current_user)
):
    return current_user

# ---------- Книги ----------
@router.post("/users/book", response_model=BookResponse, tags=["Регистрирование"])
def create_new_book(
    title: str = Form(...),
    pages: int = Form(...),
    author: str = Form(...),
    price: float = Form(...),
    db: Session = Depends(get_db)
):
    book_data = BookCreate(title=title, pages=pages, author=author, price=price)
    book = crud.create_book(db, book_data)

    cache_delete_pattern("books:list:*")
    return book

@router.get("/users/books", response_model=list[BookResponse], tags=["Получение данных"])
def read_books(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    return crud.get_books(db, skip=skip, limit=limit)

@router.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_account(
    request: Request,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    cache_delete_pattern(f"user:{current_user.id}")
    deleted = crud.delete_user(db, current_user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return
