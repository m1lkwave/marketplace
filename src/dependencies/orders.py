from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.connection import get_async_session
from src.db.sqlalchemy_transaction import SqlAlchemyTransactionManager

from src.repositories.order import SqlAlchemyOrdersRepository
from src.repositories.order_items import SqlAlchemyOrderItemsRepository
from src.repositories.users import SqlAlchemyUsersRepository
from src.repositories.stones import SqlAlchemyStoneRepository

from src.services.orders import OrderService

from src.broker.publisher import RabbitMQPublisher
from src.dependencies.broker import get_rabbitmq_publisher

def get_order_service(
        session: AsyncSession = Depends(get_async_session),
        publisher: RabbitMQPublisher = Depends(get_rabbitmq_publisher)
    ) -> OrderService:
    order_repo = SqlAlchemyOrdersRepository(session)
    order_items_repo = SqlAlchemyOrderItemsRepository(session)
    user_repo = SqlAlchemyUsersRepository(session)
    stone_repo = SqlAlchemyStoneRepository(session)

    transaction_manager = SqlAlchemyTransactionManager(session)

    service = OrderService(
        user_repo=user_repo,
        stone_repo=stone_repo,
        order_repo=order_repo,
        order_items_repo=order_items_repo,
        transaction_manager=transaction_manager,
        publisher=publisher
    )

    return service
