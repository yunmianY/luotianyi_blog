from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    # 数据库
    DB_HOST: str = Field("localhost", env="DB_HOST")
    DB_PORT: int = Field(3306, env="DB_PORT")
    DB_USER: str = Field("root", env="DB_USER")
    DB_PASSWORD: str = Field('root', env="DB_PASSWORD")
    DB_NAME: str = Field("luotianyi_db", env="DB_NAME")

    @property
    def DATABASE_URL(self) -> str:
        # 使用 aiomysql 异步驱动
        return f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # Redis
    REDIS_HOST: str = Field("localhost", env="REDIS_HOST")
    REDIS_PORT: int = Field(6379, env="REDIS_PORT")
    REDIS_DB: int = Field(0, env="REDIS_DB")

    # JWT
    SECRET_KEY: str = Field("d7f9e3a1c5b8e2f4a6d", env="SECRET_KEY")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 150
    REFRESH_TOKEN_EXPIRE_DAYS: int = 70

    class Config:
        env_file = "../.env"
        case_sensitive = True


settings = Settings()