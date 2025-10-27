"""
Serviço de streaming de áudio em tempo real - Versão Avançada com IA
"""

import asyncio
import json
import logging
import os
import time
import uuid
import tempfile
import io
from typing import Dict, List, Optional, Any
import numpy as np
import torch
import torchaudio

logger = logging.getLogger(__name__)

class AdvancedAudioStreamingService:
    """
    Serviço para processamento de streaming de áudio em tempo real com IA
    """
    
    def __init__(self):
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.chunk_buffer: Dict[str, List[bytes]] = {}
        self.denoiser_model = None
        self._load_denoiser_model()
        
    def _load_denoiser_model(self):
        """
        Carrega o modelo de denoising
        """
        try:
            model_path = "best_denoiser_model.pth"
            if os.path.exists(model_path):
                self.denoiser_model = torch.load(model_path, map_location='cpu')
                logger.info("✅ Modelo de denoising carregado com sucesso")
            else:
                logger.warning("⚠️ Modelo de denoising não encontrado, usando processamento básico")
        except Exception as e:
            logger.error(f"❌ Erro ao carregar modelo de denoising: {str(e)}")
    
    async def process_audio_chunk(
        self, 
        session_id: str, 
        chunk_id: str, 
        audio_data: bytes, 
        is_final: bool = False
    ) -> Dict[str, Any]:
        """
        Processa um chunk de áudio em tempo real com IA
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
            
            # Processa quando temos chunks suficientes ou é o final
            if is_final or len(self.chunk_buffer[session_id]) >= 2:  # Processa a cada 2 chunks
                processed_audio = await self._process_buffered_audio_with_ai(session_id)
                
                if processed_audio:
                    self.active_sessions[session_id]['chunks_processed'] += 1
                    
                    return {
                        'chunk_id': chunk_id,
                        'processed_audio_data': processed_audio,
                        'timestamp': time.time(),
                        'is_final': is_final,
                        'status': 'completed',
                        'message': 'Áudio processado com IA com sucesso'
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
    
    async def _process_buffered_audio_with_ai(self, session_id: str) -> Optional[bytes]:
        """
        Processa todos os chunks em buffer com IA
        """
        try:
            if session_id not in self.chunk_buffer or not self.chunk_buffer[session_id]:
                return None
            
            # Combina todos os chunks em um único buffer
            combined_audio = b''.join(self.chunk_buffer[session_id])
            
            # Limpa o buffer após processar
            self.chunk_buffer[session_id] = []
            
            # Converte para formato de áudio processável
            processed_audio = await self._apply_ai_denoising(combined_audio)
            
            if processed_audio:
                logger.info(f"Processamento com IA da sessão {session_id}: {len(processed_audio)} bytes")
                return processed_audio
            else:
                # Se falhar, retorna o áudio original
                logger.warning(f"Falha no processamento IA, retornando áudio original para sessão {session_id}")
                return combined_audio
                
        except Exception as e:
            logger.error(f"Erro geral ao processar buffer da sessão {session_id}: {str(e)}")
            return None
    
    async def _apply_ai_denoising(self, audio_data: bytes) -> Optional[bytes]:
        """
        Aplica denoising com IA no áudio
        """
        try:
            # Salva temporariamente o áudio
            temp_input_path = os.path.join(tempfile.gettempdir(), f"streaming_input_{uuid.uuid4().hex}.webm")
            with open(temp_input_path, 'wb') as f:
                f.write(audio_data)
            
            # Carrega o áudio diretamente com torchaudio
            audio_tensor, sample_rate = torchaudio.load(temp_input_path)
            
            # Remove arquivo temporário
            os.remove(temp_input_path)
            
            # Converte para WAV usando torchaudio
            wav_buffer = io.BytesIO()
            torchaudio.save(wav_buffer, audio_tensor, sample_rate, format="wav")
            wav_data = wav_buffer.getvalue()
            
            # Se temos modelo de IA, aplica denoising
            if self.denoiser_model:
                try:
                    # Converte para tensor
                    audio_tensor, sample_rate = torchaudio.load(io.BytesIO(wav_data))
                    
                    # Aplica o modelo de denoising
                    with torch.no_grad():
                        denoised_tensor = self.denoiser_model(audio_tensor)
                    
                    # Converte de volta para bytes
                    output_buffer = io.BytesIO()
                    torchaudio.save(output_buffer, denoised_tensor, sample_rate, format="wav")
                    processed_wav = output_buffer.getvalue()
                    
                    logger.info("✅ Denoising aplicado com sucesso")
                    return processed_wav
                    
                except Exception as e:
                    logger.error(f"Erro ao aplicar modelo de IA: {str(e)}")
                    return wav_data
            else:
                # Sem modelo, retorna áudio convertido para WAV
                return wav_data
                
        except Exception as e:
            logger.error(f"Erro no processamento de áudio: {str(e)}")
            return None
    
    def get_session_status(self, session_id: str) -> Dict[str, Any]:
        """
        Obtém o status de uma sessão de streaming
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
        """
        return {
            session_id: self.get_session_status(session_id)
            for session_id in self.active_sessions.keys()
        }
    
    def cleanup_old_sessions(self, max_age_seconds: int = 3600) -> int:
        """
        Limpa sessões antigas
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

# Instância global do serviço avançado
advanced_streaming_service = AdvancedAudioStreamingService()
