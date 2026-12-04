from decimal import Decimal

from src.db.transaction import TransactionManager
from src.repositories.stones import StoneRepository
from src.repositories.users import UserRepository
from src.repositories.order import OrdersRepository
from src.repositories.order_items import OrderItemsRepository
from src.schemas.order_model import OrderItemInput
from src.services.exceptions import OutOfStock, UserNotFoundError, StoneNotFoundError
from src.broker.publisher import RabbitMQPublisher


class OrderService:
    
    def __init__(
            self,
            user_repo: UserRepository,
            stone_repo: StoneRepository,
            order_repo: OrdersRepository,
            order_items_repo: OrderItemsRepository,
            transaction_manager: TransactionManager,
            publisher: RabbitMQPublisher
    ):
        self.user_repo = user_repo
        self.stone_repo = stone_repo
        self.order_repo = order_repo
        self.order_items_repo = order_items_repo
        self.transaction_manager = transaction_manager
        self.publisher = publisher

    async def get_price(self, stone_id: int) -> Decimal | None:
        stone = await self.stone_repo.get_stone_from_id(stone_id)
        if stone is not None:
            return stone.price
        return None

    async def calculate_item_total(
            self,
            stone_id: int,
            quantity: int
    ) -> Decimal | None:
        price = await self.get_price(stone_id)
        
        if  price is None:
            return None
        
        return price * quantity

    async def calculate_order_total(
            self,
            items: list[OrderItemInput]
    ) -> Decimal | None:
        result = Decimal("0.00")
        for item in items:
            process = await self.calculate_item_total(item.stone_id, item.quantity)

            if process is None:
                return None

            result += process

        return result

    async def check_user(
            self,
            user_id: int
    ) -> bool:
        if await self.user_repo.get_user_by_id(user_id) is None:
            return False
        return True

    async def create_order(
        self,
        user_id: int,
        items: list[OrderItemInput] 
    ):
        try:
            if not await self.check_user(user_id):
                raise UserNotFoundError()

            total_amount = await self.calculate_order_total(items)

            if total_amount is None:
                raise StoneNotFoundError()

            

            order = await self.order_repo.create_order(user_id, total_amount)
            order_id = order.id

            for item in items:
                stone_price = await self.get_price(item.stone_id)
                reserved = await self.stone_repo.stone_reservation(item.stone_id, item.quantity)
                if not reserved:
                    raise OutOfStock() 
                await self.order_items_repo.create_order_item(order.id, item.stone_id, item.quantity, stone_price)

            await self.transaction_manager.commit()
        except Exception:
            await self.transaction_manager.rollback()
            raise

        await self.publisher.publish({
            "event": "order.created",
            "order_id": order_id,
            "user_id": user_id
        })