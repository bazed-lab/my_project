from uuid import uuid4
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, UUID, DateTime, Text, ForeignKey  # Integer больше не нужен
from database import Base
from datetime import datetime

class UserModel(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        UUID,
        default=uuid4,
        index=True,
        primary_key=True
    )

    email: Mapped[str] = mapped_column(
        String,
        unique=True,
        index=True,
        nullable=False
    )

    name: Mapped[str] = mapped_column(
        String,
        nullable=False
    )

    phone: Mapped[str] = mapped_column(
        String, nullable=False
    )

    posts: Mapped[list["PostModel"]] = relationship(
        "PostModel",
        back_populates="author",
        cascade="all, delete-orphan"
    )

class PostModel(Base):
    __tablename__ = "posts"

    id: Mapped[UUID] = mapped_column(
        UUID,
        default=uuid4,
        index=True,
        primary_key=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    create_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    user_id: Mapped[UUID] = mapped_column(
        UUID,
        ForeignKey('users.id', ondelete='CASCADE'),
        nullable=False
    )
    author: Mapped["UserModel"] = relationship("UserModel", back_populates="posts")

