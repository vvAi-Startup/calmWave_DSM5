# Guia de Streaming de Áudio - CalmWave API

Este documento descreve a implementação do sistema de streaming de áudio em tempo real da CalmWave API.

## Visão Geral

O sistema de streaming permite que clientes enviem áudio em tempo real via WebSocket, processe o áudio com denoising e retorne o resultado processado imediatamente.

## Arquitetura

### Componentes Principais

1. **WebSocket Endpoint** (`/ws/audio-streaming`)
   - Gerencia conexões WebSocket
   - Recebe chunks de áudio
   - Envia respostas processadas

2. **AudioStreamingService**
   - Processa chunks de áudio
   - Gerencia sessões de streaming
   - Aplica denoising em tempo real

3. **ConnectionManager**
   - Gerencia conexões WebSocket ativas
   - Envia mensagens para clientes específicos

## Protocolo WebSocket

### Tipos de Mensagem

#### 1. Conexão Estabelecida
```json
{
  "type": "connection_established",
  "message": "Conexão WebSocket estabelecida com sucesso",
  "timestamp": 1234567890.123
}
```

#### 2. Iniciar Sessão
```json
{
  "type": "start_session",
  "session_id": "session_1234567890_abc123"
}
```

#### 3. Chunk de Áudio
```json
{
  "type": "audio_chunk",
  "session_id": "session_1234567890_abc123",
  "chunk_id": "session_1234567890_abc123_chunk_0",
  "audio_data": "base64_encoded_audio_data",
  "timestamp": 1234567890.123,
  "is_final": false
}
```

#### 4. Áudio Processado
```json
{
  "type": "audio_processed",
  "chunk_id": "session_1234567890_abc123_chunk_0",
  "processed_audio_data": "base64_encoded_processed_audio",
  "timestamp": 1234567890.123,
  "is_final": false,
  "status": "completed",
  "message": "Áudio processado com sucesso"
}
```

#### 5. Parar Sessão
```json
{
  "type": "stop_session",
  "session_id": "session_1234567890_abc123"
}
```

#### 6. Ping/Pong
```json
{
  "type": "ping"
}
```
```json
{
  "type": "pong",
  "timestamp": 1234567890.123
}
```

## Fluxo de Processamento

1. **Conexão**: Cliente conecta via WebSocket
2. **Sessão**: Cliente inicia uma sessão de streaming
3. **Chunks**: Cliente envia chunks de áudio em base64
4. **Processamento**: Servidor processa chunks em buffer
5. **Resposta**: Servidor envia áudio processado de volta
6. **Finalização**: Cliente para a sessão

## Endpoints REST

### Listar Sessões Ativas
```
GET /api/v1/streaming/sessions
```

### Status de Sessão
```
GET /api/v1/streaming/sessions/{session_id}
```

### Limpar Sessão
```
DELETE /api/v1/streaming/sessions/{session_id}
```

### Limpar Sessões Antigas
```
POST /api/v1/streaming/cleanup
```

## Configuração

### Variáveis de Ambiente
```env
# Configurações do servidor
HOST=0.0.0.0
PORT=8000
DEBUG=true

# Configurações de áudio
PROCESSED_FOLDER=processed
TEMP_FOLDER=temp_wavs
UPLOAD_FOLDER=uploads

# Configurações do modelo
MODEL_PATH=best_denoiser_model.pth
```

### Dependências
```txt
fastapi>=0.104.1
uvicorn[standard]>=0.24.0
websockets>=12.0
asyncio-mqtt>=0.16.1
```

## Execução

### Desenvolvimento
```bash
python run.py
```

### Produção
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## Monitoramento

### Logs
O sistema gera logs detalhados para:
- Conexões WebSocket
- Processamento de chunks
- Erros de processamento
- Limpeza de sessões

### Métricas
- Número de sessões ativas
- Chunks processados por sessão
- Tempo de processamento
- Taxa de erro

## Troubleshooting

### Problemas Comuns

1. **Conexão WebSocket Falha**
   - Verificar se o servidor está rodando
   - Confirmar configuração de CORS
   - Verificar firewall/proxy

2. **Processamento Lento**
   - Verificar recursos do servidor
   - Otimizar tamanho dos chunks
   - Verificar status do modelo de denoising

3. **Erro de Memória**
   - Implementar limpeza automática de sessões
   - Reduzir tamanho do buffer
   - Monitorar uso de memória

### Logs de Debug
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Segurança

### Considerações
- Validação de dados de entrada
- Limite de tamanho de chunks
- Timeout de sessões
- Rate limiting

### Implementações Futuras
- Autenticação WebSocket
- Criptografia de dados
- Validação de origem
- Logs de auditoria

## Performance

### Otimizações
- Processamento assíncrono
- Buffer de chunks
- Limpeza automática
- Cache de modelo

### Benchmarks
- Latência: < 100ms por chunk
- Throughput: 10+ sessões simultâneas
- Memória: < 100MB por sessão ativa

## Exemplo de Cliente

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/audio-streaming');

ws.onopen = () => {
  // Iniciar sessão
  ws.send(JSON.stringify({
    type: 'start_session',
    session_id: 'session_123'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  if (data.type === 'audio_processed') {
    // Processar áudio retornado
    console.log('Áudio processado:', data);
  }
};

// Enviar chunk de áudio
ws.send(JSON.stringify({
  type: 'audio_chunk',
  session_id: 'session_123',
  chunk_id: 'chunk_1',
  audio_data: 'base64_audio_data',
  is_final: false
}));
```
