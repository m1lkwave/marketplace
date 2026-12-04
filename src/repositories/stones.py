from abc import ABC, abstractmethod

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models.stone_table import Stone
from src.db.models.stone_image_table import StoneImage
from src.schemas.stone_model import StoneCreate, StoneGet


class StoneRepository(ABC):

    @abstractmethod
    async def stone_reservation(self, stone_id: int, quantity: int) -> bool:
        pass

    @abstractmethod
    async def get_stone_from_name(self, stonename: str) -> Stone | None:
        pass

    @abstractmethod
    async def get_stones(self) -> list[Stone]:
        pass

    @abstractmethod
    async def get_stone_from_id(self, stone_id: int) -> Stone | None:
        pass 

    @abstractmethod
    async def create_stone(self, stonename: StoneCreate) -> Stone:
        pass

    @abstractmethod
    async def create_stone_image(self, stone_id: int, object_key: str,) -> StoneImage:
        pass

class SqlAlchemyStoneRepository(StoneRepository):

    def __init__(self, session: AsyncSession):
        self.session = session

    async def stone_reservation(self, stone_id: int, quantity: int) -> bool:
        reservation = await self.session.execute(
            update(Stone).where(Stone.id==stone_id, Stone.quantity>=quantity).values(quantity = Stone.quantity - quantity)
        )

        return reservation.rowcount == 1


    async def get_stones(self) -> list[Stone]:
        result = await self.session.execute(select(Stone))
        return list(result.scalars().all())

    async def get_stone_from_name(self, stonename: str) -> Stone | None:
        result = await self.session.execute(select(Stone).where(Stone.stone_name == stonename))
        return result.scalar_one_or_none()

    async def get_stone_from_id(self, stone_id: int) -> Stone | None:
        result = await self.session.execute(select(Stone).where(Stone.id == stone_id))
        return result.scalar_one_or_none()    

    async def create_stone(self, stone: StoneCreate) -> Stone:
        new_stone = Stone(**stone.model_dump())
        self.session.add(new_stone)
        await self.session.commit()
        await self.session.refresh(new_stone)
        return new_stone

    async def create_stone_image(
            self, 
            stone_id: int, 
            object_key: str,
    ) -> StoneImage:
        new_image = StoneImage(stone_id=stone_id, object_key=object_key)
        self.session.add(new_image)
        await self.session.flush()
        return new_image