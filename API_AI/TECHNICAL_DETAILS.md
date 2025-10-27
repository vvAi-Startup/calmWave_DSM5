# 🔧 Detalhes Técnicos - CalmWave API

## 📋 Informações para Desenvolvedores

Este documento contém informações técnicas detalhadas para facilitar alterações e extensões no sistema.

---

## 🏗️ Arquitetura Técnica Detalhada

### Stack Tecnológico
```
Frontend (Cliente) ←→ FastAPI (Uvicorn) ←→ MongoDB
                           ↓
                    Microsserviço de Denoising
```

### Componentes Técnicos

#### 1. **FastAPI Application**
- **Framework**: FastAPI 0.116.1
- **Servidor**: Uvicorn 0.35.0
- **Protocolo**: ASGI (Async Server Gateway Interface)
- **Porta**: 5000
- **CORS**: Configurado para aceitar todas as origens

#### 2. **Banco de Dados**
- **Sistema**: MongoDB
- **Driver**: PyMongo 4.14.1
- **Coleções**:
  - `users` - Autenticação e dados de usuários
  - `audios` - Metadados de processamento de áudio

#### 3. **Processamento de Áudio**
- **Conversor**: FFmpeg
- **Formatos Suportados**: M4A → WAV
- **Parâmetros FFmpeg**:
  ```bash
  ffmpeg -i input.m4a -acodec pcm_s16le -ar 44100 -ac 1 output.wav
  ```

#### 4. **Autenticação**
- **Método**: JWT (JSON Web Tokens)
- **Biblioteca**: python-jose 3.5.0
- **Hash**: bcrypt (passlib 1.7.4)
- **Expiração**: 24 horas

---

## 🔄 Fluxo de Processamento Detalhado

### 1. **Upload de Áudio** (`POST /audio/upload`)

```python
# Sequência de execução:
1. Validação do arquivo (tamanho, formato)
2. Geração de UUID único
3. Salvamento do arquivo original em uploads/{uuid}/
4. Conversão M4A → WAV via FFmpeg
5. Envio para microsserviço de denoising
6. Atualização do MongoDB
7. Retorno da resposta
```

### 2. **Processamento pelo Microsserviço**

```python
# Comunicação HTTP:
POST http://10.67.57.148:8000/audio/denoise
Content-Type: multipart/form-data

Parâmetros:
- audio_file: arquivo WAV
- intensity: 1.0 (float)
- upload_id: string UUID
- filename: string

Timeout: 300 segundos
```

### 3. **Recebimento do Áudio Processado** (`POST /audio/clear_audio`)

```python
# Sequência:
1. Recebe arquivo processado do microsserviço
2. Salva em processed/ com nome único
3. Atualiza metadados no MongoDB
4. Remove arquivo WAV temporário
5. Limpa dados da sessão
```

---

## 📊 Estrutura de Dados

### Schema do MongoDB

#### Coleção `users`
```json
{
    "_id": "ObjectId('...')",
    "name": "string",
    "email": "string (unique)",
    "password": "string (bcrypt hash)"
}
```

#### Coleção `audios`
```json
{
    "upload_id": "string (UUID)",
    "original_filename": "string",
    "content_type": "string",
    "saved_m4a_path": "string (caminho)",
    "processed_wav_path": "string (caminho temporário)",
    "final_denoised_path": "string (caminho final)",
    "status": "string (enum)",
    "message": "string",
    "created_at": "number (timestamp)",
    "last_updated_at": "number (timestamp)"
}
```

### Status Possíveis para Áudio
- `uploaded` - Arquivo recebido
- `conversion_failed` - Falha na conversão
- `wav_missing` - Arquivo WAV não encontrado
- `denoise_processing_failed` - Falha no denoising
- `denoised_completed` - Processamento completo
- `denoised_file_save_failed` - Falha ao salvar arquivo final

---

## 📁 Estrutura de Diretórios

```
API/
├── uploads/                    # Áudios originais
│   └── {uuid}/               # Organizado por upload_id
│       └── audio.m4a
├── temp_wavs/                 # Conversões temporárias
│   └── converted_{uuid}.wav
└── processed/                 # Áudios finais processados
    └── denoised_{uuid}_{hash}.wav
```

### Convenções de Nomenclatura
- **Uploads**: `{original_filename}.m4a`
- **Temporários**: `converted_{upload_id}.wav`
- **Processados**: `denoised_{upload_id}_{random_hash}.wav`

---

## 🔧 Configurações Técnicas

### Variáveis de Ambiente
```env
# Obrigatórias
MONGO_URI=mongodb://localhost:27017
SECRET_KEY=sua_chave_secreta_aqui

# Microsserviço
DENOISE_SERVER=http://10.67.57.148:8000/audio/denoise

# Opcionais
DEBUG=True
LOG_LEVEL=INFO
API_BASE_URL_FOR_FRONTEND=http://localhost:5000
```

### Configurações FastAPI
```python
# CORS
allow_origins=["*"]
allow_credentials=True
allow_methods=["*"]
allow_headers=["*"]

# Logging
level=logging.INFO
format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
```

### Configurações FFmpeg
```python
# Parâmetros de conversão
command = [
    'ffmpeg',
    '-i', m4a_path,           # Arquivo de entrada
    '-acodec', 'pcm_s16le',   # Codec PCM 16-bit
    '-ar', '44100',           # Sample rate 44.1kHz
    '-ac', '1',               # Mono audio
    wav_path                  # Arquivo de saída
]
```

