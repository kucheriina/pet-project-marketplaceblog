from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    minio_host: str
    minio_port: int
    minio_access_key: str
    minio_secret_key: str

    database_url: str
    redis_url: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    TESTING: bool = False

    @property
    def minio_url(self) -> str:
        return f"http://{self.minio_host}:{self.minio_port}"

    model_config = {
        "env_file": os.getenv("ENV_FILE", ".env"),
        "extra": "allow",
    }


settings = Settings()
