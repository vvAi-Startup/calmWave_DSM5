"""
Modelos de dados (schemas) para a API
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class AudioResponse(BaseModel):
    """Resposta padrão para operações de áudio"""
    upload_id: str
    status: str
    message: str
    processed_audio_url: Optional[str] = None


class AudioListResponse(BaseModel):
    """Resposta para listagem de áudios"""
    status: str
    message: str
    data: List[dict]


class AudioFile(BaseModel):
    """Modelo de arquivo de áudio"""
    id: str
    session_id: str
    filename: str
    path: str
    size: int
    created_at: float
    title: str
    status: str
    message: str


class ModelStatusResponse(BaseModel):
    """Resposta para status do modelo"""
    status: str
    message: str
    model_status: dict


class HealthResponse(BaseModel):
    """Resposta para health check"""
    status: str
    message: str


class ErrorResponse(BaseModel):
    """Resposta de erro padrão"""
    status: str = "error"
    message: str
    error: Optional[str] = None


class TokenData(BaseModel):
    """Dados do token JWT"""
    username: Optional[str] = None


class User(BaseModel):
    """Modelo de usuário"""
    username: str
    email: Optional[str] = None
    full_name: Optional[str] = None
    disabled: Optional[bool] = None


class UserInDB(User):
    """Modelo de usuário no banco de dados"""
    hashed_password: str


class Token(BaseModel):
    """Modelo de token"""
    access_token: str
    token_type: str


class LoginRequest(BaseModel):
    """Modelo para requisição de login"""
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
