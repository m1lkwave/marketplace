from typing import TYPE_CHECKING
from decimal import Decimal

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import ForeignKey, Integer, CheckConstraint, Numeric

from src.db.base import Base
if TYPE_CHECKING:
    from src.db.models.orders_table import Orders
    from src.db.models.stone_table import Stone

class OrderItem(Base):
    __tablename__ = 'order_items'

    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"), nullable=False)
    stone_id: Mapped[int] = mapped_column(ForeignKey("stones.id"), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    price_at_purchase: Mapped[Decimal] = mapped_column(Numeric(precision=10, scale=2), nullable=False)

    __table_args__ = (
        CheckConstraint(
            'quantity >= 0',
            name='check_quantity_positive'
        ),
    )