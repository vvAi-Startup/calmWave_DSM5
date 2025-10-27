"""
Rotas de streaming de áudio em tempo real via WebSocket
"""

import json
import logging
import asyncio
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.services.streaming_service_simple import streaming_service

logger = logging.getLogger(__name__)

# Criação do router
router = APIRouter(prefix="/streaming", tags=["streaming"])

class ConnectionManager:
    """
    Gerenciador de conexões WebSocket
    """
    
    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, session_id: str):
        """
        Aceita uma nova conexão WebSocket
        """
        await websocket.accept()
        self.active_connections[session_id] = websocket
        logger.info(f"Nova conexão WebSocket estabelecida: {session_id}")
    
    def disconnect(self, session_id: str):
        """
        Remove uma conexão WebSocket
        """
        if session_id in self.active_connections:
            del self.active_connections[session_id]
            logger.info(f"Conexão WebSocket encerrada: {session_id}")
    
    async def send_personal_message(self, message: dict, session_id: str):
        """
        Envia uma mensagem para uma conexão específica
        """
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Erro ao enviar mensagem para {session_id}: {str(e)}")
                self.disconnect(session_id)
    
    async def send_json(self, data: dict, session_id: str):
        """
        Envia dados JSON para uma conexão específica
        """
        await self.send_personal_message(data, session_id)

# Instância global do gerenciador de conexões
manager = ConnectionManager()

@router.websocket("/ws/audio-streaming")
async def websocket_audio_streaming(websocket: WebSocket):
    """
    Endpoint WebSocket para streaming de áudio em tempo real
    """
    session_id = None
    
    try:
        # Aceita a conexão
        await websocket.accept()
        logger.info("✅ Nova conexão WebSocket estabelecida")
        
        # Envia mensagem de boas-vindas
        await websocket.send_text(json.dumps({
            "type": "connection_established",
            "message": "Conexão WebSocket estabelecida com sucesso",
            "timestamp": asyncio.get_event_loop().time()
        }))
        
        # Loop principal para receber mensagens
        while True:
            try:
                # Recebe dados do cliente
                data = await websocket.receive_text()
                logger.info(f"📨 Mensagem recebida: {data}")
                message = json.loads(data)
                
                # Processa diferentes tipos de mensagem
                if message.get("type") == "audio_chunk":
                    await handle_audio_chunk(websocket, message)
                elif message.get("type") == "start_session":
                    session_id = message.get("session_id")
                    # Adiciona a conexão ao manager sem aceitar novamente
                    manager.active_connections[session_id] = websocket
                    logger.info(f"Nova sessão iniciada: {session_id}")
                    await websocket.send_text(json.dumps({
                        "type": "session_started",
                        "session_id": session_id,
                        "message": "Sessão iniciada com sucesso"
                    }))
                elif message.get("type") == "stop_session":
                    if session_id:
                        streaming_service.cleanup_session(session_id)
                        manager.disconnect(session_id)
                        await websocket.send_text(json.dumps({
                            "type": "session_stopped",
                            "session_id": session_id,
                            "message": "Sessão encerrada com sucesso"
                        }))
                elif message.get("type") == "ping":
                    await websocket.send_text(json.dumps({
                        "type": "pong",
                        "timestamp": asyncio.get_event_loop().time()
                    }))
                else:
                    logger.warning(f"Tipo de mensagem não reconhecido: {message.get('type')}")
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "message": f"Tipo de mensagem não reconhecido: {message.get('type')}"
                    }))
                    
            except WebSocketDisconnect:
                logger.info("🔌 Cliente desconectado")
                break
            except json.JSONDecodeError as e:
                logger.error(f"❌ Erro JSON: {str(e)}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Formato JSON inválido"
                }))
            except Exception as e:
                logger.error(f"❌ Erro ao processar mensagem WebSocket: {str(e)}")
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"Erro interno: {str(e)}"
                }))
                
    except WebSocketDisconnect:
        logger.info("🔌 Cliente desconectado")
    except Exception as e:
        logger.error(f"❌ Erro na conexão WebSocket: {str(e)}")
    finally:
        # Limpa a sessão se existir
        if session_id:
            streaming_service.cleanup_session(session_id)
            manager.disconnect(session_id)

