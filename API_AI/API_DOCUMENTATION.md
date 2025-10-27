# CalmWave API - Documentação Completa

## 📖 Índice

1. [Visão Geral](#visão-geral)
2. [Autenticação](#autenticação)
3. [Endpoints REST](#endpoints-rest)
4. [WebSocket](#websocket)
5. [Modelos de Dados](#modelos-de-dados)
6. [Códigos de Erro](#códigos-de-erro)
7. [Exemplos de Uso](#exemplos-de-uso)

## 🔍 Visão Geral

A CalmWave API oferece endpoints REST e WebSocket para streaming de áudio em tempo real com processamento de IA.

### Base URL
```
http://localhost:5000
```

### Documentação Interativa
- **Swagger UI**: http://localhost:5000/docs
- **ReDoc**: http://localhost:5000/redoc

## 🔐 Autenticação

### JWT Token
Todos os endpoints (exceto `/health`) requerem autenticação JWT.

```http
Authorization: Bearer <jwt_token>
```

### Obter Token
```http
POST /auth/login
Content-Type: application/json

{
  "username": "usuario",
  "password": "senha"
}
```

**Resposta:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

## 🌐 Endpoints REST

### 1. Health Check
```http
GET /health
```

**Resposta:**
```json
{
  "status": "ok",
  "message": "API is running!"
}
```

### 2. Iniciar Sessão de Streaming
```http
POST /streaming/start-streaming
Authorization: Bearer <token>
```

**Resposta:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "created",
  "message": "Sessão de streaming criada com sucesso",
  "chunks_received": 0
}
```

### 3. Status da Sessão
```http
GET /streaming/streaming-status/{session_id}
Authorization: Bearer <token>
```

**Resposta:**
```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
  "status": "connected",
  "started_at": 1234567890.123,
  "chunks_received": 15,
  "total_bytes": 245760,
  "estimated_duration": 5.5,
  "created_at": 1234567890.123,
  "last_activity": 1234567890.456
}
```

### 4. Listar Sessões Ativas
```http
GET /streaming/active-sessions
Authorization: Bearer <token>
```

**Resposta:**
```json
[
  {
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "user123",
    "status": "connected",
    "started_at": 1234567890.123,
    "chunks_received": 15,
    "total_bytes": 245760,
    "estimated_duration": 5.5,
    "created_at": 1234567890.123,
    "last_activity": 1234567890.456
  }
]
```

### 5. Cancelar Sessão
```http
DELETE /streaming/cancel-streaming/{session_id}
Authorization: Bearer <token>
```

**Resposta:**
```json
{
  "message": "Sessão de streaming cancelada com sucesso"
}
```

### 6. Listar Áudios do Usuário
```http
GET /streaming/user-audios
Authorization: Bearer <token>
```

**Resposta:**
```json
{
  "status": "success",
  "message": "Áudios encontrados: 2",
  "data": [
    {
      "session_id": "550e8400-e29b-41d4-a716-446655440000",
      "filename": "original_550e8400_1234567890.wav",
      "file_path": "/processed/original_550e8400_1234567890.wav",
      "processed_audio_path": "/processed/processed_550e8400_1234567890.wav",
      "file_size": 245760,
      "status": "processed",
      "created_at": 1234567890.123,
      "processing_completed_at": 1234567890.456,
      "chunks_count": 15,
      "metadata": {
        "sample_rate": 44100,
        "channels": 1,
        "bit_depth": 16
      }
    }
  ]
}
```

### 7. Webhook para Áudio Processado
```http
POST /streaming/webhook/processed-audio
Content-Type: application/json

{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
  "chunk_data": "base64_encoded_audio_data",
  "chunk_index": 0,
  "processing_time": 1.5,
  "timestamp": 1234567890.123
}
```

**Resposta:**
```json
{
  "status": "success",
  "message": "Chunk processado recebido"
}
```

## 🔌 WebSocket

### Conexão
```
ws://localhost:5000/streaming/ws/{session_id}?token={jwt_token}
```

### Tipos de Mensagens

#### Do Frontend para API

**1. Chunk de Áudio**
```json
{
  "type": "audio_chunk",
  "chunk_data": "base64_encoded_audio_data",
  "chunk_index": 0,
  "sample_rate": 44100,
  "channels": 1,
  "bit_depth": 16
}
```

**2. Finalizar Streaming**
```json
{
  "type": "end_streaming"
}
```

**3. Ping**
```json
{
  "type": "ping"
}
```

#### Da API para Frontend

**1. Conexão Estabelecida**
```json
{
  "type": "connection_established",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "user_id": "user123",
  "timestamp": 1234567890.123,
  "message": "Conexão WebSocket estabelecida"
}
```

**2. Chunk Recebido**
```json
{
  "type": "chunk_received",
  "chunk_index": 0,
  "chunks_received": 1,
  "total_bytes": 1024,
  "timestamp": 1234567890.123
}
```

**3. Streaming Finalizado**
```json
{
  "type": "streaming_completed",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Streaming finalizado, iniciando processamento...",
  "total_chunks": 15,
  "total_bytes": 245760,
  "timestamp": 1234567890.123
}
```

**4. Processamento Iniciado**
```json
{
  "type": "processing_started",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "message": "Áudio enviado para processamento de IA",
  "timestamp": 1234567890.123
}
```

**5. Processamento Concluído**
```json
{
  "type": "processing_completed",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "processed_audio_path": "/processed/processed_550e8400_1234567890.wav",
  "message": "Áudio processado com sucesso",
  "timestamp": 1234567890.123
}
```

**6. Chunk Processado**
```json
{
  "type": "processed_chunk",
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "chunk_data": "base64_encoded_processed_audio_data",
  "chunk_index": 0,
  "processing_time": 1.5,
  "timestamp": 1234567890.123
}
```

**7. Erro**
```json
{
  "type": "error",
  "message": "Descrição do erro",
  "timestamp": 1234567890.123
}
```

**8. Pong**
```json
{
  "type": "pong",
  "timestamp": 1234567890.123
}
```

## 📊 Modelos de Dados

### StreamingSession
```json
{
  "session_id": "string",
  "user_id": "string",
  "status": "created|connected|processing|processed|cancelled",
  "started_at": "float",
  "chunks_received": "integer",
  "total_bytes": "integer",
  "estimated_duration": "float",
  "created_at": "float",
  "last_activity": "float"
}
```

### AudioChunkMessage
```json
{
  "type": "string",
  "session_id": "string",
  "chunk_data": "string",
  "chunk_index": "integer",
  "sample_rate": "integer",
  "channels": "integer",
  "bit_depth": "integer",
  "timestamp": "float"
}
```

### ProcessedAudioChunk
```json
{
  "session_id": "string",
  "user_id": "string",
  "chunk_data": "string",
  "chunk_index": "integer",
  "processing_time": "float",
  "timestamp": "float"
}
```

## ❌ Códigos de Erro

### HTTP Status Codes
- `200` - Sucesso
- `400` - Requisição inválida
- `401` - Não autorizado
- `404` - Não encontrado
- `500` - Erro interno do servidor

### WebSocket Error Codes
- `4001` - Token inválido
- `4002` - Sessão não encontrada
- `4003` - Erro de processamento

## 💡 Exemplos de Uso

### JavaScript (Frontend)
```javascript
// 1. Obter token
const response = await fetch('/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'user', password: 'pass' })
});
const { access_token } = await response.json();

// 2. Iniciar sessão
const sessionResponse = await fetch('/streaming/start-streaming', {
  headers: { 'Authorization': `Bearer ${access_token}` }
});
const { session_id } = await sessionResponse.json();

// 3. Conectar WebSocket
const ws = new WebSocket(`ws://localhost:5000/streaming/ws/${session_id}?token=${access_token}`);

ws.onopen = () => {
  console.log('Conectado ao WebSocket');
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log('Mensagem recebida:', message);
};

// 4. Enviar chunk de áudio
const audioChunk = {
  type: 'audio_chunk',
  chunk_data: base64AudioData,
  chunk_index: 0,
  sample_rate: 44100,
  channels: 1,
  bit_depth: 16
};
ws.send(JSON.stringify(audioChunk));

// 5. Finalizar streaming
ws.send(JSON.stringify({ type: 'end_streaming' }));
```

### Python (Microserviço)
```python
import requests
import base64

# Enviar áudio para processamento
def process_audio(session_id, user_id, audio_data):
    url = f"http://localhost:5000/streaming/webhook/processed-audio"
    
    # Simular processamento
    processed_data = process_with_ai(audio_data)
    
    # Enviar chunk processado
    chunk_data = {
        "session_id": session_id,
        "user_id": user_id,
        "chunk_data": base64.b64encode(processed_data).decode(),
        "chunk_index": 0,
        "processing_time": 1.5,
        "timestamp": time.time()
    }
    
    response = requests.post(url, json=chunk_data)
    return response.json()
```

---

**CalmWave API** - Documentação Completa v1.0.0
