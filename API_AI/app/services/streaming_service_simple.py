"""
Serviço de streaming de áudio em tempo real - Versão Simplificada
"""

import asyncio
import json
import logging
import time
import uuid
import tempfile
import base64
import io
from typing import Dict, List, Optional, Any

# Importa o serviço de áudio principal para usar o denoising
from app.services.audio_service import AudioService

logger = logging.getLogger(__name__)

class AudioStreamingService:
    """
    Serviço para processamento de streaming de áudio em tempo real
    """
    
    def __init__(self):
        self.active_sessions: Dict[str, Dict[str, Any]] = {}
        self.chunk_buffer: Dict[str, List[bytes]] = {}
        
        # Inicializa o serviço de áudio para usar denoising
        self.audio_service = AudioService()
        
    async def process_audio_chunk(
        self, 
        session_id: str, 
        chunk_id: str, 
        audio_data: bytes, 
        is_final: bool = False
    ) -> Dict[str, Any]:
        """
        Processa um chunk de áudio em tempo real (versão simplificada)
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
            
            # Valida se é um chunk WAV válido
            is_wav = audio_data.startswith(b'RIFF') if audio_data else False
            
            # Adiciona o chunk ao buffer
            self.chunk_buffer[session_id].append(audio_data)
            self.active_sessions[session_id]['chunks_received'] += 1
            
            wav_status = "✅ WAV" if is_wav else "⚠️ NÃO-WAV"
            logger.info(f"Sessão {session_id}: Chunk {chunk_id} recebido ({wav_status}, {len(audio_data)} bytes). Total no buffer: {len(self.chunk_buffer[session_id])}")
            
            # Processa cada chunk individualmente para tempo real
            if len(self.chunk_buffer[session_id]) >= 1 or is_final:
                processed_audio = await self._process_buffered_audio_simple(session_id)
                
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
    
    async def _process_buffered_audio_simple(self, session_id: str) -> Optional[bytes]:
        """
        Processa chunks WAV diretamente com denoising (sem conversões)
        """
        try:
            if session_id not in self.chunk_buffer or not self.chunk_buffer[session_id]:
                return None
            
            # Pega o chunk mais recente (já em formato WAV)
            wav_chunk = self.chunk_buffer[session_id].pop(0)  # FIFO - primeiro chunk da fila
            
            # Validação WAV
            is_valid_wav = wav_chunk.startswith(b'RIFF') and b'WAVE' in wav_chunk[:12]
            wav_info = "✅ WAV válido" if is_valid_wav else "⚠️ Formato inválido"
            
            logger.info(f"🎵 Processando sessão {session_id}: {len(wav_chunk)} bytes ({wav_info})")
            
            # Aplica denoising diretamente no WAV
            if self.audio_service.audio_denoiser:
                try:
                    # Aplica denoising no áudio WAV
                    denoised_audio = self.audio_service.audio_denoiser.denoise_audio(wav_chunk)
                    logger.info(f"✅ Denoising aplicado na sessão {session_id}: {len(denoised_audio)} bytes")
                    return denoised_audio
                except Exception as e:
                    logger.error(f"Erro no denoising da sessão {session_id}: {str(e)}")
                    # Fallback para áudio original se denoising falhar
                    logger.info(f"🔄 Retornando áudio original (sem denoising)")
                    return wav_chunk
            else:
                logger.warning("Modelo de denoising não disponível, retornando áudio WAV original")
                return wav_chunk
                
        except Exception as e:
            logger.error(f"Erro geral ao processar chunk WAV da sessão {session_id}: {str(e)}")
            return None
    
    def _apply_streaming_denoising(self, wav_chunk: bytes, session_id: str) -> Optional[bytes]:
        """
        Aplica denoising preservando o sample rate original do stream
        """
        try:
            import wave
            
            # Lê informações do WAV original
            wav_buffer = io.BytesIO(wav_chunk)
            with wave.open(wav_buffer, 'rb') as wav_file:
                original_sample_rate = wav_file.getframerate()
                original_channels = wav_file.getnchannels()
                original_sample_width = wav_file.getsampwidth()
                frames = wav_file.readframes(wav_file.getnframes())
            
            logger.info(f"WAV original - SR: {original_sample_rate}, Canais: {original_channels}, Largura: {original_sample_width}")
            
            # Se o sample rate for diferente do modelo (16000), faz conversão temporária
            if original_sample_rate != 16000:
                logger.info(f"Convertendo de {original_sample_rate}Hz para 16000Hz para denoising...")
                
                # Converte para 16kHz temporariamente
                temp_wav_16k = self._convert_sample_rate(wav_chunk, original_sample_rate, 16000)
                if not temp_wav_16k:
                    return None
                
                # Aplica denoising no áudio 16kHz
                denoised_16k = self.audio_service.audio_denoiser.denoise_audio(temp_wav_16k)
                
                # Converte de volta para o sample rate original
                logger.info(f"Convertendo de volta para {original_sample_rate}Hz...")
                denoised_original_rate = self._convert_sample_rate(denoised_16k, 16000, original_sample_rate)
                
                return denoised_original_rate
            else:
                # Sample rate já é 16kHz, aplica denoising diretamente
                return self.audio_service.audio_denoiser.denoise_audio(wav_chunk)
                
        except Exception as e:
            logger.error(f"Erro no denoising streaming: {str(e)}")
            return None
    
    def _convert_sample_rate(self, wav_bytes: bytes, from_sr: int, to_sr: int) -> Optional[bytes]:
        """
        Converte sample rate de um WAV preservando outros parâmetros
        """
        try:
            import torchaudio
            import torch
            
            # Carrega WAV
            wav_buffer = io.BytesIO(wav_bytes)
            audio_tensor, _ = torchaudio.load(wav_buffer)
            
            # Converte sample rate
            if from_sr != to_sr:
                resampler = torchaudio.transforms.Resample(from_sr, to_sr)
                audio_tensor = resampler(audio_tensor)
            
            # Salva como WAV
            output_buffer = io.BytesIO()
            torchaudio.save(output_buffer, audio_tensor, to_sr, format="wav")
            
            return output_buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Erro na conversão de sample rate {from_sr} -> {to_sr}: {str(e)}")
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

# Instância global do serviço
streaming_service = AudioStreamingService()
