from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from src.settings import settings
from src.broker.connection import RabbitMQConnection
from src.broker.topology import declare_topology
from src.broker.publisher import RabbitMQPublisher
from src.routers.stone_api import stone_router
from src.routers.user_api import user_router
from src.routers.auth_api import auth_router
from src.routers.order_api import order_router
from src.services.exceptions import StoneNotFoundError, UserNotFoundError, InvalidCredentialsError
from src.authorization.jwt import security

@asynccontextmanager
async def lifespan(app: FastAPI):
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

        app.state.rabbitmq_connection = rabbitmq
        app.state.rabbitmq_publisher = RabbitMQPublisher(rabbitmq.channel)

        yield

    finally:
        await rabbitmq.close()

app = FastAPI(lifespan=lifespan)

security.handle_errors(app)

app.include_router(user_router)
app.include_router(stone_router)
app.include_router(auth_router)
app.include_router(order_router)

@app.exception_handler(StoneNotFoundError)
async def stone_not_found_handler(
    request: Request,
    exc: StoneNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": "Stone Not Found"}
    )

@app.exception_handler(UserNotFoundError)
async def user_not_found_handler(
    request: Request,
    exc: UserNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": "UserNotFound"}
    )

@app.exception_handler(InvalidCredentialsError)
async def login_error_handler(
    request: Request,
    exc: UserNotFoundError,
) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"detail": "Incorrect username or password"},
        headers={"WWW-Authenticate": "Bearer"}
    )