import aio_pika

async def declare_topology(channel: aio_pika.abc.AbstractChannel) -> None:
   
    exchange = await channel.declare_exchange(
        name="marketplace.events",
        type=aio_pika.ExchangeType.DIRECT,
        durable=True
    )

    queue = await channel.declare_queue(
        name="order.email.notifications",
        durable=True
    )

    await queue.bind(
        exchange,
        routing_key="order.created"
    )