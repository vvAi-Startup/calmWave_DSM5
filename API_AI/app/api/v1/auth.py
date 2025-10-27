"""
Rotas de autenticação da API v1
"""

import logging
from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pymongo import MongoClient
from app.core.config import settings
from app.models.schemas import Token, LoginRequest, User
from app.utils.exceptions import AuthenticationError, AuthorizationError

# Configuração de logging
logger = logging.getLogger(__name__)

# Criação do router
router = APIRouter(prefix="/auth", tags=["autenticação"])

# Configurações de segurança
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")

# Conecta ao MongoDB
try:
    mongo = MongoClient(settings.MONGO_URI)
    db = mongo[settings.DATABASE_NAME]
    users_collection = db['users']
    logger.info("Conectado ao MongoDB para autenticação.")
except Exception as e:
    logger.error(f"Erro ao conectar ao MongoDB: {str(e)}")
    raise


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verifica se a senha está correta
    
    Args:
        plain_password: Senha em texto plano
        hashed_password: Senha hasheada
        
    Returns:
        bool: True se a senha estiver correta
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    Gera hash da senha
    
    Args:
        password: Senha em texto plano
        
    Returns:
        str: Senha hasheada
    """
    return pwd_context.hash(password)


def get_user(username: str) -> Optional[dict]:
    """
    Busca usuário no banco de dados
    
    Args:
        username: Nome de usuário
        
    Returns:
        dict: Dados do usuário ou None
    """
    user = users_collection.find_one({"username": username})
    if user:
        # Remove o ObjectId para serialização
        user["_id"] = str(user["_id"])
    return user


def authenticate_user(username: str, password: str) -> Optional[dict]:
    """
    Autentica um usuário
    
    Args:
        username: Nome de usuário
        password: Senha
        
    Returns:
        dict: Dados do usuário autenticado ou None
    """
    user = get_user(username)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Cria token de acesso JWT
    
    Args:
        data: Dados para incluir no token
        expires_delta: Tempo de expiração
        
    Returns:
        str: Token JWT
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    """
    Obtém o usuário atual a partir do token
    
    Args:
        token: Token JWT
        
    Returns:
        dict: Dados do usuário atual
        
    Raises:
        HTTPException: Se o token for inválido
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Não foi possível validar as credenciais",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = get_user(username)
    if user is None:
        raise credentials_exception
    
    return user


async def get_current_active_user(current_user: dict = Depends(get_current_user)) -> dict:
    """
    Obtém o usuário ativo atual
    
    Args:
        current_user: Usuário atual
        
    Returns:
        dict: Dados do usuário ativo
        
    Raises:
        HTTPException: Se o usuário estiver desabilitado
    """
    if current_user.get("disabled"):
        raise HTTPException(status_code=400, detail="Usuário desabilitado")
    return current_user


@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    Endpoint para autenticação e obtenção de token
    
    Args:
        form_data: Dados do formulário de login
        
    Returns:
        Token: Token de acesso
        
    Raises:
        HTTPException: Se as credenciais forem inválidas
    """
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nome de usuário ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["username"]}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=User)
async def read_users_me(current_user: dict = Depends(get_current_active_user)):
    """
    Endpoint para obter informações do usuário atual
    
    Args:
        current_user: Usuário atual
        
    Returns:
        User: Dados do usuário
    """
    return current_user


@router.post("/register")
async def register_user(user_data: LoginRequest):
    """
    Endpoint para registro de novo usuário
    
    Args:
        user_data: Dados do usuário
        
    Returns:
        dict: Confirmação de registro
        
    Raises:
        HTTPException: Se o usuário já existir
    """
    # Verifica se o usuário já existe
    existing_user = get_user(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Nome de usuário já está em uso"
        )
    
    # Cria novo usuário
    hashed_password = get_password_hash(user_data.password)
    user_doc = {
        "username": user_data.username,
        "hashed_password": hashed_password,
        "disabled": False,
        "created_at": datetime.utcnow().isoformat()
    }
    
    try:
        result = users_collection.insert_one(user_doc)
        logger.info(f"Novo usuário registrado: {user_data.username}")
        
        return {
            "status": "success",
            "message": "Usuário registrado com sucesso",
            "user_id": str(result.inserted_id)
        }
    except Exception as e:
        logger.error(f"Erro ao registrar usuário: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="Erro interno do servidor"
        )
