from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
import uvicorn
import logging
import sys
from dotenv import load_dotenv
import os

# Import routers
from routers import auth, audio_streaming

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Criação da aplicação FastAPI
app = FastAPI(
    title="CalmWave API",
    description="API para processamento de áudio com denoising",
    version="1.0.0"
)

# Configuração de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Monta os routers
app.include_router(auth.router, prefix="/auth", tags=["autenticação"])
app.include_router(audio_streaming.router, prefix="/streaming", tags=["streaming de áudio"])

# Servir arquivos estáticos (removido - não há arquivos para servir)
# app.mount("/processed", StaticFiles(directory="processed"), name="processed")

@app.get("/health")
async def health_check():
    """
    Endpoint para verificar se a API está online.
    """
    return {"status": "ok", "message": "API is running!"}



@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handler global para erros não tratados"""
    logger.error(f"Erro não tratado: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Erro interno do servidor",
            "error": str(exc)
        }
    )

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=5000,
        reload=True,
        log_level="info"
    )
 