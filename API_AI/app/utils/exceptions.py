"""
Exceções personalizadas da aplicação
"""


class CalmWaveException(Exception):
    """Exceção base da aplicação CalmWave"""
    pass


class AudioProcessingError(CalmWaveException):
    """Erro no processamento de áudio"""
    pass


class ModelNotFoundError(CalmWaveException):
    """Modelo não encontrado"""
    pass


class FileValidationError(CalmWaveException):
    """Erro na validação de arquivo"""
    pass


class DatabaseError(CalmWaveException):
    """Erro de banco de dados"""
    pass


class AuthenticationError(CalmWaveException):
    """Erro de autenticação"""
    pass


class AuthorizationError(CalmWaveException):
    """Erro de autorização"""
    pass
