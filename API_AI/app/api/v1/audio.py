"""
Rotas de áudio da API v1
"""

import os
import uuid
import time
import logging
from fastapi import APIRouter, HTTPException, UploadFile, File, Request, Depends
from fastapi.responses import FileResponse
from pymongo import MongoClient
from app.core.config import settings
from app.services.audio_service import AudioService
from app.models.schemas import AudioResponse, AudioListResponse, ModelStatusResponse
from app.utils.exceptions import AudioProcessingError, FileValidationError
from app.utils.validators import validate_audio_file

# Configuração de logging
logger = logging.getLogger(__name__)

# Criação do router
router = APIRouter(prefix="/audio", tags=["áudio"])

# Inicializa o serviço de áudio
audio_service = AudioService()

# Conecta ao MongoDB
try:
    mongo = MongoClient(settings.MONGO_URI)
    db = mongo[settings.DATABASE_NAME]
    audios_collection = db['audios']
    logger.info("Conectado ao MongoDB com sucesso.")
except Exception as e:
    logger.error(f"Erro ao conectar ao MongoDB: {str(e)}")
    raise

# Constantes para valores padrão
DEFAULT_FILENAME = "audio_sem_nome"
DEFAULT_CONTENT_TYPE = "audio/unknown"
DEFAULT_STATUS = "unknown"
DEFAULT_MESSAGE = "Nenhuma mensagem disponível"
DEFAULT_PATH = "sem_caminho"
DEFAULT_SESSION = "sessao_padrao"


@router.post("/upload", response_model=AudioResponse)
async def upload_audio(audio: UploadFile = File(...)):
    """
    Endpoint para upload de áudio.
    
    Recebe um arquivo de áudio, salva, converte para WAV (se necessário),
    e aplica denoising usando o modelo integrado.
    
    Args:
        audio: Arquivo de áudio para processar
        
    Returns:
        AudioResponse: Resposta com informações do processamento
        
    Raises:
        HTTPException: Se houver erro no processamento
    """
    try:
        # Valida o arquivo
        validate_audio_file(audio.filename, audio.content_type)
        
        if not audio or not audio.filename:
            logger.error("Nenhum arquivo de áudio enviado na requisição /upload.")
            raise HTTPException(
                status_code=400,
                detail="Nenhum arquivo de áudio enviado"
            )

        # Gera um ID único para este upload
        upload_id = str(uuid.uuid4())
        filename = audio.filename or f"{DEFAULT_FILENAME}_{upload_id}.m4a"
        content_type = audio.content_type or DEFAULT_CONTENT_TYPE
        
        logger.info(f"Upload recebido. ID: {upload_id}, Nome do Arquivo: {filename}")

        audio_data = await audio.read()
        if not audio_data:
            logger.error(f"Upload ID {upload_id}: Dados de áudio vazios após a leitura do arquivo.")
            raise HTTPException(
                status_code=400,
                detail="Dados de áudio vazios"
            )

        # Salva o áudio M4A final
        saved_m4a_path = audio_service.save_final_audio(
            audio_data,
            upload_id,
            filename=filename
        )
        logger.info(f"ID {upload_id}: Áudio M4A salvo em: {saved_m4a_path}")

        # Processa o áudio com denoising integrado
        processing_result = audio_service.process_session(upload_id)
        
        if processing_result["status"] == "error":
            logger.error(f"ID {upload_id}: Erro no processamento integrado: {processing_result['message']}")
            denoise_status = "processing_failed"
            denoise_message = processing_result['message']
            processed_audio_url = None
        else:
            # Processamento bem-sucedido
            output_path = processing_result.get('output_path', DEFAULT_PATH)
            denoised = processing_result.get('denoised', False)
            
            if denoised:
                denoise_status = "denoised_completed"
                denoise_message = "Áudio processado e denoised com sucesso"
                processed_audio_url = f"/processed/{os.path.basename(output_path)}"
                logger.info(f"ID {upload_id}: Áudio denoised salvo em: {output_path}")
            else:
                denoise_status = "processed_no_denoise"
                denoise_message = "Áudio processado sem denoising (modelo não disponível)"
                processed_audio_url = f"/processed/{os.path.basename(output_path)}"
                logger.warning(f"ID {upload_id}: Áudio processado sem denoising: {output_path}")

        # Salva/atualiza informações no banco de dados
        try:
            audios_collection.update_one(
                {"upload_id": upload_id},
                {"$set": {
                    "original_filename": filename or DEFAULT_FILENAME,
                    "content_type": content_type or DEFAULT_CONTENT_TYPE,
                    "saved_m4a_path": saved_m4a_path or DEFAULT_PATH,
                    "processed_wav_path": processing_result.get('temp_wav_path', DEFAULT_PATH) if processing_result.get("status") == "success" else DEFAULT_PATH,
                    "final_denoised_path": processing_result.get('output_path', DEFAULT_PATH) if processing_result.get("status") == "success" else DEFAULT_PATH,
                    "final_denoised_url": processed_audio_url or DEFAULT_PATH,
                    "denoised": processing_result.get('denoised', False) if processing_result.get("status") == "success" else False,
                    "status": denoise_status or DEFAULT_STATUS,
                    "message": denoise_message or DEFAULT_MESSAGE,
                    "created_at": time.time(),
                    "last_updated_at": time.time()
                }},
                upsert=True
            )
            logger.info(f"ID {upload_id}: Informações salvas/atualizadas no MongoDB.")
        except Exception as mongo_err:
            logger.error(f"ID {upload_id}: Erro CRÍTICO ao salvar informações no MongoDB: {str(mongo_err)}")

        response_data = {
            "upload_id": upload_id,
            "status": denoise_status or DEFAULT_STATUS,
            "message": denoise_message or DEFAULT_MESSAGE,
            "processed_audio_url": processed_audio_url or DEFAULT_PATH
        }
        logger.info(f"ID {upload_id}: Resposta de upload: {response_data}")
        return response_data

    except (FileValidationError, AudioProcessingError) as e:
        logger.error(f"Erro de validação/processamento: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Erro inesperado no endpoint /upload: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno do servidor: {str(e)}"
        )


