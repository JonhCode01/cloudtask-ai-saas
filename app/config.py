"""
Configurações centrais da aplicação.
Tudo é lido de variáveis de ambiente (12-factor app), com defaults
seguros para desenvolvimento local.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "CloudTask AI SaaS"
    ENV: str = "development"

    # --- Banco de dados (PostgreSQL / AWS RDS) ---
    DATABASE_URL: str = "postgresql+psycopg2://cloudtask:cloudtask@db:5432/cloudtask"

    # --- Autenticação (JWT) ---
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION_USE_A_RANDOM_SECRET"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h

    # --- Armazenamento de arquivos ---
    # "local" para desenvolvimento, "s3" para produção (AWS S3)
    STORAGE_BACKEND: str = "local"
    LOCAL_UPLOAD_DIR: str = "uploads_local"

    # --- AWS S3 ---
    AWS_S3_BUCKET: str = "cloudtask-ai-saas-uploads"
    AWS_REGION: str = "us-east-1"
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_SESSION_TOKEN: str = ""  # AWS Academy usa credenciais temporárias (com session token)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
