"""
Validadores para a aplicação
"""

import os
from fastapi import HTTPException
from typing import Optional
from app.core.config import settings
from app.utils.exceptions import FileValidationError


def validate_audio_file(filename: Optional[str], content_type: Optional[str] = None) -> None:
    """
    Valida se o arquivo de áudio é válido
    
    Args:
        filename: Nome do arquivo
        content_type: Tipo de conteúdo
        
    Raises:
        FileValidationError: Se o arquivo não for válido
    """
    if not filename:
        raise FileValidationError("Nome do arquivo não fornecido")
    
    # Verifica extensão
    allowed_extensions = ['.wav', '.m4a', '.mp3', '.flac']
    file_ext = os.path.splitext(filename.lower())[1]
    
    if file_ext not in allowed_extensions:
        raise FileValidationError(
            f"Formato de arquivo inválido. Formatos permitidos: {', '.join(allowed_extensions)}"
        )
    
    # Verifica tamanho do arquivo (se fornecido)
    # Esta validação seria feita no endpoint com o arquivo real


def validate_session_id(session_id: str) -> None:
    """
    Valida se o ID da sessão é válido
    
    Args:
        session_id: ID da sessão
        
    Raises:
        ValueError: Se o ID não for válido
    """
    if not session_id or len(session_id) < 10:
        raise ValueError("ID de sessão inválido")


def validate_file_size(file_size: int) -> None:
    """
    Valida se o tamanho do arquivo está dentro do limite
    
    Args:
        file_size: Tamanho do arquivo em bytes
        
    Raises:
        FileValidationError: Se o arquivo for muito grande
    """
    if file_size > settings.MAX_FILE_SIZE:
        max_size_mb = settings.MAX_FILE_SIZE // (1024 * 1024)
        raise FileValidationError(
            f"Arquivo muito grande. Tamanho máximo permitido: {max_size_mb}MB"
        )


def validate_upload_path(path: str) -> None:
    """
    Valida se o caminho de upload é seguro
    
    Args:
        path: Caminho do arquivo
        
    Raises:
        FileValidationError: Se o caminho não for seguro
    """
    # Verifica se o caminho não contém caracteres perigosos
    dangerous_chars = ['..', '~', '$', '&', '|', ';', '`']
    
    for char in dangerous_chars:
        if char in path:
            raise FileValidationError("Caminho de arquivo contém caracteres perigosos")
    
    # Verifica se o caminho não sai dos diretórios permitidos
    abs_path = os.path.abspath(path)
    allowed_dirs = [
        os.path.abspath(settings.UPLOAD_FOLDER),
        os.path.abspath(settings.TEMP_WAV_FOLDER),
        os.path.abspath(settings.PROCESSED_FOLDER)
    ]
    
    if not any(abs_path.startswith(allowed_dir) for allowed_dir in allowed_dirs):
        raise FileValidationError("Caminho de arquivo fora dos diretórios permitidos")
