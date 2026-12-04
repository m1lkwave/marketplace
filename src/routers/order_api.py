from fastapi import APIRouter, Depends

from src.dependencies.orders import get_order_service
from src.schemas.order_model import OrderItemCreate
from src.services.orders import OrderService

order_router = APIRouter(
    prefix='/api/v1/orders',
    tags=["Orders"]
)

@order_router.post("/{user_id}")
async def create_order(user_id: int, order_items: OrderItemCreate, service: OrderService = Depends(get_order_service)):
    await service.create_order(user_id, order_items.items)