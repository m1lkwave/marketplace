import asyncio

from src.settings import settings
from src.broker.connection import RabbitMQConnection
from src.broker.topology import declare_topology
from src.broker.consumer import RabbitMQConsumer
from src.notifications.email_sender import EmailSender


async def main():
    rabbitmq = RabbitMQConnection(
        host=settings.rabbitmq_host,
        port=settings.rabbitmq_port,
        login=settings.rabbitmq_user,
        password=settings.rabbitmq_password,
        virtualhost="/"
    )

    try:
        await rabbitmq.connect()
        await declare_topology(rabbitmq.channel)

        email_sender = EmailSender(
            host=settings.smtp_host,
            port=settings.smtp_port,
            from_email=settings.smtp_from_email
        )

        consumer = RabbitMQConsumer(
            channel=rabbitmq.channel,
            email_sender=email_sender
        )

        await consumer.start()

        print("Email Worker started. Waiting for messages...")

        await asyncio.Future()

    finally:
        await rabbitmq.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Email Worker stopped")