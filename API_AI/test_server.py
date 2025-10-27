"""
Servidor de teste simples para verificar se a API está funcionando
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="CalmWave API Test", version="1.0.0")

# Adiciona CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "CalmWave API Test - Funcionando!"}

@app.get("/health")
async def health():
    return {"status": "ok", "message": "API is running!", "version": "1.0.0"}

@app.get("/test")
async def test():
    return {"test": "success", "message": "Teste funcionando!"}

if __name__ == "__main__":
    print("🚀 Iniciando servidor de teste...")
    uvicorn.run(app, host="0.0.0.0", port=8000)
