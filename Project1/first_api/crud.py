#----------------------------------------
#Работа с БД (SQLAlchemy ORM)
#----------------------------------------

from uuid import UUID
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from models import UserModel
from schemes import UserCreate, UserRegister
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_user_by_email(db: Session, email: str):
    return db.query(UserModel).filter(UserModel.email == email).first()

def get_user_by_id(db: Session, user_id: UUID):
    return db.query(UserModel).filter(UserModel.id == user_id).first()

def create_user_with_password(db: Session, user: UserRegister):
    hashed = hash_password(user.password)
    db_user = UserModel(
        name=user.name,
        email=user.email,
        password_hash=hashed
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def create_user(db: Session, user: UserCreate):
    db_user = UserModel(name=user.name, email=user.email, password_hash="")
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_all_users(db: Session):
    return db.query(UserModel).all()

def delete_user(db: Session, user_id: UUID):
    db_user = get_user_by_id(db, user_id)
    if db_user:
        db.delete(db_user)
        db.commit()
    return db_user