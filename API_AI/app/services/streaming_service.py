"""
Serviço de streaming de áudio em tempo real
"""

import asyncio
import json
import logging
import os
import time
import uuid
from typing import Dict, List, Optional, Any
import numpy as np
import soundfile as sf
import io
import base64
from app.services.audio_service import AudioService

logger = logging.getLogger(__name__)

class AudioStreamingService:
    """
    Serviço para processamento de streaming de áudio em tempo real
    """
    
    def __init__(self):
        self.audio_service = AudioService()
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.chunk_buffer: Dict[str, List[bytes]] = {}
        
    async def process_audio_chunk(
        self, 
        session_id: str, 
        chunk_id: str, 
        audio_data: bytes, 
        is_final: bool = False
    ) -> Dict[str, Any]:
        """
        Processa um chunk de áudio em tempo real
        
        Args:
            session_id: ID da sessão de streaming
            chunk_id: ID único do chunk
            audio_data: Dados de áudio em bytes
            is_final: Se é o último chunk da sessão
            
        Returns:
            Dict com informações do processamento
        """
        try:
            # Inicializa a sessão se não existir
            if session_id not in self.active_sessions:
                self.active_sessions[session_id] = {
                    'start_time': time.time(),
                    'chunks_received': 0,
                    'chunks_processed': 0,
                    'status': 'active'
                }
                self.chunk_buffer[session_id] = []
            
            # Adiciona o chunk ao buffer
            self.chunk_buffer[session_id].append(audio_data)
            self.active_sessions[session_id]['chunks_received'] += 1
            
            logger.info(f"Sessão {session_id}: Chunk {chunk_id} recebido. Total: {len(self.chunk_buffer[session_id])}")
            
            # Se é o chunk final ou temos chunks suficientes, processa
            if is_final or len(self.chunk_buffer[session_id]) >= 5:  # Processa a cada 5 chunks
                processed_audio = await self._process_buffered_audio(session_id)
                
                if processed_audio:
                    self.active_sessions[session_id]['chunks_processed'] += 1
                    
                    return {
                        'chunk_id': chunk_id,
                        'processed_audio_data': processed_audio,
                        'timestamp': time.time(),
                        'is_final': is_final,
                        'status': 'completed',
                        'message': 'Áudio processado com sucesso'
                    }
                else:
                    return {
                        'chunk_id': chunk_id,
                        'processed_audio_data': None,
                        'timestamp': time.time(),
                        'is_final': is_final,
                        'status': 'error',
                        'message': 'Erro no processamento do áudio'
                    }
            else:
                # Chunk recebido mas ainda não processado
                return {
                    'chunk_id': chunk_id,
                    'processed_audio_data': None,
                    'timestamp': time.time(),
                    'is_final': is_final,
                    'status': 'processing',
                    'message': 'Chunk recebido, aguardando processamento'
                }
                
        except Exception as e:
            logger.error(f"Erro ao processar chunk {chunk_id} da sessão {session_id}: {str(e)}")
            return {
                'chunk_id': chunk_id,
                'processed_audio_data': None,
                'timestamp': time.time(),
                'is_final': is_final,
                'status': 'error',
                'message': f'Erro no processamento: {str(e)}'
            }
    
    async def _process_buffered_audio(self, session_id: str) -> Optional[bytes]:
        """
        Processa todos os chunks em buffer para uma sessão
        
        Args:
            session_id: ID da sessão
            
        Returns:
            Dados de áudio processados em bytes ou None se houver erro
        """
        try:
            if session_id not in self.chunk_buffer or not self.chunk_buffer[session_id]:
                return None
            
            # Combina todos os chunks em um único buffer
            combined_audio = b''.join(self.chunk_buffer[session_id])
            
            # Limpa o buffer após processar
            self.chunk_buffer[session_id] = []
            
            # Converte os dados para um formato processável
            # Assumindo que os dados vêm como WebM/Opus
            try:
                # Salva temporariamente os dados para processamento
                import tempfile
                temp_input_path = os.path.join(tempfile.gettempdir(), f"streaming_input_{session_id}_{uuid.uuid4().hex}.webm")
                with open(temp_input_path, 'wb') as f:
                    f.write(combined_audio)
                
                # Salva o áudio temporário e processa usando o AudioService existente
                session_id_temp = f"streaming_{session_id}_{uuid.uuid4().hex[:8]}"
                
                # Salva o áudio usando o método do AudioService
                saved_path = self.audio_service.save_final_audio(
                    combined_audio,
                    session_id_temp,
                    filename=f"streaming_audio_{session_id}.webm"
                )
                
                # Processa a sessão
                processing_result = self.audio_service.process_session(session_id_temp)
                
                if processing_result['status'] == 'success':
                    # Lê o arquivo processado
                    with open(processing_result['output_path'], 'rb') as f:
                        processed_data = f.read()
                    
                    # Limpa arquivos temporários
                    import os
                    try:
                        os.remove(temp_input_path)
                        os.remove(processing_result['output_path'])
                    except:
                        pass
                    
                    return processed_data
                else:
                    logger.error(f"Erro no processamento da sessão {session_id}: {processing_result.get('message', 'Erro desconhecido')}")
                    return None
                    
            except Exception as e:
                logger.error(f"Erro ao processar áudio da sessão {session_id}: {str(e)}")
                return None
                
        except Exception as e:
            logger.error(f"Erro geral ao processar buffer da sessão {session_id}: {str(e)}")
            return None
    
    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """
        Obtém o status de uma sessão de streaming
        
        Args:
            session_id: ID da sessão
            
        Returns:
            Dict com informações da sessão
        """
        if session_id not in self.active_sessions:
            return {
                'session_id': session_id,
                'status': 'not_found',
                'message': 'Sessão não encontrada'
            }
        
        session = self.active_sessions[session_id]
        return {
            'session_id': session_id,
            'status': session['status'],
            'chunks_received': session['chunks_received'],
            'chunks_processed': session['chunks_processed'],
            'duration': time.time() - session['start_time'],
            'buffer_size': len(self.chunk_buffer.get(session_id, []))
        }
    
    def cleanup_session(self, session_id: str) -> bool:
        """
        Limpa uma sessão de streaming
        
        Args:
            session_id: ID da sessão
            
        Returns:
            True se a sessão foi limpa com sucesso
        """
        try:
            if session_id in self.active_sessions:
                del self.active_sessions[session_id]
            
            if session_id in self.chunk_buffer:
                del self.chunk_buffer[session_id]
            
            logger.info(f"Sessão {session_id} limpa com sucesso")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao limpar sessão {session_id}: {str(e)}")
            return False
    
    def get_all_sessions(self) -> Dict[str, Dict[str, Any]]:
        """
        Obtém informações de todas as sessões ativas
        
        Returns:
            Dict com todas as sessões ativas
        """
        return {
            session_id: self.get_session_status(session_id)
            for session_id in self.active_sessions.keys()
        }
    
    def cleanup_old_sessions(self, max_age_seconds: int = 3600) -> int:
        """
        Limpa sessões antigas
        
        Args:
            max_age_seconds: Idade máxima em segundos
            
        Returns:
            Número de sessões limpas
        """
        current_time = time.time()
        sessions_to_cleanup = []
        
        for session_id, session_data in self.active_sessions.items():
            if current_time - session_data['start_time'] > max_age_seconds:
                sessions_to_cleanup.append(session_id)
        
        for session_id in sessions_to_cleanup:
            self.cleanup_session(session_id)
        
        logger.info(f"Limpeza de sessões: {len(sessions_to_cleanup)} sessões removidas")
        return len(sessions_to_cleanup)

# Instância global do serviço
streaming_service = AudioStreamingService()
