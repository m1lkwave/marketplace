import datetime
from decimal import Decimal
from typing import Annotated, TYPE_CHECKING

from sqlalchemy import DateTime, Numeric, func, text, CheckConstraint, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.db.models.stone_image_table import StoneImage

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

class Stone(Base):
    __tablename__ = "stones"

    id: Mapped[int] = mapped_column(primary_key=True)
    stone_name: Mapped[str] = mapped_column(unique=True, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(precision=10, scale=2), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[created_at]
    updated_at: Mapped[updated_at]
    images: Mapped[list["StoneImage"]] = relationship(back_populates="stone") 

    __table_args__ = (
        CheckConstraint(
            'quantity >= 0',
            name='check_quantity_positive'
        ),
    )

