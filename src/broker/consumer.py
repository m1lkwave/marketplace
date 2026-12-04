import aio_pika
import json

from src.db.connection import session_factory
from src.notifications.email_sender import EmailSender
from src.repositories.users import SqlAlchemyUsersRepository

class RabbitMQConsumer:

    def __init__(
            self, 
            channel: aio_pika.abc.AbstractChannel,
            email_sender: EmailSender
    ):
        self.channel = channel
        self.email_sender = email_sender

    async def start(self):
        queue = await self.channel.get_queue("order.email.notifications")

        await queue.consume(self.process_message)

    async def process_message(self, message: aio_pika.IncomingMessage):
        data = json.loads(message.body.decode("utf-8"))

        user_id = data["user_id"]
        order_id = data["order_id"]

        async with session_factory() as session:
            user_repo = SqlAlchemyUsersRepository(session)

            email = await user_repo.get_email_by_user_id(user_id)

        if email is None:
            await message.ack()
            return

        await self.email_sender.send_message(
            recipient=email,
            subject=f"Заказ №{order_id} оформлен",
            body=f"Ваш заказ №{order_id} успешно создан."
        )

        await message.ack()