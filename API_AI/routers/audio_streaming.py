from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException, Depends, Query
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import os
import uuid
import logging
import time
import json
import asyncio
import base64
import requests
from collections import defaultdict
from pymongo import MongoClient
from dotenv import load_dotenv
# AudioProcessor removido - não necessário para streaming em tempo real
from routers.auth import get_current_user
from jose import JWTError, jwt

# Carrega variáveis de ambiente
load_dotenv()

# Configuração de logging
logger = logging.getLogger(__name__)

# Criação do router
router = APIRouter()

# AudioProcessor removido - streaming em tempo real não precisa salvar arquivos

# Conecta ao MongoDB
try:
    mongo_uri = os.getenv('MONGO_URI')
    if not mongo_uri:
        raise ValueError("Variável de ambiente 'MONGO_URI' não está definida.")
    mongo = MongoClient(mongo_uri)
    db = mongo['calmwave']
    usuarios_collection = db['usuarios']
    playlists_collection = db['playlists']
    audios_collection = db['audios']
    streaming_sessions_collection = db['streaming_sessions']
    logger.info("Conectado ao MongoDB com sucesso.")
except Exception as e:
    logger.error(f"Erro ao conectar ao MongoDB: {str(e)}", exc_info=True)
    raise

# Configuração JWT
SECRET_KEY = os.getenv('SECRET_KEY')
ALGORITHM = "HS256"

# Configurações do microserviço de IA
DENOISE_SERVICE_URL = os.getenv("DENOISE_SERVER", "http://10.67.57.148:8000")
WEBHOOK_ENDPOINT = os.getenv("WEBHOOK_ENDPOINT", "/webhook/audio-processed")

