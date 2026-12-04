from fastapi import Request

from src.broker.publisher import RabbitMQPublisher

def get_rabbitmq_publisher(request: Request) -> RabbitMQPublisher:
    return request.app.state.rabbitmq_publisher