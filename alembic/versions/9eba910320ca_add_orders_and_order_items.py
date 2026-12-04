"""add orders and order items

Revision ID: 9eba910320ca
Revises: 8ebe9a442ea9
Create Date: 2026-12-02 17:37:10.018995
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9eba910320ca"
down_revision: Union[str, Sequence[str], None] = "8ebe9a442ea9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Создаём таблицу заказов
    op.create_table(
        "orders",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column(
            "total_amount",
            sa.Numeric(precision=10, scale=2),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum(
                "CREATED",
                "CANCELLED",
                name="orderstatus",
            ),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("TIMEZONE('utc', now())"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("TIMEZONE('utc', now())"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["user.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # 2. Создаём позиции заказа
    op.create_table(
        "order_items",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("order_id", sa.Integer(), nullable=False),
        sa.Column("stone_id", sa.Integer(), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column(
            "price_at_purchase",
            sa.Numeric(precision=10, scale=2),
            nullable=False,
        ),
        sa.CheckConstraint(
            "quantity > 0",
            name="check_quantity_positive",
        ),
        sa.ForeignKeyConstraint(
            ["order_id"],
            ["orders.id"],
        ),
        sa.ForeignKeyConstraint(
            ["stone_id"],
            ["stones.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    # 3. Добавляем остаток камней безопасно для существующих записей
    op.add_column(
        "stones",
        sa.Column("quantity", sa.Integer(), nullable=True),
    )

    # Для старых записей устанавливаем начальный остаток 0.
    # Если известны реальные остатки, здесь нужно использовать их.
    op.execute(
        "UPDATE stones SET quantity = 0 WHERE quantity IS NULL"
    )

    op.alter_column(
        "stones",
        "quantity",
        existing_type=sa.Integer(),
        nullable=False,
    )

    # Остаток не может быть отрицательным
    op.create_check_constraint(
        "check_quantity_non_negative",
        "stones",
        "quantity >= 0",
    )

    # 4. Добавляем email пользователю
    op.add_column(
        "user",
        sa.Column(
            "email",
            sa.String(length=254),
            nullable=True,
        ),
    )

    op.create_unique_constraint(
        "uq_user_email",
        "user",
        ["email"],
    )


def downgrade() -> None:
    # Удаляем ограничения и колонку email
    op.drop_constraint(
        "uq_user_email",
        "user",
        type_="unique",
    )

    op.drop_column("user", "email")

    # Удаляем ограничение и колонку quantity
    op.drop_constraint(
        "check_quantity_non_negative",
        "stones",
        type_="check",
    )

    op.drop_column("stones", "quantity")

    # Удаляем таблицы в обратном порядке зависимостей
    op.drop_table("order_items")
    op.drop_table("orders")

    # Удаляем PostgreSQL ENUM
    sa.Enum(name="orderstatus").drop(
        op.get_bind(),
        checkfirst=True,
    )
