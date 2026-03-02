from uuid import UUID

from sqlalchemy.orm import Session, joinedload

from schemes import PostCreate
from schemes import UserCreate
from models import UserModel, PostModel


def found_user_by_phone(db: Session, phone: str):
    return db.query(UserModel).filter(UserModel.phone == phone).first()

def found_user_by_email(db: Session, email: str):
    return db.query(UserModel).filter(UserModel.email == email).first()

def get_user_by_id(db: Session, user_id: int):
    return db.query(UserModel).filter(UserModel.id == user_id).first()

def found_user_by_name(db: Session, name: str):
    return db.query(UserModel).filter(UserModel.name == name).first()

def get_all_users(db: Session):
    return db.query(UserModel).all()

def delete_user(db: Session, user_id: UUID):
    db_user = get_user_by_id(db, user_id)
    if db_user:
        db.delete(db_user)
        db.commit()
    return db_user

def create_user_with_phone(db: Session, user: UserCreate):
    db_user = UserModel(
        name=user.name,
        email=user.email,
        phone=user.phone
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_post(db: Session, post: PostCreate):
    db_post = PostModel(
        title=post.title,
        content=post.content,
        user_id=post.user_id
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post

def get_all_posts(db: Session):
    return db.query(PostModel).options(joinedload(PostModel.author)).all()

def get_post_by_id(db: Session, post_id: UUID):
    return db.query(PostModel).options(joinedload(PostModel.author)).filter(PostModel.id == post_id).first()

def get_posts_by_user(db: Session, user_id: UUID):
    return db.query(PostModel).filter(PostModel.user_id == user_id).all()