@router.get("/model-status", response_model=ModelStatusResponse)
async def get_model_status():
    """
    Endpoint para verificar o status do modelo de denoising integrado e conversores de áudio.
    
    Returns:
        ModelStatusResponse: Status do modelo e conversores
    """
    try:
        model_status = audio_service.get_model_status()
        converters_status = audio_service.get_audio_converters_status()
        
        # Combina os status
        combined_status = {
            **model_status,
            **converters_status
        }
        
        return ModelStatusResponse(
            status="success",
            message="Status do modelo e conversores obtido com sucesso",
            model_status=combined_status
        )
    except Exception as e:
        logger.error(f"Erro ao obter status do modelo: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao obter status do modelo: {str(e)}"
        )


@router.get("/list", response_model=AudioListResponse)
async def list_audios(request: Request):
    """
    Endpoint para listar áudios processados.
    
    Retorna uma lista de áudios processados com informações básicas.
    
    Args:
        request: Requisição HTTP
        
    Returns:
        AudioListResponse: Lista de áudios processados
    """
    try:
        # Define o diretório padrão como 'processed'
        processed_dir = os.path.join(os.getcwd(), settings.PROCESSED_FOLDER)
        
        if not os.path.exists(processed_dir):
            os.makedirs(processed_dir)
            return AudioListResponse(
                status="success",
                message="Diretório de áudios criado",
                data=[]
            )

        audio_files = []
        for filename in os.listdir(processed_dir):
            if filename.endswith(('.wav', '.m4a')):
                file_path = os.path.join(processed_dir, filename)
                file_stats = os.stat(file_path)
                
                # Extrai o nome do arquivo sem a extensão para usar como título
                base_name = os.path.splitext(filename)[0]
                title = base_name if base_name else DEFAULT_FILENAME
                
                # Gera um ID único para o arquivo
                file_id = str(uuid.uuid4())
                
                # Constrói a URL completa do arquivo
                base_url = str(request.base_url).rstrip('/')
                file_url = f"{base_url}/processed/{filename}"
                
                audio_files.append({
                    "id": file_id,
                    "session_id": file_id,  # Usando o mesmo ID para session_id
                    "filename": filename,
                    "path": file_url,
                    "size": file_stats.st_size,
                    "created_at": file_stats.st_ctime,
                    "title": title,
                    "status": "processed",
                    "message": "Áudio disponível para reprodução"
                })

        # Ordena os áudios por data de criação (mais recentes primeiro)
        audio_files.sort(key=lambda x: x['created_at'], reverse=True)

        return AudioListResponse(
            status="success",
            message="Áudios listados com sucesso" if audio_files else "Nenhum áudio encontrado",
            data=audio_files
        )

    except Exception as e:
        logger.error(f"Erro ao listar áudios: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao listar áudios: {str(e)}"
        )


@router.get("/processed/{filename}")
async def serve_audio(filename: str):
    """
    Endpoint para servir arquivos de áudio diretamente.
    
    Args:
        filename: Nome do arquivo de áudio
        
    Returns:
        FileResponse: Arquivo de áudio
        
    Raises:
        HTTPException: Se o arquivo não for encontrado
    """
    try:
        processed_dir = os.path.join(os.getcwd(), settings.PROCESSED_FOLDER)
        file_path = os.path.join(processed_dir, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=404,
                detail="Arquivo não encontrado"
            )
        
        return FileResponse(file_path)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao servir áudio {filename}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro ao servir arquivo de áudio: {str(e)}"
        )


