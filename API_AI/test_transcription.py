#!/usr/bin/env python3
"""
Script para testar a rota de transcrição de áudio.
"""

import requests
import os
import sys

def test_transcription_endpoint():
    """
    Testa a rota de transcrição enviando arquivo como multipart/form-data
    """
    # URL da API
    url = "http://localhost:5000/api/v1/audio/transcricao"
    
    # Procura por um arquivo de áudio de teste
    test_files = [
        "temp_wavs/converted_2316c76d-b484-4a51-bef6-fca49b2d5679.wav",
        "temp_wavs/converted_4603e19a-a1b1-40c3-b602-0f90c9fd2bef.wav",
        "temp_wavs/converted_calmwave_recording_20251001_100105.wav",
        "processed/denoised_2316c76d-b484-4a51-bef6-fca49b2d5679.wav"
    ]
    
    test_file = None
    for file_path in test_files:
        if os.path.exists(file_path):
            test_file = file_path
            break
    
    if not test_file:
        print("❌ Nenhum arquivo de áudio de teste encontrado!")
        print("Arquivos procurados:")
        for f in test_files:
            print(f"  - {f}")
        return False
    
    print(f"🎵 Usando arquivo de teste: {test_file}")
    print(f"📏 Tamanho do arquivo: {os.path.getsize(test_file)} bytes")
    
    # Testa diferentes idiomas
    languages = ["pt-BR", "en-US"]
    
    for language in languages:
        print(f"\n🌐 Testando transcrição em {language}")
        print("-" * 40)
        
        try:
            # Envia o arquivo como multipart/form-data
            with open(test_file, 'rb') as f:
                files = {'audio': (os.path.basename(test_file), f, 'audio/wav')}
                params = {'language': language}
                
                print(f"📤 Enviando requisição para: {url}")
                response = requests.post(url, files=files, params=params, timeout=60)
            
            print(f"📊 Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("✅ Sucesso! Resposta:")
                print(f"  - Upload ID: {result.get('upload_id')}")
                print(f"  - Status: {result.get('status')}")
                print(f"  - Message: {result.get('message')}")
                
                # Informações da transcrição
                transcription = result.get('transcription', {})
                print(f"  - Texto transcrito: {transcription.get('text', 'N/A')}")
                print(f"  - Idioma: {transcription.get('language')}")
                print(f"  - Serviço: {transcription.get('service')}")
                print(f"  - Status da transcrição: {transcription.get('status')}")
                
                # Informações do áudio
                audio_info = result.get('audio_info', {})
                print(f"  - Duração: {audio_info.get('duration_seconds')}s")
                print(f"  - Tamanho: {audio_info.get('file_size_bytes')} bytes")
                
                if language == "pt-BR":  # Só retorna sucesso se pelo menos um idioma funcionou
                    return True
                    
            else:
                print(f"❌ Erro HTTP {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"   Detalhes: {error_detail}")
                except:
                    print(f"   Resposta: {response.text}")
                    
        except requests.exceptions.ConnectionError:
            print("❌ Erro de conexão! O servidor está rodando?")
            print("   Execute: python run.py")
            return False
        except requests.exceptions.Timeout:
            print("❌ Timeout na requisição (>60s)")
            return False
        except Exception as e:
            print(f"❌ Erro inesperado: {e}")
            return False
    
    return False

def test_curl_command():
    """
    Gera comandos curl para teste manual
    """
    test_files = [
        "temp_wavs/converted_2316c76d-b484-4a51-bef6-fca49b2d5679.wav",
        "temp_wavs/converted_4603e19a-a1b1-40c3-b602-0f90c9fd2bef.wav"
    ]
    
    test_file = None
    for file_path in test_files:
        if os.path.exists(file_path):
            test_file = file_path
            break
    
    print(f"\n📝 Comandos curl para teste manual:")
    print("-" * 50)
    
    if test_file:
        print(f"# Transcrição em Português (padrão):")
        print(f'curl -X POST "http://localhost:5000/api/v1/audio/transcricao" -F "audio=@{test_file}"')
        print(f"\n# Transcrição em Inglês:")
        print(f'curl -X POST "http://localhost:5000/api/v1/audio/transcricao" -F "audio=@{test_file}" -F "language=en-US"')
    else:
        print(f"# Exemplo de comando curl:")
        print(f'curl -X POST "http://localhost:5000/api/v1/audio/transcricao" -F "audio=@seu_arquivo.wav"')
        print(f'curl -X POST "http://localhost:5000/api/v1/audio/transcricao" -F "audio=@seu_arquivo.wav" -F "language=en-US"')

def check_dependencies():
    """
    Verifica se as dependências necessárias estão instaladas
    """
    print("🔍 Verificando dependências...")
    
    try:
        import speech_recognition
        print("✅ SpeechRecognition instalado")
    except ImportError:
        print("❌ SpeechRecognition NÃO instalado")
        print("   Execute: pip install SpeechRecognition")
        return False
    
    try:
        import pyaudio
        print("✅ PyAudio instalado")
    except ImportError:
        print("⚠️  PyAudio NÃO instalado (opcional)")
        print("   Execute: pip install pyaudio")
    
    return True

if __name__ == "__main__":
    print("🧪 Teste da rota de transcrição de áudio")
    print("=" * 50)
    
    # Verifica dependências
    if not check_dependencies():
        print("\n❌ Dependências faltando. Instale antes de continuar.")
        sys.exit(1)
    
    print("")
    success = test_transcription_endpoint()
    
    print("\n" + "=" * 50)
    test_curl_command()
    
    if success:
        print("\n✅ Teste concluído com sucesso!")
        sys.exit(0)
    else:
        print("\n❌ Teste falhou!")
        sys.exit(1)
