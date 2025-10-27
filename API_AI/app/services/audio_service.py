"""
Serviço de processamento de áudio
"""

import os
import subprocess
import logging
import shutil
import uuid
from typing import Dict, Any, Optional
from app.models.audio_model import AudioDenoiser
from app.core.config import settings

# Importa bibliotecas para conversão de áudio
try:
    import torch
    import torchaudio
    TORCHAUDIO_AVAILABLE = True
except ImportError:
    TORCHAUDIO_AVAILABLE = False
    logging.warning("torchaudio não está disponível.")

# Importa bibliotecas para transcrição de áudio
SPEECH_RECOGNITION_AVAILABLE = False
speech_recognition = None

try:
    import speech_recognition as sr
    speech_recognition = sr
    SPEECH_RECOGNITION_AVAILABLE = True
    logging.info("SpeechRecognition carregado com sucesso")
except ImportError:
    SPEECH_RECOGNITION_AVAILABLE = False
    logging.warning("SpeechRecognition não está disponível.")

logger = logging.getLogger(__name__)


class AudioService:
    """Serviço responsável pelo processamento de áudio"""
    
    def __init__(self):
        self.upload_folder = settings.UPLOAD_FOLDER
        self.temp_wav_folder = settings.TEMP_WAV_FOLDER
        self.processed_output_folder = settings.PROCESSED_FOLDER

        # Cria diretórios se não existirem
        self._create_directories()

        # Cache de sessões
        self.session_data = {}
        
        # Inicializa o modelo de denoising
        self.audio_denoiser = AudioDenoiser()
        self._load_model()

    def _create_directories(self):
        """Cria os diretórios necessários"""
        directories = [
            self.upload_folder,
            self.temp_wav_folder,
            self.processed_output_folder
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)

    def _load_model(self):
        """Carrega o modelo de denoising"""
        try:
            self.audio_denoiser.load_model()
            logger.info("Modelo de denoising carregado com sucesso")
        except Exception as e:
            logger.error(f"Erro ao carregar modelo de denoising: {e}")
            self.audio_denoiser = None

    def _check_ffmpeg(self) -> bool:
        """
        Verifica se o FFmpeg está disponível
        
        Returns:
            bool: True se FFmpeg estiver disponível
        """
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    def _convert_audio_with_torchaudio(self, input_path: str, output_path: str) -> bool:
        """
        Converte áudio usando torchaudio (como no microsserviço original)
        
        Args:
            input_path: Caminho do arquivo de entrada
            output_path: Caminho do arquivo de saída
            
        Returns:
            bool: True se a conversão foi bem-sucedida
        """
        if not TORCHAUDIO_AVAILABLE:
            return False
            
        try:
            # Carrega o áudio usando torchaudio
            audio_tensor, sample_rate = torchaudio.load(input_path)
            
            # Converte para mono se necessário
            if audio_tensor.shape[0] > 1:
                audio_tensor = torch.mean(audio_tensor, dim=0, keepdim=True)
            
            # Redimensiona para 44.1 kHz se necessário
            if sample_rate != 44100:
                resampler = torchaudio.transforms.Resample(sample_rate, 44100)
                audio_tensor = resampler(audio_tensor)
            
            # Salva como WAV
            torchaudio.save(output_path, audio_tensor, 44100)
            
            logger.info(f"Áudio convertido com torchaudio: {input_path} -> {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Erro na conversão com torchaudio: {e}")
            return False



    def _convert_audio_with_ffmpeg(self, input_path: str, output_path: str) -> bool:
        """
        Converte áudio usando FFmpeg
        
        Args:
            input_path: Caminho do arquivo de entrada
            output_path: Caminho do arquivo de saída
            
        Returns:
            bool: True se a conversão foi bem-sucedida
        """
        try:
            command = [
                'ffmpeg',
                '-i', input_path,
                '-acodec', 'pcm_s16le',  # PCM signed 16-bit little-endian
                '-ar', '44100',          # 44.1 kHz sample rate
                '-ac', '1',              # Mono audio
                '-y',                    # Sobrescrever arquivo se existir
                output_path
            ]
            subprocess.run(command, check=True, capture_output=True)
            
            logger.info(f"Áudio convertido com FFmpeg: {input_path} -> {output_path}")
            return True
            
        except subprocess.CalledProcessError as e:
            logger.error(f"Erro na conversão com FFmpeg: {e}")
            return False

    def save_final_audio(self, audio_data: bytes, session_id: str, filename: str = "audio.m4a") -> str:
        """
        Salva o áudio final (M4A) na pasta de uploads
        
        Args:
            audio_data: Dados do áudio em bytes
            session_id: ID da sessão
            filename: Nome do arquivo
            
        Returns:
            Caminho do arquivo salvo
        """
        session_upload_dir = os.path.join(self.upload_folder, session_id)
        os.makedirs(session_upload_dir, exist_ok=True)
        
        # Garante que o filename tenha extensão .m4a
        if not filename.lower().endswith('.m4a'):
            filename = f"{os.path.splitext(filename)[0]}.m4a"

        m4a_path = os.path.join(session_upload_dir, filename)
        
        try:
            with open(m4a_path, 'wb') as f:
                f.write(audio_data)
            
            # Armazena informações da sessão
            self.session_data[session_id] = {
                'final_m4a_path': m4a_path, 
                'status': 'uploaded'
            }
            
            logger.info(f"Áudio M4A salvo para sessão {session_id} em: {m4a_path}")
            return m4a_path
            
        except Exception as e:
            logger.error(f"Erro ao salvar áudio M4A para sessão {session_id}: {e}")
            raise

    def convert_to_wav(self, input_path: str) -> str:
        """
        Converte um arquivo de áudio para WAV
        
        Args:
            input_path: Caminho do arquivo de entrada
            
        Returns:
            str: Caminho do arquivo WAV convertido
            
        Raises:
            Exception: Se a conversão falhar
        """
        # Se já é WAV, retorna o mesmo arquivo
        if input_path.lower().endswith('.wav'):
            logger.info(f"Arquivo já é WAV: {input_path}")
            return input_path
        
        # Gera nome do arquivo WAV de saída
        base_name = os.path.splitext(os.path.basename(input_path))[0]
        wav_filename = f"converted_{base_name}.wav"
        wav_path = os.path.join(self.temp_wav_folder, wav_filename)
        
        logger.info(f"Convertendo {input_path} para {wav_path}")
        
        # Tenta converter usando torchaudio primeiro
        conversion_success = False
        
        if TORCHAUDIO_AVAILABLE:
            logger.info("Tentando conversão com torchaudio...")
            conversion_success = self._convert_audio_with_torchaudio(input_path, wav_path)
        
        if not conversion_success and self._check_ffmpeg():
            logger.info("Tentando conversão com FFmpeg...")
            conversion_success = self._convert_audio_with_ffmpeg(input_path, wav_path)
        
        if not conversion_success:
            raise Exception("Falha na conversão de áudio. Torchaudio ou FFmpeg necessários.")
        
        logger.info(f"Conversão bem-sucedida: {wav_path}")
        return wav_path

    def process_session(self, session_id: str) -> Dict[str, Any]:
        """
        Processa uma sessão de áudio (converte M4A para WAV e aplica denoising)
        
        Args:
            session_id: ID da sessão
            
        Returns:
            Resultado do processamento
        """
        if session_id not in self.session_data or 'final_m4a_path' not in self.session_data[session_id]:
            logger.error(f"Nenhum áudio M4A encontrado para processar sessão {session_id}")
            return {
                "status": "error", 
                "message": "Nenhum áudio M4A encontrado para esta sessão"
            }

        m4a_path = self.session_data[session_id]['final_m4a_path']
        
        # Define caminho do arquivo WAV temporário
        wav_filename = f"converted_{session_id}.wav"
        wav_path = os.path.join(self.temp_wav_folder, wav_filename)

        try:
            # Tenta converter usando torchaudio primeiro (como no microsserviço original)
            conversion_success = False
            
            if TORCHAUDIO_AVAILABLE:
                logger.info(f"Torchaudio disponível. Convertendo áudio da sessão {session_id}...")
                conversion_success = self._convert_audio_with_torchaudio(m4a_path, wav_path)
            
            if not conversion_success and self._check_ffmpeg():
                logger.info(f"FFmpeg disponível. Convertendo áudio da sessão {session_id}...")
                conversion_success = self._convert_audio_with_ffmpeg(m4a_path, wav_path)
            
            if not conversion_success:
                return {
                    "status": "error",
                    "message": "Falha na conversão de áudio. Torchaudio ou FFmpeg necessários."
                }
            
            logger.info(f"Áudio da sessão {session_id} convertido para WAV em: {wav_path}")
            
            # Aplica denoising se o modelo estiver disponível
            if self.audio_denoiser is not None:
                try:
                    # Lê o arquivo WAV
                    with open(wav_path, 'rb') as f:
                        wav_bytes = f.read()
                    
                    # Aplica denoising
                    denoised_bytes = self.audio_denoiser.denoise_audio(wav_bytes)
                    
                    # Salva o áudio denoised
                    denoised_filename = f"denoised_{session_id}.wav"
                    denoised_path = os.path.join(self.processed_output_folder, denoised_filename)
                    
                    with open(denoised_path, 'wb') as f:
                        f.write(denoised_bytes)
                    
                    # Atualiza dados da sessão
                    self.session_data[session_id].update({
                        'processed_wav_path': wav_path,
                        'denoised_path': denoised_path,
                        'status': 'processed'
                    })
                    
                    logger.info(f"Áudio da sessão {session_id} denoised e salvo em: {denoised_path}")
                    return {
                        "status": "success", 
                        "output_path": denoised_path,
                        "temp_wav_path": wav_path,
                        "denoised": True
                    }
                    
                except Exception as denoise_error:
                    logger.error(f"Erro ao aplicar denoising para sessão {session_id}: {denoise_error}")
                    # Continua sem denoising se houver erro
                    self.session_data[session_id].update({
                        'processed_wav_path': wav_path,
                        'status': 'processed_no_denoise'
                    })
                    return {
                        "status": "success", 
                        "output_path": wav_path,
                        "denoised": False,
                        "denoise_error": str(denoise_error)
                    }
            else:
                # Sem modelo de denoising, apenas converte
                self.session_data[session_id].update({
                    'processed_wav_path': wav_path,
                    'status': 'processed_no_denoise'
                })
                return {
                    "status": "success", 
                    "output_path": wav_path,
                    "denoised": False
                }
                
        except subprocess.CalledProcessError as e:
            logger.error(f"Erro de conversão FFmpeg para sessão {session_id}: {e.stderr.decode()}")
            return {
                "status": "error", 
                "message": f"Falha na conversão FFmpeg: {e.stderr.decode()}"
            }
        except Exception as e:
            logger.error(f"Erro inesperado durante processamento da sessão {session_id}: {e}")
            return {
                "status": "error", 
                "message": f"Erro interno de processamento: {e}"
            }

    def cleanup_session(self, session_id: str, cleanup_m4a: bool = False, cleanup_temp_wav: bool = False):
        """
        Limpa arquivos temporários de uma sessão
        
        Args:
            session_id: ID da sessão
            cleanup_m4a: Se deve limpar arquivos M4A
            cleanup_temp_wav: Se deve limpar arquivos WAV temporários
        """
        # Limpa diretório M4A de upload
        if cleanup_m4a:
            m4a_dir = os.path.join(self.upload_folder, session_id)
            if os.path.exists(m4a_dir):
                try:
                    shutil.rmtree(m4a_dir)
                    logger.info(f"Diretório M4A limpo para sessão {session_id}: {m4a_dir}")
                except OSError as e:
                    logger.warning(f"Não foi possível remover diretório M4A {m4a_dir}: {e}")

        # Limpa arquivo WAV temporário
        if cleanup_temp_wav:
            temp_wav_file = self.session_data.get(session_id, {}).get('processed_wav_path')
            if not temp_wav_file:
                # Fallback: constrói caminho se não estiver nos dados da sessão
                temp_wav_file = os.path.join(self.temp_wav_folder, f"converted_{session_id}.wav")

            if os.path.exists(temp_wav_file):
                try:
                    os.remove(temp_wav_file)
                    logger.info(f"Arquivo WAV temporário limpo para sessão {session_id}: {temp_wav_file}")
                except OSError as e:
                    logger.warning(f"Não foi possível remover arquivo WAV temporário {temp_wav_file}: {e}")

    def remove_session_data(self, session_id: str):
        """
        Remove dados de sessão do cache em memória
        
        Args:
            session_id: ID da sessão
        """
        if session_id in self.session_data:
            del self.session_data[session_id]
            logger.info(f"Dados da sessão {session_id} removidos do cache")
        else:
            logger.debug(f"Nenhum dado encontrado para sessão {session_id}")

    def get_model_status(self) -> Dict[str, bool]:
        """
        Retorna o status do modelo de denoising
        
        Returns:
            Status do modelo
        """
        return {
            "model_loaded": self.audio_denoiser is not None,
            "model_available": self.audio_denoiser is not None and self.audio_denoiser.model is not None
        }

    def get_audio_converters_status(self) -> Dict[str, bool]:
        """
        Retorna o status dos conversores de áudio disponíveis
        
        Returns:
            Status dos conversores
        """
        return {
            "torchaudio_available": TORCHAUDIO_AVAILABLE,
            "ffmpeg_available": self._check_ffmpeg(),
            "pydub_available": PYDUB_AVAILABLE,
            "conversion_available": TORCHAUDIO_AVAILABLE or self._check_ffmpeg() or PYDUB_AVAILABLE
        }

    def save_processed_audio_from_external(self, audio_data: bytes, filename: str) -> str:
        """
        Salva um arquivo de áudio processado recebido externamente
        
        Args:
            audio_data: Dados do áudio
            filename: Nome do arquivo
            
        Returns:
            Caminho do arquivo salvo
        """
        os.makedirs(self.processed_output_folder, exist_ok=True)
        
        save_path = os.path.join(self.processed_output_folder, filename)
        try:
            with open(save_path, 'wb') as f:
                f.write(audio_data)
            logger.info(f"Áudio processado externamente salvo em: {save_path}")
            return save_path
        except Exception as e:
            logger.error(f"Erro ao salvar áudio processado externamente em {save_path}: {e}")
            raise

    def transcribe_audio(self, audio_path: str, language: str = "pt-BR") -> Dict[str, Any]:
        """
        Transcreve um arquivo de áudio usando Google Speech Recognition
        
        Args:
            audio_path: Caminho para o arquivo de áudio WAV
            language: Idioma para reconhecimento (padrão: pt-BR)
            
        Returns:
            Dict com resultado da transcrição
        """
        if not SPEECH_RECOGNITION_AVAILABLE:
            return {
                "status": "error",
                "message": "SpeechRecognition não disponível",
                "transcription": None
            }
        
        try:
            logger.info(f"Iniciando transcrição de: {audio_path}")
            
            # Inicializa o recognizer
            recognizer = speech_recognition.Recognizer()
            
            # Carrega o arquivo de áudio
            with speech_recognition.AudioFile(audio_path) as source:
                logger.info("Carregando arquivo de áudio para transcrição...")
                
                # Ajusta para ruído ambiente (opcional)
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                # Carrega o áudio
                audio_data = recognizer.record(source)
                logger.info(f"Áudio carregado, duração aproximada: {len(audio_data.frame_data)} bytes")
            
            # Realiza a transcrição usando Google Speech Recognition
            logger.info(f"Iniciando transcrição com Google Speech API (idioma: {language})...")
            
            try:
                # Transcrição com Google Speech Recognition (gratuita)
                transcription = recognizer.recognize_google(audio_data, language=language)
                
                logger.info(f"Transcrição concluída com sucesso. Texto: {transcription[:100]}...")
                
                return {
                    "status": "success",
                    "message": "Transcrição realizada com sucesso",
                    "transcription": transcription,
                    "language": language,
                    "confidence": None,  # Google API gratuita não retorna confiança
                    "audio_duration": None,  # Podemos calcular se necessário
                    "service": "Google Speech Recognition (Free)"
                }
                
            except speech_recognition.UnknownValueError:
                logger.warning("Google Speech Recognition não conseguiu entender o áudio")
                return {
                    "status": "no_speech",
                    "message": "Não foi possível reconhecer fala no áudio",
                    "transcription": None,
                    "language": language,
                    "service": "Google Speech Recognition (Free)"
                }
                
            except speech_recognition.RequestError as e:
                logger.error(f"Erro na requisição para Google Speech Recognition: {e}")
                return {
                    "status": "api_error",
                    "message": f"Erro na API do Google Speech Recognition: {str(e)}",
                    "transcription": None,
                    "language": language,
                    "service": "Google Speech Recognition (Free)"
                }
                
        except Exception as e:
            logger.error(f"Erro durante transcrição de {audio_path}: {e}")
            return {
                "status": "error",
                "message": f"Erro interno na transcrição: {str(e)}",
                "transcription": None,
                "language": language
            }

    def process_audio_with_transcription(self, upload_id: str, audio_data: bytes, filename: str, language: str = "pt-BR") -> Dict[str, Any]:
        """
        Processa áudio e gera transcrição
        
        Args:
            upload_id: ID único do upload
            audio_data: Dados binários do áudio
            filename: Nome do arquivo original
            language: Idioma para transcrição
            
        Returns:
            Dict com informações do processamento e transcrição
        """
        logger.info(f"process_audio_with_transcription iniciado para {filename}")
        try:
            # Salva o áudio original
            logger.info("Salvando áudio original...")
            original_path = self.save_final_audio(audio_data, upload_id, filename)
            logger.info(f"Áudio salvo em: {original_path}")
            
            # Converte para WAV se necessário
            logger.info("Convertendo para WAV...")
            wav_path = self.convert_to_wav(original_path)
            logger.info(f"WAV criado em: {wav_path}")
            
            # Realiza a transcrição
            logger.info(f"Iniciando transcrição em {language}...")
            transcription_result = self.transcribe_audio(wav_path, language)
            
            # Calcula duração do áudio se possível
            audio_duration = None
            try:
                import librosa
                audio_duration = librosa.get_duration(path=wav_path)
                logger.info(f"Duração do áudio: {audio_duration:.2f}s")
            except Exception:
                logger.warning("Não foi possível calcular duração do áudio")
            
            return {
                "status": "success",
                "message": "Transcrição realizada com sucesso",
                "original_audio_path": original_path,
                "wav_path": wav_path,
                "transcription_result": transcription_result,
                "audio_duration": audio_duration,
                "file_info": {
                    "original_filename": filename,
                    "upload_id": upload_id,
                    "language": language
                }
            }
            
        except Exception as e:
            logger.error(f"Erro no processamento com transcrição para upload {upload_id}: {e}")
            return {
                "status": "error",
                "message": f"Erro no processamento: {str(e)}",
                "transcription_result": {
                    "status": "error",
                    "message": str(e),
                    "transcription": None
                }
            }

    def get_transcription_service_status(self) -> Dict[str, bool]:
        """
        Retorna o status do serviço de transcrição
        
        Returns:
            Status do serviço de transcrição
        """
        return {
            "speech_recognition_available": SPEECH_RECOGNITION_AVAILABLE,
            "google_api_available": SPEECH_RECOGNITION_AVAILABLE,  # Assume que Google está disponível se a lib estiver
            "transcription_available": SPEECH_RECOGNITION_AVAILABLE
        }
