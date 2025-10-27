#!/usr/bin/env python3
"""
Script para executar a API em modo de desenvolvimento
"""
import uvicorn
import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

if __name__ == "__main__":
    # Configurações de desenvolvimento
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "5000"))
    reload = os.getenv("DEBUG", "True").lower() == "true"
    
    print(f"🚀 Iniciando CalmWave API em modo de desenvolvimento...")
    print(f"📍 Host: {host}")
    print(f"🔌 Porta: {port}")
    print(f"🔄 Reload: {reload}")
    print(f"📚 Documentação: http://{host}:{port}/docs")
    print(f"📖 ReDoc: http://{host}:{port}/redoc")
    print(f"❤️  Health Check: http://{host}:{port}/health")
    print("-" * 50)
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