---

## 🛠️ Pontos de Extensão

### 1. **Adicionar Novos Formatos de Áudio**

**Localização**: `audio_processor.py`
```python
def process_session(self, session_id):
    # Adicione novos formatos aqui
    supported_formats = ['.m4a', '.mp3', '.wav', '.flac']
    
    # Modifique a conversão FFmpeg
    command = [
        'ffmpeg',
        '-i', input_path,
        # Adicione novos parâmetros conforme necessário
        output_path
    ]
```

### 2. **Integrar Novos Microsserviços**

**Localização**: `routers/audio.py`
```python
# Exemplo de integração
async def call_new_microservice(audio_data, params):
    response = requests.post(
        "http://novo-microsservico:porta/endpoint",
        files={'audio': audio_data},
        params=params,
        timeout=300
    )
    return response.json()
```

### 3. **Modificar Autenticação**

**Localização**: `routers/auth.py`
```python
# Adicionar novos campos ao usuário
class UserRegister(BaseModel):
    name: str
    email: str
    password: str
    # Adicione novos campos aqui
    phone: Optional[str] = None
    role: str = "user"
```

### 4. **Adicionar Novos Endpoints**

**Localização**: `routers/`
```python
# Crie um novo arquivo: routers/novo_modulo.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/novo-endpoint")
async def novo_endpoint():
    return {"message": "Novo endpoint"}
```

**Registre em**: `app.py`
```python
from routers import novo_modulo
app.include_router(novo_modulo.router, prefix="/novo", tags=["novo módulo"])
```

---

## 🔍 Debugging e Troubleshooting

### Logs Importantes
```python
# Logs de upload
logger.info(f"Upload recebido. ID: {upload_id}, Nome: {filename}")

# Logs de conversão
logger.info(f"ID {upload_id}: Áudio convertido para WAV em: {wav_path}")

# Logs de microsserviço
logger.info(f"ID {upload_id}: Resposta do serviço de denoising: {response}")

# Logs de erro
logger.error(f"ID {upload_id}: Erro ao converter M4A para WAV: {error}")
```

### Verificações Comuns
1. **FFmpeg instalado**: `ffmpeg -version`
2. **MongoDB conectado**: Verificar logs de conexão
3. **Microsserviço online**: `curl http://10.67.57.148:8000/health`
4. **Permissões de diretório**: Verificar se as pastas são graváveis

### Comandos de Debug
```bash
# Verificar se a API está rodando
curl http://localhost:5000/health

# Testar upload
curl -X POST "http://localhost:5000/audio/upload" \
     -F "audio=@teste.m4a"

# Verificar logs
docker logs calmwave_api

# Conectar ao MongoDB
mongosh mongodb://localhost:27017/calmwave
```

---

## 📈 Performance e Otimizações

### Configurações de Performance
```python
# Uvicorn
uvicorn.run(
    "app:app",
    host="0.0.0.0",
    port=5000,
    workers=4,  # Para produção
    log_level="info"
)

# MongoDB
client = MongoClient(
    mongo_uri,
    maxPoolSize=50,
    serverSelectionTimeoutMS=5000
)
```

### Otimizações Possíveis
1. **Cache Redis** para sessões
2. **CDN** para arquivos de áudio
3. **Queue** para processamento assíncrono
4. **Compressão** de arquivos
5. **Rate limiting** para proteção

---

## 🔒 Segurança

### Implementações Atuais
- **JWT Tokens** com expiração
- **Hash bcrypt** para senhas
- **Validação** de tipos com Pydantic
- **CORS** configurado

### Melhorias Recomendadas
1. **Rate limiting** por IP
2. **Validação** de tamanho de arquivo
3. **Sanitização** de nomes de arquivo
4. **Logs** de auditoria
5. **HTTPS** em produção

---

## 📝 Exemplos de Código

### Upload de Arquivo
```python
import requests

files = {'audio': open('audio.m4a', 'rb')}
response = requests.post(
    'http://localhost:5000/audio/upload',
    files=files
)
print(response.json())
```

### Autenticação
```python
import requests

# Login
login_data = {
    "email": "user@example.com",
    "password": "password123"
}
response = requests.post(
    'http://localhost:5000/auth/login',
    json=login_data
)
token = response.json()['token']

# Usar token
headers = {'Authorization': f'Bearer {token}'}
response = requests.get(
    'http://localhost:5000/auth/me',
    headers=headers
)
```

### Listar Áudios
```python
import requests

response = requests.get('http://localhost:5000/audio/list')
audios = response.json()['data']
for audio in audios:
    print(f"Arquivo: {audio['filename']}, Status: {audio['status']}")
```

---

## 🚀 Deploy e Produção

### Docker
```bash
# Build
docker build -t calmwave-api .

# Run
docker run -d \
  -p 5000:5000 \
  -v $(pwd)/uploads:/app/uploads \
  -v $(pwd)/processed:/app/processed \
  -e MONGO_URI=mongodb://host.docker.internal:27017 \
  calmwave-api
```

### Docker Compose
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "5000:5000"
    environment:
      - MONGO_URI=mongodb://mongo:27017
    volumes:
      - ./uploads:/app/uploads
      - ./processed:/app/processed
    depends_on:
      - mongo
  
  mongo:
    image: mongo:latest
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db
```

---

**Última Atualização**: Agosto 2025  
**Versão**: 2.0.0  
**Equipe**: CalmWave
