from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status

from models import UserModel
from schemes import UserCreate, UserResponse, PostResponse, PostCreate
from database import SessionLocal
from sqlalchemy.orm import Session
import crud

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/user/create", status_code=status.HTTP_201_CREATED)
def user_create(
        user_data: UserCreate,
        db: Session = Depends(get_db)
):
    db_user_phone = crud.found_user_by_phone(db, user_data.phone)
    db_user_email = crud.found_user_by_email(db, user_data.name)
    db_user_name = crud.found_user_by_name(db, user_data.name)

    if db_user_phone:
        raise HTTPException(status_code=400, detail="Пользователь уже существует с таким номером.")
    if db_user_email:
        raise HTTPException(status_code=400, detail="Пользователь уже существует с такой почтой.")
    if db_user_name:
        raise HTTPException(status_code=400, detail="Пользователь уже существует с таким именем.")

    user = crud.create_user_with_phone(db, user_data)
    return user

@router.get("/users", response_model=List[UserResponse])
def read_users(
    db: Session = Depends(get_db)
):
    return crud.get_all_users(db)

@router.get("/users/{user_id}", response_model=UserResponse)
def read_user(
        user_id: UUID,
        db: Session = Depends(get_db),
):
    return crud.get_user_by_id(db, user_id)

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
        user_id: UUID,
        db: Session = Depends(get_db)
):
    return crud.delete_user(db, user_id)

@router.post("/post/create", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def create_post_endpoint(post_data: PostCreate, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.id == post_data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.create_post(db, post_data)

@router.get("/users/{user_id}/posts", response_model=List[PostResponse])
def read_user_posts(user_id: UUID, db: Session = Depends(get_db)):
    user = db.get(UserModel, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.get_posts_by_user(db, user_id)

@router.get("/posts/{post_id}", response_model=PostResponse)
def read_post(
        post_id: UUID,
        db: Session = Depends(get_db),
):
    post = crud.get_post_by_id(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Постов у данного пользователя не найдено")
    return post