async def handle_audio_chunk(websocket: WebSocket, message: dict):
    """
    Processa um chunk de áudio recebido via WebSocket
    """
    try:
        session_id = message.get("session_id")
        chunk_id = message.get("chunk_id")
        audio_data = message.get("audio_data")
        is_final = message.get("is_final", False)
        
        if not all([session_id, chunk_id, audio_data]):
            await websocket.send_text(json.dumps({
                "type": "error",
                "message": "Dados de áudio incompletos"
            }))
            return
        
        # Converte audio_data de base64 se necessário
        if isinstance(audio_data, str):
            import base64
            audio_data = base64.b64decode(audio_data)
        
        # Processa o chunk de áudio
        result = await streaming_service.process_audio_chunk(
            session_id=session_id,
            chunk_id=chunk_id,
            audio_data=audio_data,
            is_final=is_final
        )
        
        # Converte o resultado para base64 se houver dados processados
        if result.get("processed_audio_data"):
            import base64
            result["processed_audio_data"] = base64.b64encode(result["processed_audio_data"]).decode('utf-8')
        
        # Envia o resultado de volta
        await websocket.send_text(json.dumps({
            "type": "audio_processed",
            **result
        }))
        
    except Exception as e:
        logger.error(f"Erro ao processar chunk de áudio: {str(e)}")
        await websocket.send_text(json.dumps({
            "type": "error",
            "message": f"Erro ao processar áudio: {str(e)}"
        }))

@router.get("/sessions")
async def get_active_sessions():
    """
    Endpoint para listar sessões ativas de streaming
    """
    try:
        sessions = streaming_service.get_all_sessions()
        return {
            "status": "success",
            "message": "Sessões ativas obtidas com sucesso",
            "sessions": sessions,
            "total_sessions": len(sessions)
        }
    except Exception as e:
        logger.error(f"Erro ao obter sessões ativas: {str(e)}")
        return {
            "status": "error",
            "message": f"Erro ao obter sessões: {str(e)}"
        }

@router.get("/sessions/{session_id}")
async def get_session_status(session_id: str):
    """
    Endpoint para obter status de uma sessão específica
    """
    try:
        status = streaming_service.get_session_status(session_id)
        return {
            "status": "success",
            "message": "Status da sessão obtido com sucesso",
            "session_status": status
        }
    except Exception as e:
        logger.error(f"Erro ao obter status da sessão {session_id}: {str(e)}")
        return {
            "status": "error",
            "message": f"Erro ao obter status da sessão: {str(e)}"
        }

@router.delete("/sessions/{session_id}")
async def cleanup_session(session_id: str):
    """
    Endpoint para limpar uma sessão específica
    """
    try:
        success = streaming_service.cleanup_session(session_id)
        if success:
            return {
                "status": "success",
                "message": f"Sessão {session_id} limpa com sucesso"
            }
        else:
            return {
                "status": "error",
                "message": f"Erro ao limpar sessão {session_id}"
            }
    except Exception as e:
        logger.error(f"Erro ao limpar sessão {session_id}: {str(e)}")
        return {
            "status": "error",
            "message": f"Erro ao limpar sessão: {str(e)}"
        }

@router.post("/cleanup")
async def cleanup_old_sessions():
    """
    Endpoint para limpar sessões antigas
    """
    try:
        cleaned_count = streaming_service.cleanup_old_sessions()
        return {
            "status": "success",
            "message": f"{cleaned_count} sessões antigas foram limpas",
            "cleaned_sessions": cleaned_count
        }
    except Exception as e:
        logger.error(f"Erro ao limpar sessões antigas: {str(e)}")
        return {
            "status": "error",
            "message": f"Erro ao limpar sessões: {str(e)}"
        }