@router.post("/transcricao")
async def transcribe_audio_endpoint(
    audio: UploadFile = File(...),
    language: str = "pt-BR"
):
    """
    Endpoint para transcrição de áudio usando Google Speech Recognition.
    
    Recebe um arquivo de áudio .wav e retorna a transcrição do texto falado.
    
    Args:
        audio: Arquivo de áudio WAV
        language: Idioma para reconhecimento (padrão: pt-BR)
    
    Returns:
        JSON com a transcrição do áudio
    """
    try:
        logger.info(f"Iniciando transcrição de áudio. Arquivo: {audio.filename}, Idioma: {language}")
        
        # Valida se é um arquivo de áudio
        if not audio.filename:
            logger.error("Nome do arquivo não fornecido")
            raise HTTPException(
                status_code=400,
                detail="Nome do arquivo é obrigatório"
            )
        
        # Aceita WAV, MP3, M4A, etc - o serviço converterá se necessário
        valid_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.ogg']
        file_extension = os.path.splitext(audio.filename.lower())[1]
        
        if file_extension not in valid_extensions:
            logger.error(f"Arquivo rejeitado: {audio.filename} - extensão não suportada")
            raise HTTPException(
                status_code=400,
                detail=f"Formato de arquivo não suportado. Aceitos: {', '.join(valid_extensions)}"
            )

        # Gera um ID único para este processamento
        upload_id = str(uuid.uuid4())
        filename = audio.filename or f"audio_transcription_{upload_id}{file_extension}"
        
        logger.info(f"Transcrição iniciada. ID: {upload_id}, Arquivo: {filename}, Idioma: {language}")

        # Lê os dados do arquivo
        logger.info("Lendo dados do arquivo...")
        audio_data = await audio.read()
        if not audio_data:
            logger.error("Arquivo de áudio vazio")
            raise HTTPException(
                status_code=400,
                detail="Arquivo de áudio vazio"
            )
        
        logger.info(f"Arquivo lido com sucesso. Tamanho: {len(audio_data)} bytes")

        # Verifica se o serviço de transcrição está disponível
        transcription_status = audio_service.get_transcription_service_status()
        if not transcription_status.get("transcription_available", False):
            logger.error("Serviço de transcrição não disponível")
            raise HTTPException(
                status_code=503,
                detail="Serviço de transcrição não disponível. Instale SpeechRecognition: pip install SpeechRecognition"
            )

        # Processa o áudio e gera transcrição
        logger.info("Iniciando processamento com AudioService...")
        try:
            result = audio_service.process_audio_with_transcription(
                upload_id, 
                audio_data, 
                filename,
                language
            )
            logger.info(f"AudioService retornou: {result.get('status')}")
        except Exception as service_error:
            logger.error(f"Erro no AudioService: {service_error}")
            raise
        
        if result["status"] == "error":
            raise HTTPException(
                status_code=500,
                detail=result["message"]
            )

        # Extrai resultado da transcrição
        transcription_result = result.get("transcription_result", {})
        
        # Salva informações no MongoDB
        audio_doc = {
            "upload_id": upload_id,
            "original_filename": filename,
            "content_type": audio.content_type or "audio/unknown",
            "transcription_text": transcription_result.get("transcription"),
            "transcription_status": transcription_result.get("status"),
            "transcription_language": language,
            "transcription_service": transcription_result.get("service", "Google Speech Recognition"),
            "audio_duration": result.get("audio_duration"),
            "status": "transcription_completed",
            "message": result["message"],
            "created_at": time.time(),
            "last_updated_at": time.time()
        }
        
        audios_collection.insert_one(audio_doc)
        
        # Monta resposta final
        response = {
            "upload_id": upload_id,
            "status": "success",
            "message": result["message"],
            "transcription": {
                "text": transcription_result.get("transcription"),
                "language": language,
                "confidence": transcription_result.get("confidence"),
                "service": transcription_result.get("service", "Google Speech Recognition"),
                "status": transcription_result.get("status")
            },
            "audio_info": {
                "original_filename": filename,
                "duration_seconds": result.get("audio_duration"),
                "file_size_bytes": len(audio_data)
            },
            "processing_details": {
                "upload_id": upload_id,
                "processing_time": None,  # Podemos calcular se necessário
                "transcription_available": transcription_result.get("transcription") is not None
            }
        }
        
        # Se a transcrição não teve sucesso, ajusta a resposta
        if transcription_result.get("status") == "no_speech":
            response["status"] = "no_speech"
            response["message"] = "Nenhuma fala detectada no áudio"
        elif transcription_result.get("status") == "api_error":
            response["status"] = "api_error"
            response["message"] = "Erro na API de transcrição"
        elif transcription_result.get("status") == "error":
            response["status"] = "transcription_error"
            response["message"] = "Erro durante a transcrição"
        
        logger.info(f"Transcrição concluída para upload {upload_id}")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro no processamento de transcrição: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno no processamento de transcrição: {str(e)}"
        )
