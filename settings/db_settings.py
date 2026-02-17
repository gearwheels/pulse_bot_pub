from pydantic_settings import BaseSettings, SettingsConfigDict
import os

class Settings(BaseSettings):
#     DB_HOST=172.19.0.2
    # DB_PORT=5432
    # DB_USER=postgres
    # DB_PASS=postgres
    # DB_NAME=pulse_bot
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str

    model_config = SettingsConfigDict(env_file=os.path.join(os.path.dirname(__file__), '.env'))

    @property
    def db_url_asyncpg(self):
        print(f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}")
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    

settings = Settings()