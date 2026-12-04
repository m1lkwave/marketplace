from abc import ABC, abstractmethod
from decimal import Decimal

from sqlalchemy import select, update

from src.db.models.orders_table import Orders, OrderStatus
from sqlalchemy.ext.asyncio import AsyncSession

class OrdersRepository(ABC):

    @abstractmethod
    async def create_order(self, user_id: int, total_amount: Decimal) -> Orders:
        pass

    @abstractmethod
    async def get_user_order_by_id(self, order_id: int, user_id: int) -> Orders | None:
        pass

    @abstractmethod
    async def get_user_orders(self, user_id: int) -> list[Orders]:
        pass

    @abstractmethod
    async def update_orders_status(self, order_id: int, user_id: int, status: OrderStatus) -> None:
        pass


class SqlAlchemyOrdersRepository(OrdersRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_order(self, user_id: int, total_amount: Decimal) -> Orders:
        order = Orders(
            user_id=user_id,
            total_amount=total_amount
        )

        self.session.add(order)
        await self.session.flush()

        return order

    async def get_user_order_by_id(self, order_id: int, user_id: int) -> Orders | None:
        result = await self.session.execute(select(Orders).where(Orders.id==order_id, Orders.user_id==user_id))
        return result.scalar_one_or_none()

    async def get_user_orders(self, user_id: int) -> list[Orders]:
        result = await self.session.execute(select(Orders).where(Orders.user_id==user_id))
        return list(result.scalars().all())

    async def update_orders_status(self, order_id: int, user_id: int, status: OrderStatus) -> None:
         await self.session.execute(update(Orders).where(Orders.id==order_id, Orders.user_id==user_id).values(status=status))