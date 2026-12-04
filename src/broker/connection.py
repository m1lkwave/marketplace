import aio_pika

class RabbitMQConnection:

    def __init__(
            self,
            host: str,
            port: int,
            login: str,
            password: str,
            virtualhost: str
    ):
        self.host=host
        self.port=port
        self.login=login
        self.password=password
        self.virtualhost=virtualhost

        self.connection = None
        self.channel = None

    async def connect(self) -> None:
       self.connection = await aio_pika.connect_robust(
           host=self.host,
           port=self.port,
           login=self.login,
           password=self.password,
           virtualhost=self.virtualhost
       )

       self.channel = await self.connection.channel()

    async def close(self) -> None:
        if self.connection is not None:
            await self.connection.close()
            self.connection = None
            self.channel = None