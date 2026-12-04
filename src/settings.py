from pydantic_settings import BaseSettings, SettingsConfigDict


class Setttings(BaseSettings):
    db_host: str
    db_port: str
    db_name: str
    db_user: str
    db_password: str

    jwt_secret_key: str

    s3_endpoint: str
    s3_access_key: str
    s3_secret_key: str
    s3_bucket: str

    rabbitmq_host: str
    rabbitmq_port: int
    rabbitmq_user: str
    rabbitmq_password: str

    smtp_host: str
    smtp_port: int
    smtp_from_email: str

    @property
    def DATABASE_URL(self):
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

settings = Setttings()

