import aio_pika
import json

class RabbitMQPublisher:

    def __init__(self, channel: aio_pika.abc.AbstractChannel):
        self.channel = channel

    async def publish(self, data: dict) -> None:
        exchange = await self.channel.get_exchange("marketplace.events")

        message = aio_pika.Message(
            body=json.dumps(data).encode("utf-8"),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        )

        await exchange.publish(message, routing_key="order.created")