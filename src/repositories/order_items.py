from abc import ABC, abstractmethod
from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models.order_item_table import OrderItem

class OrderItemsRepository(ABC):

    @abstractmethod
    async def create_order_item(
        self,
        order_id: int,
        stone_id: int,
        quantity: int,
        price_at_purchase: Decimal
    ) -> OrderItem:
        pass


class SqlAlchemyOrderItemsRepository(OrderItemsRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_order_item(
            self, 
            order_id: int, 
            stone_id: int, 
            quantity: int, 
            price_at_purchase: Decimal
    ) -> OrderItem:
        order_item = OrderItem(
            order_id=order_id,
            stone_id=stone_id,
            quantity=quantity,
            price_at_purchase=price_at_purchase
        )

        self.session.add(order_item)
        await self.session.flush()

        return order_item
    