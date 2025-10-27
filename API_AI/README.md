# 🎵 CalmWave API - Sistema de Processamento de Áudio

## 📋 Índice
- [Visão Geral](#visão-geral)
- [Arquitetura do Sistema](#arquitetura-do-sistema)
- [Funcionalidades](#funcionalidades)
- [Fluxo de Processamento de Áudio](#fluxo-de-processamento-de-áudio)
- [Integração com Microsserviços](#integração-com-microsserviços)
- [Endpoints da API](#endpoints-da-api)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Configuração e Instalação](#configuração-e-instalação)
- [Como Usar](#como-usar)
- [Desenvolvimento](#desenvolvimento)

---

## 🎯 Visão Geral

O **CalmWave API** é um sistema de processamento de áudio que permite:
- **Upload** de arquivos de áudio (M4A, WAV)
- **Conversão** automática de formatos
- **Denoising** (remoção de ruído) via microsserviço externo
- **Armazenamento** e gerenciamento de áudios processados
- **Autenticação** de usuários com JWT
- **API REST** completa com documentação automática

### 🏗️ Tecnologias Utilizadas
- **FastAPI** - Framework web moderno e rápido
- **Uvicorn** - Servidor ASGI de alta performance
- **MongoDB** - Banco de dados NoSQL
- **JWT** - Autenticação segura
- **FFmpeg** - Processamento de áudio
- **Docker** - Containerização

---

## 🏛️ Arquitetura do Sistema

### Diagrama de Arquitetura
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   CalmWave API  │    │  Microsserviço  │
│   (Cliente)     │◄──►│   (FastAPI)     │◄──►│   de Denoising  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │    MongoDB      │
                       │   (Database)    │
                       └─────────────────┘
```

### Componentes Principais

#### 1. **API Principal (FastAPI)**
- **Servidor**: Uvicorn (ASGI)
- **Porta**: 5000
- **Funcionalidades**: Upload, conversão, gerenciamento de áudio

#### 2. **Banco de Dados (MongoDB)**
- **Coleções**:
  - `users` - Dados dos usuários
  - `audios` - Metadados dos áudios processados

#### 3. **Processamento de Áudio**
- **Conversão**: M4A → WAV (FFmpeg)
- **Armazenamento**: Sistema de arquivos local
- **Organização**: Diretórios estruturados

#### 4. **Microsserviço de Denoising**
- **URL**: `http://10.67.57.148:8000/audio/denoise`
- **Função**: Remoção de ruído dos áudios
- **Comunicação**: HTTP/REST

---

## ⚙️ Funcionalidades

### 🔐 Autenticação e Usuários
- **Registro** de novos usuários
- **Login** com email e senha
- **JWT Tokens** para autenticação
- **Hash seguro** de senhas (bcrypt)

### 🎵 Processamento de Áudio
- **Upload** de arquivos M4A/WAV
- **Conversão automática** M4A → WAV
- **Envio para denoising** (microsserviço)
- **Armazenamento** de áudios processados
- **Listagem** e gerenciamento de arquivos

### 📁 Gerenciamento de Arquivos
- **Organização** em diretórios:
  - `uploads/` - Áudios originais
  - `temp_wavs/` - Conversões temporárias
  - `processed/` - Áudios finais processados
- **Limpeza automática** de arquivos temporários
- **Metadados** armazenados no MongoDB

---

## 🔄 Fluxo de Processamento de Áudio

### 1. **Upload do Áudio**
```
Cliente → POST /audio/upload → API
```
- Recebe arquivo M4A/WAV
- Gera ID único para o upload
- Valida formato e tamanho

### 2. **Conversão de Formato**
```
M4A → FFmpeg → WAV Temporário
```
- Converte M4A para WAV (se necessário)
- Usa FFmpeg para conversão
- Salva em `temp_wavs/`

### 3. **Envio para Denoising**
```
API → Microsserviço de Denoising
```
- Envia arquivo WAV para processamento
- Aguarda resposta do microsserviço
- Recebe áudio processado

### 4. **Armazenamento Final**
```
Áudio Processado → processed/ → MongoDB
```
- Salva áudio final em `processed/`
- Atualiza metadados no MongoDB
- Remove arquivos temporários

### Diagrama de Fluxo Detalhado
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Upload    │───►│ Conversão   │───►│  Denoising  │───►│ Armazenamento│
│   M4A/WAV   │    │ M4A→WAV     │    │ Microsserviço│   │   Final     │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  Validação  │    │  FFmpeg     │    │   HTTP      │    │  MongoDB    │
│   Formato   │    │ Conversão   │    │   Request   │    │  + Files    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

---

## 🔗 Integração com Microsserviços

### Microsserviço de Denoising
- **URL**: `http://10.67.57.148:8000/audio/denoise`
- **Método**: POST
- **Parâmetros**:
  - `audio_file`: Arquivo WAV
  - `intensity`: Intensidade do denoising (1.0)
  - `upload_id`: ID único do upload
  - `filename`: Nome do arquivo

### Comunicação
```python
# Exemplo de envio para o microsserviço
denoise_response = requests.post(
    denoise_service_url,
    params={
        'intensity': 1.0,
        'upload_id': upload_id,
        'filename': filename
    },
    files={'audio_file': audio_file_handle},
    timeout=300
)
```

### Resposta Esperada
```json
{
    "status": "success",
    "message": "Áudio processado com sucesso",
    "path": "/caminho/para/audio/processado.wav"
}
```

---

## 📡 Endpoints da API

### 🔐 Autenticação (`/auth`)

#### `POST /auth/register`
**Registra um novo usuário**
```json
{
    "name": "João Silva",
    "email": "joao@email.com",
    "password": "senha123"
}
```
**Resposta:**
```json
{
    "token": "jwt_token_aqui",
    "user": {
        "id": "user_id",
        "name": "João Silva",
        "email": "joao@email.com"
    }
}
```

#### `POST /auth/login`
**Faz login do usuário**
```json
{
    "email": "joao@email.com",
    "password": "senha123"
}
```

#### `GET /auth/me`
**Obtém informações do usuário atual**
- **Autenticação**: Bearer Token obrigatório

### 🎵 Áudio (`/audio`)

#### `POST /audio/upload`
**Faz upload de um arquivo de áudio**
- **Content-Type**: `multipart/form-data`
- **Parâmetro**: `audio` (arquivo M4A/WAV)

**Resposta:**
```json
{
    "upload_id": "uuid_do_upload",
    "status": "denoised_completed",
    "message": "Áudio processado com sucesso",
    "processed_audio_url": "/processed/audio_final.wav"
}
```

#### `POST /audio/clear_audio`
**Recebe áudio processado do microsserviço**
- **Content-Type**: `multipart/form-data`
- **Parâmetros**:
  - `audio`: Arquivo processado
  - `upload_id`: ID do upload original
  - `filename`: Nome do arquivo

#### `GET /audio/list`
**Lista todos os áudios processados**
**Resposta:**
```json
{
    "status": "success",
    "message": "Áudios listados com sucesso",
    "data": [
        {
            "id": "file_id",
            "session_id": "session_id",
            "filename": "audio.wav",
            "path": "http://localhost:5000/processed/audio.wav",
            "size": 1024000,
            "created_at": 1640995200,
            "title": "audio",
            "status": "processed",
            "message": "Áudio disponível para reprodução"
        }
    ]
}
```

#### `GET /audio/processed/{filename}`
**Serve um arquivo de áudio diretamente**
- **Parâmetro**: `filename` - Nome do arquivo
- **Resposta**: Arquivo de áudio (stream)

### 🏥 Sistema (`/`)

#### `GET /health`
**Verifica se a API está online**
**Resposta:**
```json
{
    "status": "ok",
    "message": "API is running!"
}
```

---

## 📁 Estrutura do Projeto

```
API/
├── 📄 app.py                    # Aplicação principal FastAPI
├── 📁 routers/                  # Routers modulares
│   ├── 📄 __init__.py
│   ├── 📄 auth.py              # Rotas de autenticação
│   └── 📄 audio.py             # Rotas de áudio
├── 📄 audio_processor.py        # Processamento de áudio
├── 📄 requirements.txt          # Dependências Python
├── 📄 Dockerfile               # Configuração Docker
├── 📄 docker-compose.yml       # Orquestração Docker
├── 📄 run_dev.py               # Script de desenvolvimento
├── 📄 env.example              # Exemplo de variáveis de ambiente
├── 📄 README.md                # Documentação
├── 📄 MIGRATION_SUMMARY.md     # Resumo da migração
├── 📁 uploads/                 # Áudios originais
├── 📁 temp_wavs/               # Conversões temporárias
└── 📁 processed/               # Áudios processados
```

### 📋 Descrição dos Arquivos

#### **app.py**
- Configuração principal da aplicação FastAPI
- Middleware CORS
- Montagem dos routers
- Handler de exceções globais

#### **routers/auth.py**
- Endpoints de autenticação
- JWT token management
- Validação de usuários
- Hash de senhas

#### **routers/audio.py**
- Upload e processamento de áudio
- Integração com microsserviço
- Gerenciamento de arquivos
- Listagem de áudios

#### **audio_processor.py**
- Conversão de formatos (FFmpeg)
- Gerenciamento de sessões
- Limpeza de arquivos temporários
- Organização de diretórios

---

## ⚙️ Configuração e Instalação

### Pré-requisitos
- Python 3.9+
- FFmpeg instalado
- MongoDB rodando
- Docker (opcional)

### 1. **Instalação das Dependências**
```bash
pip install -r requirements.txt
```

### 2. **Configuração das Variáveis de Ambiente**
Crie um arquivo `.env` baseado no `env.example`:
```env
# MongoDB
MONGO_URI=mongodb://localhost:27017

# JWT
SECRET_KEY=sua_chave_secreta_aqui_muito_segura

# Microsserviço de Denoising
DENOISE_SERVER=http://10.67.57.148:8000/audio/denoise

# Configurações da API
API_BASE_URL_FOR_FRONTEND=http://localhost:5000
DEBUG=True
LOG_LEVEL=INFO
```

### 3. **Criação dos Diretórios**
```bash
mkdir -p uploads processed temp_wavs
```

---

## 🚀 Como Usar

### Desenvolvimento Local
```bash
# Opção 1: Script de desenvolvimento
python run_dev.py

# Opção 2: Uvicorn direto
uvicorn app:app --reload --host 0.0.0.0 --port 5000

# Opção 3: Python direto
python app.py
```

### Docker
```bash
# Com docker-compose (recomendado)
docker-compose up --build

# Apenas Docker
docker build -t calmwave-api .
docker run -p 5000:5000 calmwave-api
```

### Acesso à API
- **API**: http://localhost:5000
- **Documentação Swagger**: http://localhost:5000/docs
- **Documentação ReDoc**: http://localhost:5000/redoc
- **Health Check**: http://localhost:5000/health

---

## 🛠️ Desenvolvimento

### Estrutura de Dados

#### Usuário (MongoDB)
```json
{
    "_id": "ObjectId",
    "name": "Nome do Usuário",
    "email": "email@exemplo.com",
    "password": "hash_bcrypt_da_senha"
}
```

#### Áudio (MongoDB)
```json
{
    "upload_id": "uuid_do_upload",
    "original_filename": "audio_original.m4a",
    "content_type": "audio/m4a",
    "saved_m4a_path": "/uploads/uuid/audio.m4a",
    "processed_wav_path": "/temp_wavs/converted_uuid.wav",
    "final_denoised_path": "/processed/denoised_uuid.wav",
    "status": "denoised_completed",
    "message": "Áudio processado com sucesso",
    "created_at": 1640995200,
    "last_updated_at": 1640995300
}
```

### Logs e Debugging
- **Logs**: Configurados para stdout
- **Nível**: INFO por padrão
- **Formato**: `timestamp - module - level - message`

### Testes
```bash
# Teste de health check
curl http://localhost:5000/health

# Teste de upload (exemplo)
curl -X POST "http://localhost:5000/audio/upload" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "audio=@seu_arquivo.m4a"
```

### Monitoramento
- **Health Check**: `/health`
- **Logs**: Console e arquivos
- **Métricas**: Endpoints de status

---

## 🔧 Personalização e Extensões

### Adicionando Novos Endpoints
1. Crie um novo router em `routers/`
2. Defina os modelos Pydantic
3. Implemente as funções async
4. Registre o router em `app.py`

### Modificando o Processamento de Áudio
1. Edite `audio_processor.py`
2. Adicione novos formatos suportados
3. Modifique os parâmetros do FFmpeg
4. Atualize a validação de arquivos

### Integrando Novos Microsserviços
1. Adicione a URL no `.env`
2. Implemente a comunicação HTTP
3. Trate as respostas adequadamente
4. Atualize a documentação

---

## 📞 Suporte e Contribuição

### Problemas Comuns
1. **FFmpeg não encontrado**: Instale o FFmpeg no sistema
2. **MongoDB não conecta**: Verifique a URI no `.env`
3. **Microsserviço offline**: Verifique a URL do denoising
4. **Permissões de arquivo**: Verifique os diretórios

### Próximos Passos
- [ ] Implementar testes automatizados
- [ ] Adicionar cache Redis
- [ ] Implementar rate limiting
- [ ] Adicionar métricas Prometheus
- [ ] Configurar CI/CD

---

**Versão**: 2.0.0 (FastAPI)  
**Última Atualização**: Agosto 2025  
**Equipe**: CalmWave 