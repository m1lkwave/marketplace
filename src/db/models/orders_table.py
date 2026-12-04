import datetime
import enum
from decimal import Decimal
from typing import Annotated, TYPE_CHECKING

from sqlalchemy import DateTime, func, text, ForeignKey, Numeric, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base

if TYPE_CHECKING:
    from src.db.models.user_table import Users
    from src.db.models.stone_table import Stone

class OrderStatus(enum.Enum):
    CREATED = 'created'
    CANCELLED = 'cancelled'

created_at = Annotated[datetime.datetime, mapped_column(
    DateTime, 
    server_default=text("TIMEZONE('utc', now())"), 
    nullable=False,
    )]
updated_at = Annotated[datetime.datetime, mapped_column(
        DateTime,
        server_default=text("TIMEZONE('utc', now())"), 
        onupdate=func.timezone("utc", func.now()),
        nullable=False,
    )]

class Orders(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(precision=10, scale=2), nullable=False)
    status: Mapped[OrderStatus] = mapped_column(default=OrderStatus.CREATED, nullable=False)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]