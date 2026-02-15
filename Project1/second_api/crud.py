from uuid import UUID
from sqlalchemy.orm import Session
from models import UserModel

def get_all_users(db: Session):
    return db.query(UserModel).all()

def delete_user(db: Session, user_id: UUID):
    user = db.query(UserModel).filter(UserModel.id == user_id).first()
    if user:
        db.delete(user)
        db.commit()
        return True
    return False