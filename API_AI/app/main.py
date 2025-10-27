"""
Aplicação principal CalmWave API
"""

from fastapi import FastAPI, Request, HTTPException, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

# Importa configurações e utilitários
from app.core.config import settings
from app.utils.logging_config import setup_logging
from app.utils.exceptions import CalmWaveException
from app.middleware.error_handler import (
    http_exception_handler,
    validation_exception_handler,
    calmwave_exception_handler,
    general_exception_handler
)
from app.middleware.security import SecurityMiddleware, RequestLoggingMiddleware

# Importa routers
from app.api.v1 import audio, auth, streaming

# Configura logging
setup_logging()
import logging
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """
    Cria e configura a aplicação FastAPI
    
    Returns:
        FastAPI: Instância da aplicação configurada
    """
    
    # Cria a aplicação FastAPI
    app = FastAPI(
        title=settings.API_TITLE,
        description=settings.API_DESCRIPTION,
        version=settings.API_VERSION,
        debug=settings.DEBUG,
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # Adiciona middlewares
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=settings.CORS_CREDENTIALS,
        allow_methods=settings.CORS_METHODS,
        allow_headers=settings.CORS_HEADERS,
    )
    
    # Adiciona middlewares personalizados
    app.add_middleware(SecurityMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    
    # Configura handlers de exceção
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(CalmWaveException, calmwave_exception_handler)
    app.add_exception_handler(Exception, general_exception_handler)
    
    # Inclui routers
    app.include_router(audio.router, prefix="/api/v1")
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(streaming.router, prefix="/api/v1")
    
    # Aliases para compatibilidade com rotas antigas
    app.include_router(audio.router, prefix="", tags=["áudio (compatibilidade)"])
    app.include_router(auth.router, prefix="", tags=["autenticação (compatibilidade)"])
    app.include_router(streaming.router, prefix="", tags=["streaming (compatibilidade)"])
    
    # Endpoint WebSocket direto (sem prefixo)
    from app.api.v1.streaming import websocket_audio_streaming
    app.add_websocket_route("/ws/audio-streaming", websocket_audio_streaming)
    
    # Endpoint WebSocket de teste simples
    @app.websocket("/ws/test")
    async def websocket_test(websocket: WebSocket):
        await websocket.accept()
        logger.info("✅ Cliente conectado ao WebSocket de teste")
        
        try:
            # Envia mensagem de boas-vindas
            await websocket.send_text('{"type": "connection_established", "message": "Conexão WebSocket de teste estabelecida!"}')
            
            while True:
                # Aguarda mensagens do cliente
                data = await websocket.receive_text()
                logger.info(f"📨 Mensagem recebida: {data}")
                
                # Responde com echo
                await websocket.send_text(f'{{"type": "echo", "message": "Echo: {data}"}}')
                
        except Exception as e:
            logger.error(f"❌ Erro no WebSocket de teste: {str(e)}")
    
    # Monta arquivos estáticos
    app.mount("/processed", StaticFiles(directory=settings.PROCESSED_FOLDER), name="processed")
    
    # Endpoint raiz
    @app.get("/", tags=["Root"])
    async def read_root():
        """
        Endpoint raiz da API
        """
        return {
            "message": "Bem-vindo à CalmWave API",
            "version": settings.API_VERSION,
            "docs": "/docs",
            "health": "/health"
        }
    
    # Endpoint de health check
    @app.get("/health", tags=["Health"])
    async def health_check():
        """
        Endpoint para verificar se a API está funcionando
        """
        return {
            "status": "ok",
            "message": "API is running!",
            "version": settings.API_VERSION
        }
    
    return app


# Cria a instância da aplicação
app = create_app()

# Eventos de inicialização e encerramento
@app.on_event("startup")
async def startup_event():
    """
    Evento executado na inicialização da aplicação
    """
    logger.info("🚀 Iniciando CalmWave API...")
    logger.info(f"📍 Versão: {settings.API_VERSION}")
    logger.info(f"🔧 Debug: {settings.DEBUG}")
    logger.info("✅ Aplicação iniciada com sucesso!")


@app.on_event("shutdown")
async def shutdown_event():
    """
    Evento executado no encerramento da aplicação
    """
    logger.info("🛑 Encerrando CalmWave API...")
    logger.info("✅ Aplicação encerrada com sucesso!")


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
