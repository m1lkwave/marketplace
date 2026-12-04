from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String

from src.db.base import Base


class Users(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(254), unique=True, nullable=True)
    password_hash: Mapped[str] = mapped_column(nullable=False)
