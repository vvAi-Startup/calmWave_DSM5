#!/usr/bin/env python3
"""
Script principal para executar a CalmWave API
"""

import uvicorn
from app.main import app
from app.core.config import settings

if __name__ == "__main__":
    print("🚀 Iniciando CalmWave API...")
    print(f"📍 Host: {settings.HOST}")
    print(f"🔌 Porta: {settings.PORT}")
    print(f"🔄 Reload: {settings.DEBUG}")
    print(f"📚 Documentação: http://{settings.HOST}:{settings.PORT}/docs")
    print(f"📖 ReDoc: http://{settings.HOST}:{settings.PORT}/redoc")
    print(f"❤️  Health Check: http://{settings.HOST}:{settings.PORT}/health")
    print("--------------------------------------------------")
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
