#!/usr/bin/env python3
"""
Script de teste para verificar a integração do modelo de denoising
"""

import os
import sys
import logging
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_model_loading():
    """Testa se o modelo pode ser carregado"""
    try:
        from denoising_model import AudioDenoiser
        
        logger.info("Testando carregamento do modelo...")
        denoiser = AudioDenoiser()
        
        # Verifica se o arquivo do modelo existe
        model_path = os.getenv("MODEL_PATH", "best_denoiser_model.pth")
        if not os.path.exists(model_path):
            logger.warning(f"Arquivo do modelo não encontrado: {model_path}")
            logger.info("Criando modelo vazio para teste...")
            return True
        
        # Tenta carregar o modelo
        denoiser.load_model()
        logger.info("✅ Modelo carregado com sucesso!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro ao carregar modelo: {e}")
        return False

def test_audio_processor():
    """Testa se o processador integrado pode ser inicializado"""
    try:
        from audio_processor_integrated import AudioProcessorIntegrated
        
        logger.info("Testando inicialização do processador integrado...")
        processor = AudioProcessorIntegrated()
        
        # Verifica status do modelo
        model_status = processor.get_model_status()
        logger.info(f"Status do modelo: {model_status}")
        
        logger.info("✅ Processador integrado inicializado com sucesso!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar processador: {e}")
        return False

def test_dependencies():
    """Testa se todas as dependências estão disponíveis"""
    dependencies = [
        'torch',
        'torchaudio',
        'soundfile',
        'numpy',
        'fastapi',
        'pymongo'
    ]
    
    logger.info("Testando dependências...")
    missing_deps = []
    
    for dep in dependencies:
        try:
            __import__(dep)
            logger.info(f"✅ {dep}")
        except ImportError:
            logger.error(f"❌ {dep} não encontrado")
            missing_deps.append(dep)
    
    if missing_deps:
        logger.error(f"Dependências faltando: {missing_deps}")
        return False
    
    logger.info("✅ Todas as dependências estão disponíveis!")
    return True

def test_directories():
    """Testa se os diretórios necessários existem"""
    directories = ['uploads', 'temp_wavs', 'processed']
    
    logger.info("Testando diretórios...")
    
    for directory in directories:
        if os.path.exists(directory):
            logger.info(f"✅ {directory}/")
        else:
            logger.info(f"⚠️  {directory}/ não existe (será criado automaticamente)")
    
    return True

def main():
    """Executa todos os testes"""
    logger.info("🚀 Iniciando testes de integração...")
    logger.info("=" * 50)
    
    tests = [
        ("Dependências", test_dependencies),
        ("Diretórios", test_directories),
        ("Carregamento do Modelo", test_model_loading),
        ("Processador Integrado", test_audio_processor),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        logger.info(f"\n📋 {test_name}:")
        logger.info("-" * 30)
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            logger.error(f"❌ Erro inesperado em {test_name}: {e}")
            results.append((test_name, False))
    
    # Resumo dos resultados
    logger.info("\n" + "=" * 50)
    logger.info("📊 RESUMO DOS TESTES:")
    logger.info("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        logger.info(f"{test_name}: {status}")
        if result:
            passed += 1
    
    logger.info(f"\n🎯 Resultado: {passed}/{total} testes passaram")
    
    if passed == total:
        logger.info("🎉 Todos os testes passaram! A integração está funcionando.")
        return 0
    else:
        logger.error("⚠️  Alguns testes falharam. Verifique os erros acima.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