# Gerenciador de conexões WebSocket
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.session_data: Dict[str, Dict[str, Any]] = defaultdict(dict)
        self.audio_buffers: Dict[str, List[bytes]] = defaultdict(list)
        self.user_sessions: Dict[str, List[str]] = defaultdict(list)  # Mapeia user_id para session_ids
    
    async def connect(self, websocket: WebSocket, session_id: str, user_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket
        self.session_data[session_id] = {
            'user_id': user_id,
            'started_at': time.time(),
            'chunks_received': 0,
            'total_bytes': 0,
            'status': 'connected',
            'last_chunk_time': time.time(),
            'original_chunks': [],
            'processed_chunks': []
        }
        self.audio_buffers[session_id] = []
        self.user_sessions[user_id].append(session_id)
        logger.info(f"WebSocket conectado para sessão: {session_id} (usuário: {user_id})")
    
    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            user_id = self.session_data.get(session_id, {}).get('user_id')
            if user_id and session_id in self.user_sessions.get(user_id, []):
                self.user_sessions[user_id].remove(session_id)
            del self.active_connections[session_id]
        if session_id in self.session_data:
            self.session_data[session_id]['status'] = 'disconnected'
        if session_id in self.audio_buffers:
            del self.audio_buffers[session_id]
        logger.info(f"WebSocket desconectado para sessão: {session_id}")
    
    async def send_message(self, session_id: str, message: dict):
        if session_id in self.active_connections:
            try:
                await self.active_connections[session_id].send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Erro ao enviar mensagem para sessão {session_id}: {e}")
                self.disconnect(session_id)
    
    def get_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        return self.session_data.get(session_id)
    
    def add_audio_chunk(self, session_id: str, chunk_data: bytes, chunk_index: int):
        """Adiciona um chunk de áudio ao buffer da sessão com mapeamento"""
        if session_id in self.audio_buffers:
            self.audio_buffers[session_id].append(chunk_data)
            self.session_data[session_id]['chunks_received'] += 1
            self.session_data[session_id]['total_bytes'] += len(chunk_data)
            self.session_data[session_id]['last_chunk_time'] = time.time()
            self.session_data[session_id]['original_chunks'].append({
                'index': chunk_index,
                'size': len(chunk_data),
                'timestamp': time.time()
            })
    
    def add_processed_chunk(self, session_id: str, chunk_data: bytes, chunk_index: int):
        """Adiciona um chunk processado pelo microserviço de IA com ordenação"""
        if session_id in self.session_data:
            # Adiciona chunk com índice para ordenação
            chunk_info = {
                'index': chunk_index,
                'data': chunk_data,
                'size': len(chunk_data),
                'timestamp': time.time()
            }
            self.session_data[session_id]['processed_chunks'].append(chunk_info)
            
            # Ordena chunks por índice
            self.session_data[session_id]['processed_chunks'].sort(key=lambda x: x['index'])
    
    def get_audio_buffer(self, session_id: str) -> List[bytes]:
        """Retorna o buffer de áudio de uma sessão"""
        return self.audio_buffers.get(session_id, [])
    
    def clear_audio_buffer(self, session_id: str):
        """Limpa o buffer de áudio de uma sessão"""
        if session_id in self.audio_buffers:
            del self.audio_buffers[session_id]
    
    def get_user_sessions(self, user_id: str) -> List[str]:
        """Retorna todas as sessões ativas de um usuário"""
        return self.user_sessions.get(user_id, [])
    
    def get_next_ordered_chunk(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retorna o próximo chunk processado na ordem correta"""
        if session_id not in self.session_data:
            return None
        
        processed_chunks = self.session_data[session_id]['processed_chunks']
        if not processed_chunks:
            return None
        
        # Retorna o chunk com menor índice (próximo na sequência)
        return processed_chunks[0]
    
    def remove_processed_chunk(self, session_id: str, chunk_index: int):
        """Remove um chunk processado após ser enviado"""
        if session_id in self.session_data:
            self.session_data[session_id]['processed_chunks'] = [
                chunk for chunk in self.session_data[session_id]['processed_chunks']
                if chunk['index'] != chunk_index
            ]

manager = ConnectionManager()

# Modelos Pydantic
class StreamingSession(BaseModel):
    session_id: str
    user_id: str
    status: str
    started_at: float
    chunks_received: int
    total_bytes: int
    estimated_duration: Optional[float] = None
    created_at: float
    last_activity: float

class StreamingResponse(BaseModel):
    session_id: str
    status: str
    message: str
    estimated_duration: Optional[float] = None
    chunks_received: int = 0

class AudioChunkMessage(BaseModel):
    type: str
    session_id: str
    chunk_data: str  # Base64 encoded
    chunk_index: int
    sample_rate: int = 44100
    channels: int = 1
    bit_depth: int = 16
    timestamp: Optional[float] = None

class ProcessedAudioChunk(BaseModel):
    session_id: str
    user_id: str
    chunk_data: str  # Base64 encoded
    chunk_index: int
    processing_time: float
    timestamp: float

# Função para enviar chunk individual para o microserviço de IA (STREAMING EM TEMPO REAL)
async def send_chunk_to_ai_service(session_id: str, user_id: str, chunk_data: bytes, chunk_index: int):
    """
    Envia um chunk individual para o microserviço de IA para processamento em tempo real
    """
    try:
        webhook_data = {
            "session_id": session_id,
            "user_id": user_id,
            "chunk_index": chunk_index,
            "status": "chunk_ready_for_processing",
            "timestamp": time.time(),
            "chunk_size": len(chunk_data)
        }
        
        # Envia o chunk como arquivo para o microserviço de IA
        files = {
            'audio_chunk': (f'chunk_{chunk_index}.wav', chunk_data, 'audio/wav')
        }
        
        response = requests.post(
            f"{DENOISE_SERVICE_URL}/audio/denoise-chunk",
            data=webhook_data,
            files=files,
            timeout=30  # 30 segundos para processamento de chunk
        )
        
        if response.status_code == 200:
            logger.info(f"Chunk {chunk_index} enviado com sucesso para IA (sessão {session_id})")
            return True, response
        else:
            logger.warning(f"Chunk {chunk_index} falhou para sessão {session_id}: {response.status_code}")
            return False, response
            
    except Exception as e:
        logger.error(f"Erro ao enviar chunk {chunk_index} para sessão {session_id}: {e}")
        return False, None

# Função para enviar webhook para o microserviço de IA (ÁUDIO COMPLETO)
async def send_webhook_to_ai_service(session_id: str, user_id: str, audio_data: bytes, metadata: Dict[str, Any]):
    """
    Envia webhook para o microserviço de IA com o áudio completo para processamento
    """
    try:
        webhook_data = {
            "session_id": session_id,
            "user_id": user_id,
            "status": "ready_for_processing",
            "timestamp": time.time(),
            "metadata": metadata
        }
        
        # Envia o áudio como arquivo para o microserviço de IA
        files = {
            'audio_file': ('audio.wav', audio_data, 'audio/wav')
        }
        
        response = requests.post(
            f"{DENOISE_SERVICE_URL}/audio/denoise",
            data=webhook_data,
            files=files,
            timeout=300  # 5 minutos para processamento
        )
        
        if response.status_code == 200:
            logger.info(f"Webhook enviado com sucesso para sessão {session_id}")
            return True, response
        else:
            logger.warning(f"Webhook falhou para sessão {session_id}: {response.status_code}")
            return False, response
            
    except Exception as e:
        logger.error(f"Erro ao enviar webhook para sessão {session_id}: {e}")
        return False, None

# Função para processar áudio em background
async def process_audio_in_background(session_id: str, user_id: str, audio_data: bytes):
    """
    Processa o áudio completo em background e envia para o microserviço de IA
    """
    try:
        # Para streaming em tempo real, não salvamos arquivos
        filename = f"original_{session_id}_{int(time.time())}.wav"
        saved_path = f"memory://{filename}"  # Identificador virtual
        
        # Calcula metadados
        metadata = {
            "filename": filename,
            "file_size": len(audio_data),
            "chunks_count": len(manager.get_audio_buffer(session_id)),
            "sample_rate": 44100,
            "channels": 1,
            "bit_depth": 16,
            "original_path": saved_path
        }
        
        # Salva informações no MongoDB
        audios_collection.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "session_id": session_id,
                    "user_id": user_id,
                    "filename": filename,
                    "file_path": saved_path,
                    "file_size": len(audio_data),
                    "status": "processing",
                    "chunks_count": metadata["chunks_count"],
                    "created_at": time.time(),
                    "last_updated_at": time.time(),
                    "metadata": metadata
                }
            },
            upsert=True
        )
        
        # Atualiza status da sessão de streaming
        streaming_sessions_collection.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "status": "processing",
                    "original_audio_path": saved_path,
                    "processing_started_at": time.time(),
                    "total_chunks": metadata["chunks_count"]
                }
            }
        )
        
        # Notifica o cliente que o processamento começou
        await manager.send_message(session_id, {
            "type": "processing_started",
            "session_id": session_id,
            "message": "Áudio enviado para processamento de IA",
            "timestamp": time.time()
        })
        
        # Envia webhook para o microserviço de IA
        success, response = await send_webhook_to_ai_service(session_id, user_id, audio_data, metadata)
        
        if success and response:
            try:
                response_data = response.json()
                processed_audio_path = response_data.get('processed_audio_path')
                
                if processed_audio_path:
                    # Atualiza status para processado
                    audios_collection.update_one(
                        {"session_id": session_id},
                        {
                            "$set": {
                                "status": "processed",
                                "processed_audio_path": processed_audio_path,
                                "processing_completed_at": time.time(),
                                "last_updated_at": time.time()
                            }
                        }
                    )
                    
                    streaming_sessions_collection.update_one(
                        {"session_id": session_id},
                        {
                            "$set": {
                                "status": "processed",
                                "processed_audio_path": processed_audio_path,
                                "processing_completed_at": time.time()
                            }
                        }
                    )
                    
                    # Notifica o cliente que o processamento foi concluído
                    await manager.send_message(session_id, {
                        "type": "processing_completed",
                        "session_id": session_id,
                        "processed_audio_path": processed_audio_path,
                        "message": "Áudio processado com sucesso",
                        "timestamp": time.time()
                    })
                    
                    logger.info(f"Áudio processado com sucesso para sessão {session_id}")
                else:
                    raise Exception("Caminho do áudio processado não retornado pelo microserviço")
                    
            except Exception as e:
                logger.error(f"Erro ao processar resposta do microserviço para sessão {session_id}: {e}")
                await manager.send_message(session_id, {
                    "type": "processing_error",
                    "session_id": session_id,
                    "message": f"Erro no processamento: {str(e)}",
                    "timestamp": time.time()
                })
        else:
            await manager.send_message(session_id, {
                "type": "processing_error",
                "session_id": session_id,
                "message": "Falha ao enviar áudio para processamento",
                "timestamp": time.time()
            })
        
    except Exception as e:
        logger.error(f"Erro ao processar áudio para sessão {session_id}: {e}")
        # Notifica erro ao cliente
        await manager.send_message(session_id, {
            "type": "error",
            "message": f"Erro ao processar áudio: {str(e)}",
            "timestamp": time.time()
        })

@router.websocket("/ws/{session_id}")
async def websocket_endpoint(
    websocket: WebSocket, 
    session_id: str,
    token: str = Query(...)
):
    """
    WebSocket endpoint para comunicação em tempo real durante streaming de áudio.
    Permite:
    - Receber chunks de áudio do frontend
    - Enviar status de processamento
    - Receber chunks processados do microserviço de IA
    - Notificações de conclusão
    """
    # Validar token antes de aceitar conexão
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            await websocket.close(code=4001, reason="Token inválido")
            return
    except JWTError:
        await websocket.close(code=4001, reason="Token inválido")
        return
    
    await manager.connect(websocket, session_id, user_id)
    
    try:
        # Inicializa a sessão no MongoDB
        streaming_sessions_collection.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "session_id": session_id,
                    "user_id": user_id,
                    "status": "connected",
                    "started_at": time.time(),
                    "chunks_received": 0,
                    "total_bytes": 0,
                    "last_activity": time.time()
                }
            },
            upsert=True
        )
        
        # Envia confirmação de conexão
        await manager.send_message(session_id, {
            "type": "connection_established",
            "session_id": session_id,
            "user_id": user_id,
            "timestamp": time.time(),
            "message": "Conexão WebSocket estabelecida"
        })
        
        while True:
            # Aguarda mensagens do cliente
            data = await websocket.receive_text()
            message = json.loads(data)
            
            message_type = message.get("type")
            
            if message_type == "audio_chunk":
                # Processa chunk de áudio recebido do frontend
                await process_audio_chunk(session_id, message)
            elif message_type == "end_streaming":
                # Finaliza o streaming e envia para processamento
                await finalize_streaming_session(session_id, user_id)
                break
            elif message_type == "ping":
                # Responde ao ping
                await manager.send_message(session_id, {
                    "type": "pong",
                    "timestamp": time.time()
                })
            else:
                logger.warning(f"Tipo de mensagem desconhecido: {message_type}")
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket desconectado para sessão: {session_id}")
    except Exception as e:
        logger.error(f"Erro no WebSocket para sessão {session_id}: {e}")
    finally:
        manager.disconnect(session_id)

async def process_audio_chunk(session_id: str, message: dict):
    """
    Processa um chunk de áudio recebido via WebSocket do frontend
    ENVIA IMEDIATAMENTE para o microserviço de IA para processamento em tempo real
    """
    try:
        chunk_data = message.get("chunk_data")
        chunk_index = message.get("chunk_index", 0)
        sample_rate = message.get("sample_rate", 44100)
        channels = message.get("channels", 1)
        bit_depth = message.get("bit_depth", 16)
        
        if not chunk_data:
            await manager.send_message(session_id, {
                "type": "error",
                "message": "Dados do chunk não fornecidos"
            })
            return
        
        # Decodifica o chunk de áudio (Base64)
        try:
            audio_bytes = base64.b64decode(chunk_data)
        except Exception as e:
            logger.error(f"Erro ao decodificar chunk {chunk_index} da sessão {session_id}: {e}")
            await manager.send_message(session_id, {
                "type": "error",
                "message": f"Erro ao decodificar chunk: {str(e)}"
            })
            return
        
        # Adiciona o chunk ao buffer com mapeamento
        manager.add_audio_chunk(session_id, audio_bytes, chunk_index)
        
        # Atualiza MongoDB
        streaming_sessions_collection.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "chunks_received": manager.get_session_data(session_id)['chunks_received'],
                    "total_bytes": manager.get_session_data(session_id)['total_bytes'],
                    "last_activity": time.time()
                }
            }
        )
        
        # 🚀 NOVO: Envia chunk IMEDIATAMENTE para o microserviço de IA
        user_id = manager.get_session_data(session_id)['user_id']
        asyncio.create_task(send_chunk_to_ai_service(session_id, user_id, audio_bytes, chunk_index))
        
        # Envia confirmação
        await manager.send_message(session_id, {
            "type": "chunk_received",
            "chunk_index": chunk_index,
            "chunks_received": manager.get_session_data(session_id)['chunks_received'],
            "total_bytes": manager.get_session_data(session_id)['total_bytes'],
            "timestamp": time.time()
        })
        
        logger.debug(f"Chunk {chunk_index} processado e enviado para IA em tempo real para sessão {session_id}")
        
    except Exception as e:
        logger.error(f"Erro ao processar chunk da sessão {session_id}: {e}")
        await manager.send_message(session_id, {
            "type": "error",
            "message": f"Erro interno: {str(e)}"
        })

async def finalize_streaming_session(session_id: str, user_id: str):
    """
    Finaliza uma sessão de streaming e processa o áudio completo
    """
    try:
        audio_buffer = manager.get_audio_buffer(session_id)
        if not audio_buffer:
            await manager.send_message(session_id, {
                "type": "error",
                "message": "Nenhum chunk de áudio recebido"
            })
            return
        
        # Combina todos os chunks
        all_audio_data = b''.join(audio_buffer)
        
        # Atualiza status para processando
        await manager.send_message(session_id, {
            "type": "streaming_completed",
            "session_id": session_id,
            "message": "Streaming finalizado, iniciando processamento...",
            "total_chunks": len(audio_buffer),
            "total_bytes": len(all_audio_data),
            "timestamp": time.time()
        })
        
        # Processa o áudio em background
        asyncio.create_task(process_audio_in_background(session_id, user_id, all_audio_data))
        
        # Limpa o buffer
        manager.clear_audio_buffer(session_id)
        
        logger.info(f"Sessão de streaming {session_id} finalizada e enviada para processamento")
        
    except Exception as e:
        logger.error(f"Erro ao finalizar sessão {session_id}: {e}")
        await manager.send_message(session_id, {
            "type": "error",
            "message": f"Erro ao finalizar streaming: {str(e)}"
        })

@router.post("/start-streaming", response_model=StreamingResponse)
async def start_streaming_session(
    current_user: dict = Depends(get_current_user)
):
    """
    Inicia uma nova sessão de streaming de áudio.
    Retorna um session_id único para usar no WebSocket.
    """
    try:
        session_id = str(uuid.uuid4())
        user_id = current_user.get("sub")
        
        # Inicializa a sessão no MongoDB
        streaming_sessions_collection.insert_one({
            "session_id": session_id,
            "user_id": user_id,
            "status": "created",
            "started_at": time.time(),
            "chunks_received": 0,
            "total_bytes": 0,
            "created_at": time.time(),
            "last_activity": time.time()
        })
        
        logger.info(f"Nova sessão de streaming criada: {session_id} para usuário: {user_id}")
        
        return StreamingResponse(
            session_id=session_id,
            status="created",
            message="Sessão de streaming criada com sucesso",
            chunks_received=0
        )
        
    except Exception as e:
        logger.error(f"Erro ao criar sessão de streaming: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )

@router.get("/streaming-status/{session_id}", response_model=StreamingSession)
async def get_streaming_status(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Obtém o status atual de uma sessão de streaming
    """
    try:
        user_id = current_user.get("sub")
        session_data = streaming_sessions_collection.find_one({
            "session_id": session_id,
            "user_id": user_id
        })
        
        if not session_data:
            raise HTTPException(
                status_code=404,
                detail="Sessão de streaming não encontrada"
            )
        
        return StreamingSession(
            session_id=session_data["session_id"],
            user_id=session_data["user_id"],
            status=session_data["status"],
            started_at=session_data["started_at"],
            chunks_received=session_data.get("chunks_received", 0),
            total_bytes=session_data.get("total_bytes", 0),
            estimated_duration=session_data.get("estimated_duration"),
            created_at=session_data["created_at"],
            last_activity=session_data["last_activity"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao obter status da sessão {session_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )

@router.get("/active-sessions", response_model=List[StreamingSession])
async def list_active_sessions(current_user: dict = Depends(get_current_user)):
    """
    Lista todas as sessões de streaming ativas do usuário atual
    """
    try:
        user_id = current_user.get("sub")
        active_sessions = streaming_sessions_collection.find({
            "user_id": user_id,
            "status": {"$in": ["created", "connected", "streaming", "processing", "processed"]}
        }).sort("started_at", -1)
        
        sessions = []
        for session in active_sessions:
            sessions.append(StreamingSession(
                session_id=session["session_id"],
                user_id=session["user_id"],
                status=session["status"],
                started_at=session["started_at"],
                chunks_received=session.get("chunks_received", 0),
                total_bytes=session.get("total_bytes", 0),
                estimated_duration=session.get("estimated_duration"),
                created_at=session["created_at"],
                last_activity=session["last_activity"]
            ))
        
        return sessions
        
    except Exception as e:
        logger.error(f"Erro ao listar sessões ativas: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )

@router.delete("/cancel-streaming/{session_id}")
async def cancel_streaming_session(
    session_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Cancela uma sessão de streaming ativa
    """
    try:
        user_id = current_user.get("sub")
        
        # Verifica se a sessão pertence ao usuário
        session_data = streaming_sessions_collection.find_one({
            "session_id": session_id,
            "user_id": user_id
        })
        
        if not session_data:
            raise HTTPException(
                status_code=404,
                detail="Sessão de streaming não encontrada"
            )
        
        # Atualiza status no MongoDB
        result = streaming_sessions_collection.update_one(
            {"session_id": session_id, "user_id": user_id},
            {
                "$set": {
                    "status": "cancelled",
                    "cancelled_at": time.time()
                }
            }
        )
        
        # Limpa dados temporários
        manager.clear_audio_buffer(session_id)
        
        # Desconecta WebSocket se ativo
        if session_id in manager.active_connections:
            await manager.send_message(session_id, {
                "type": "streaming_cancelled",
                "session_id": session_id,
                "timestamp": time.time()
            })
            manager.disconnect(session_id)
        
        logger.info(f"Sessão de streaming {session_id} cancelada pelo usuário {user_id}")
        
        return {"message": "Sessão de streaming cancelada com sucesso"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao cancelar sessão {session_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )

@router.get("/user-audios")
async def get_user_audios(current_user: dict = Depends(get_current_user)):
    """
    Lista todos os áudios processados do usuário atual
    """
    try:
        user_id = current_user.get("sub")
        
        user_audios = audios_collection.find({
            "user_id": user_id
        }).sort("created_at", -1)
        
        audios = []
        for audio in user_audios:
            audios.append({
                "session_id": audio.get("session_id"),
                "filename": audio.get("filename"),
                "file_path": audio.get("file_path"),
                "processed_audio_path": audio.get("processed_audio_path"),
                "file_size": audio.get("file_size"),
                "status": audio.get("status"),
                "created_at": audio.get("created_at"),
                "processing_completed_at": audio.get("processing_completed_at"),
                "chunks_count": audio.get("chunks_count"),
                "metadata": audio.get("metadata", {})
            })
        
        return {
            "status": "success",
            "message": f"Áudios encontrados: {len(audios)}",
            "data": audios
        }
        
    except Exception as e:
        logger.error(f"Erro ao listar áudios do usuário: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )

@router.post("/webhook/processed-audio")
async def receive_processed_audio_webhook(processed_chunk: ProcessedAudioChunk):
    """
    Webhook para receber chunks de áudio processados do microserviço de IA
    ENVIA ORDENADAMENTE para o frontend via WebSocket (STREAMING EM TEMPO REAL)
    """
    try:
        session_id = processed_chunk.session_id
        user_id = processed_chunk.user_id
        chunk_data = base64.b64decode(processed_chunk.chunk_data)
        
        # Adiciona o chunk processado ao mapeamento com ordenação
        manager.add_processed_chunk(session_id, chunk_data, processed_chunk.chunk_index)
        
        # 🔄 SISTEMA DE ORDENAÇÃO: Envia chunks na ordem correta
        await send_ordered_chunks_to_frontend(session_id)
        
        logger.info(f"Chunk processado {processed_chunk.chunk_index} adicionado ao buffer ordenado (sessão {session_id})")
        
        return {"status": "success", "message": "Chunk processado adicionado ao buffer ordenado"}
        
    except Exception as e:
        logger.error(f"Erro ao processar webhook de áudio processado: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno: {str(e)}"
        )

async def send_ordered_chunks_to_frontend(session_id: str):
    """
    Envia chunks processados para o frontend na ordem correta
    """
    try:
        # Verifica se há chunks processados para enviar
        next_chunk = manager.get_next_ordered_chunk(session_id)
        if not next_chunk:
            return
        
        # Envia o próximo chunk na sequência
        await manager.send_message(session_id, {
            "type": "processed_chunk",
            "session_id": session_id,
            "chunk_data": base64.b64encode(next_chunk['data']).decode('utf-8'),
            "chunk_index": next_chunk['index'],
            "timestamp": next_chunk['timestamp']
        })
        
        # Remove o chunk enviado do buffer
        manager.remove_processed_chunk(session_id, next_chunk['index'])
        
        logger.info(f"Chunk {next_chunk['index']} enviado ORDENADAMENTE para frontend (sessão {session_id})")
        
        # Verifica se há mais chunks para enviar
        await send_ordered_chunks_to_frontend(session_id)
        
    except Exception as e:
        logger.error(f"Erro ao enviar chunks ordenados para sessão {session_id}: {e}")
