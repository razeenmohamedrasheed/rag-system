from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str

    # App
    APP_ENV: str = "development"
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # logs
    LOG_LEVEL: str = "INFO"
    CLOUDWATCH_LOG_GROUP: str
    CLOUDWATCH_LOG_STREAM: str

    # # AWS
    AWS_ACCESS_KEY_ID: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_REGION: str
    AWS_S3_BUCKET_NAME: str

    # # OpenAI
    # OPENAI_API_KEY: str = ""

    class Config:
        env_file = ".env"


settings = Settings()