from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    APP_NAME: str = "ripple"
    APP_ENV: str = "development"
    LOG_LEVEL: str = "info"
    BACKEND_PORT: int = 8000
    BACKEND_HOST: str = "0.0.0.0"
    FRONTEND_URL: str = "http://localhost:3000"
    POSTGRES_USER: str = "ripple"
    POSTGRES_PASSWORD: str = "ripple_dev_password_change_me"
    POSTGRES_DB: str = "ripple"
    POSTGRES_HOST: str = "db"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str = "postgresql+psycopg2://ripple:ripple_dev_password_change_me@localhost:5432/ripple"
    SECRET_KEY: str = "dev-secret-key-change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    DEMO_CITIZEN_EMAIL: str = "citizen@ripple.app"
    DEMO_CITIZEN_PASSWORD: str = "citizen123"
    DEMO_OFFICER_EMAIL: str = "officer@ripple.app"
    DEMO_OFFICER_PASSWORD: str = "officer123"
    COPERNICUS_USERNAME: str = ""
    COPERNICUS_PASSWORD: str = ""
    COPERNICUS_API_BASE: str = "https://dataspace.copernicus.eu"
    LOCAL_STORAGE_DIR: str = "/data"
    MAX_UPLOAD_SIZE_MB: int = 10
    ML_MODELS_DIR: str = "/app/ml_models"
    ML_DEFAULT_MODEL_VERSION: str = "0.1.0"
    MNDWI_WATER_THRESHOLD: float = 0.15
    WATER_CRS: str = "EPSG:32643"
    OUTPUT_RESOLUTION_M: int = 10
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"
settings = Settings()


