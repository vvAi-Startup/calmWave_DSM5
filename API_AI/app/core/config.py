"""
Configurações centralizadas da aplicação
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Configurações da aplicação"""
    
    # Configurações da API
    API_TITLE: str = "CalmWave API"
    API_DESCRIPTION: str = "API para processamento de áudio com denoising"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Configurações do servidor
    HOST: str = "0.0.0.0"
    PORT: int = 5000
    
    # Configurações do banco de dados
    MONGO_URI: str = "mongodb://localhost:27017/"
    DATABASE_NAME: str = "calmwave"
    
    # Configurações de autenticação
    SECRET_KEY: str = "calmwavesecret"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Configurações do modelo de áudio
    MODEL_PATH: str = "best_denoiser_model.pth"
    
    # Configurações de áudio
    SAMPLE_RATE: int = 16000
    N_FFT: int = 512
    HOP_LENGTH: int = 128
    SEGMENT_LENGTH: int = 32000  # 2 segundos
    
    # Configurações de logging
    LOG_LEVEL: str = "INFO"
    
    # Configurações de arquivos
    UPLOAD_FOLDER: str = "uploads"
    TEMP_WAV_FOLDER: str = "temp_wavs"
    PROCESSED_FOLDER: str = "processed"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    
    # Configurações CORS
    CORS_ORIGINS: list = ["*"]
    CORS_CREDENTIALS: bool = True
    CORS_METHODS: list = ["*"]
    CORS_HEADERS: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Instância global das configurações
settings = Settings()
