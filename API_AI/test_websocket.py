"""
Teste simples de WebSocket
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="WebSocket Test")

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
    return {"message": "WebSocket Test Server"}

@app.get("/health")
async def health():
    return {"status": "ok", "message": "WebSocket Test Server is running!"}

@app.websocket("/ws/test")
async def websocket_test(websocket: WebSocket):
    await websocket.accept()
    print("✅ Cliente conectado ao WebSocket de teste")
    
    try:
        while True:
            # Envia uma mensagem de boas-vindas
            await websocket.send_text('{"type": "connection_established", "message": "Conexão WebSocket estabelecida com sucesso!"}')
            
            # Aguarda mensagens do cliente
            data = await websocket.receive_text()
            print(f"📨 Mensagem recebida: {data}")
            
            # Responde com echo
            await websocket.send_text(f'{{"type": "echo", "message": "Echo: {data}"}}')
            
    except WebSocketDisconnect:
        print("🔌 Cliente desconectado")

if __name__ == "__main__":
    print("🚀 Iniciando servidor de teste WebSocket...")
    uvicorn.run(app, host="0.0.0.0", port=5001)
