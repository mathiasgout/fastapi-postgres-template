from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ACCESS_SECRET: str = "ACCESS_SECRET"
    
    ACCESS_EXPIRE: int = 60 * 5      # 5 minutes
    REFRESH_EXPIRE: int = 60 * 60 * 24 * 7  # 7 days

    ALGORITHM: str = "HS256"

    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "app"
    
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        return f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}/{self.POSTGRES_DB}"


settings = Settings() 
