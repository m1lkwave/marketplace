from pydantic import BaseModel, Field

class OrderItemInput(BaseModel):
    stone_id: int
    quantity: int = Field(gt=0)

class OrderItemCreate(BaseModel):
    items: list[OrderItemInput] = Field(min_length=1)