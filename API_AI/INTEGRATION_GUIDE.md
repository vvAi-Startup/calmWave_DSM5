# CalmWave API - Guia de Integração

## 📖 Índice

1. [Visão Geral](#visão-geral)
2. [Integração Frontend](#integração-frontend)
3. [Integração Microserviço de IA](#integração-microserviço-de-ia)
4. [Fluxo Completo](#fluxo-completo)
5. [Mapeamento e Ordenação](#mapeamento-e-ordenação)
6. [Tratamento de Erros](#tratamento-de-erros)
7. [Boas Práticas](#boas-práticas)
8. [Troubleshooting](#troubleshooting)

## 🔍 Visão Geral

Este guia fornece instruções detalhadas para integrar frontend e microserviços com a CalmWave API para **streaming de áudio em tempo real**.

### Arquitetura de Streaming em Tempo Real
```
Frontend ←→ CalmWave API ←→ Microserviço de IA
    ↓           ↓              ↓
  WebSocket   WebSocket      Webhook
    ↓           ↓              ↓
  Chunks     Chunks        Chunks
  Áudio      Processados   Processados
```

### 🚀 **STREAMING EM TEMPO REAL**
- **Frontend** envia chunks de áudio continuamente
- **API** processa chunks individualmente
- **IA** retorna chunks limpos em tempo real
- **Frontend** recebe áudio processado instantaneamente

## 🖥️ Integração Frontend

### 1. Configuração Inicial

```javascript
class CalmWaveClient {
  constructor(baseUrl = 'http://localhost:5000') {
    this.baseUrl = baseUrl;
    this.wsUrl = baseUrl.replace('http', 'ws');
    this.token = null;
    this.ws = null;
    this.sessionId = null;
  }

  // Autenticação
  async login(email, password) {
    const response = await fetch(`${this.baseUrl}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password })
    });
    
    if (!response.ok) {
      throw new Error('Falha na autenticação');
    }
    
    const data = await response.json();
    this.token = data.token;
    return data;
  }

  // Iniciar sessão de streaming
  async startStreaming() {
    const response = await fetch(`${this.baseUrl}/streaming/start-streaming`, {
      headers: { 'Authorization': `Bearer ${this.token}` }
    });
    
    if (!response.ok) {
      throw new Error('Falha ao iniciar sessão');
    }
    
    const data = await response.json();
    this.sessionId = data.session_id;
    return data;
  }
}
```

### 2. Conexão WebSocket

```javascript
class AudioStreamer extends CalmWaveClient {
  constructor() {
    super();
    this.isRecording = false;
    this.chunkIndex = 0;
    this.mediaRecorder = null;
    this.audioChunks = [];
  }

  // Conectar ao WebSocket
  connectWebSocket() {
    if (!this.sessionId || !this.token) {
      throw new Error('Sessão não iniciada ou token inválido');
    }

    this.ws = new WebSocket(
      `${this.wsUrl}/streaming/ws/${this.sessionId}?token=${this.token}`
    );

    this.ws.onopen = () => {
      console.log('WebSocket conectado');
      this.onConnectionEstablished();
    };

    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.handleMessage(message);
    };

    this.ws.onclose = () => {
      console.log('WebSocket desconectado');
      this.onConnectionClosed();
    };

    this.ws.onerror = (error) => {
      console.error('Erro no WebSocket:', error);
      this.onError(error);
    };
  }

  // Manipular mensagens recebidas
  handleMessage(message) {
    switch (message.type) {
      case 'connection_established':
        console.log('Conexão estabelecida:', message);
        break;
        
      case 'chunk_received':
        console.log(`Chunk ${message.chunk_index} recebido`);
        break;
        
      case 'streaming_completed':
        console.log('Streaming finalizado');
        break;
        
      case 'processing_started':
        console.log('Processamento iniciado');
        break;
        
      case 'processing_completed':
        console.log('Processamento concluído:', message.processed_audio_path);
        break;
        
      case 'processed_chunk':
        this.handleProcessedChunk(message);
        break;
        
      case 'error':
        console.error('Erro:', message.message);
        break;
        
      default:
        console.log('Mensagem desconhecida:', message);
    }
  }

  // Manipular chunk processado
  handleProcessedChunk(message) {
    // Decodificar áudio processado
    const audioData = atob(message.chunk_data);
    const audioBuffer = new ArrayBuffer(audioData.length);
    const view = new Uint8Array(audioBuffer);
    
    for (let i = 0; i < audioData.length; i++) {
      view[i] = audioData.charCodeAt(i);
    }
    
    // Reproduzir áudio processado
    this.playProcessedAudio(audioBuffer);
  }
}
```

### 3. Gravação de Áudio

```javascript
class AudioRecorder extends AudioStreamer {
  // Iniciar gravação
  async startRecording() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          sampleRate: 44100,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true
        }
      });

      this.mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus'
      });

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.sendAudioChunk(event.data);
        }
      };

      this.mediaRecorder.start(100); // Chunks de 100ms
      this.isRecording = true;
      
    } catch (error) {
      console.error('Erro ao iniciar gravação:', error);
      throw error;
    }
  }

  // Parar gravação
  stopRecording() {
    if (this.mediaRecorder && this.isRecording) {
      this.mediaRecorder.stop();
      this.isRecording = false;
      
      // Finalizar streaming
      this.ws.send(JSON.stringify({ type: 'end_streaming' }));
    }
  }

  // Enviar chunk de áudio
  async sendAudioChunk(audioBlob) {
    const arrayBuffer = await audioBlob.arrayBuffer();
    const base64 = btoa(String.fromCharCode(...new Uint8Array(arrayBuffer)));
    
    const message = {
      type: 'audio_chunk',
      chunk_data: base64,
      chunk_index: this.chunkIndex++,
      sample_rate: 44100,
      channels: 1,
      bit_depth: 16
    };

    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    }
  }

  // Reproduzir áudio processado
  playProcessedAudio(audioBuffer) {
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    audioContext.decodeAudioData(audioBuffer).then(decodedData => {
      const source = audioContext.createBufferSource();
      source.buffer = decodedData;
      source.connect(audioContext.destination);
      source.start();
    });
  }
}
```

### 4. Exemplo de Uso Completo

```javascript
// Uso do cliente
async function exemploCompleto() {
  const client = new AudioRecorder();
  
  try {
    // 1. Autenticar
    await client.login('usuario', 'senha');
    
    // 2. Iniciar sessão
    await client.startStreaming();
    
    // 3. Conectar WebSocket
    client.connectWebSocket();
    
    // 4. Iniciar gravação
    await client.startRecording();
    
    // 5. Parar gravação após 10 segundos
    setTimeout(() => {
      client.stopRecording();
    }, 10000);
    
  } catch (error) {
    console.error('Erro:', error);
  }
}
```

## 🤖 Integração Microserviço de IA

### 1. Configuração do Webhook

```python
from fastapi import FastAPI, HTTPException
import requests
import base64
import time
import logging

app = FastAPI()
logger = logging.getLogger(__name__)

# Configurações
CALMWAVE_API_URL = "http://localhost:5000"
WEBHOOK_ENDPOINT = "/streaming/webhook/processed-audio"

class CalmWaveIntegration:
    def __init__(self):
        self.api_url = CALMWAVE_API_URL
        self.webhook_url = f"{self.api_url}{WEBHOOK_ENDPOINT}"
    
    def process_audio(self, session_id: str, user_id: str, audio_data: bytes):
        """
        Processa áudio e envia chunks processados via webhook
        """
        try:
            # Simular processamento de IA
            processed_chunks = self.simulate_ai_processing(audio_data)
            
            # Enviar cada chunk processado
            for i, chunk in enumerate(processed_chunks):
                self.send_processed_chunk(session_id, user_id, chunk, i)
                
        except Exception as e:
            logger.error(f"Erro ao processar áudio: {e}")
            raise
    
    def simulate_ai_processing(self, audio_data: bytes) -> list:
        """
        Simula processamento de IA (remover ruído, etc.)
        """
        # Aqui você implementaria seu algoritmo de IA
        # Por exemplo, usando bibliotecas como librosa, scipy, etc.
        
        # Simulação: dividir áudio em chunks menores
        chunk_size = len(audio_data) // 10
        chunks = []
        
        for i in range(0, len(audio_data), chunk_size):
            chunk = audio_data[i:i + chunk_size]
            # Simular processamento (aqui você aplicaria seu algoritmo)
            processed_chunk = self.apply_noise_reduction(chunk)
            chunks.append(processed_chunk)
        
        return chunks
    
    def apply_noise_reduction(self, audio_chunk: bytes) -> bytes:
        """
        Aplica redução de ruído (implementar seu algoritmo)
        """
        # Exemplo simples: apenas retorna o chunk original
        # Em produção, implemente seu algoritmo de IA aqui
        return audio_chunk
    
    def send_processed_chunk(self, session_id: str, user_id: str, 
                           chunk_data: bytes, chunk_index: int):
        """
        Envia chunk processado via webhook
        """
        try:
            payload = {
                "session_id": session_id,
                "user_id": user_id,
                "chunk_data": base64.b64encode(chunk_data).decode(),
                "chunk_index": chunk_index,
                "processing_time": 1.5,  # Tempo de processamento
                "timestamp": time.time()
            }
            
            response = requests.post(self.webhook_url, json=payload)
            response.raise_for_status()
            
            logger.info(f"Chunk {chunk_index} enviado para sessão {session_id}")
            
        except Exception as e:
            logger.error(f"Erro ao enviar chunk: {e}")
            raise

# Instância global
calmwave = CalmWaveIntegration()

@app.post("/audio/denoise")
async def denoise_audio(
    session_id: str,
    user_id: str,
    audio_file: UploadFile = File(...)
):
    """
    Endpoint para receber áudio e processar
    """
    try:
        # Ler dados do áudio
        audio_data = await audio_file.read()
        
        # Processar áudio
        calmwave.process_audio(session_id, user_id, audio_data)
        
        return {
            "status": "success",
            "message": "Áudio processado com sucesso",
            "processed_audio_path": f"/processed/{session_id}_processed.wav"
        }
        
    except Exception as e:
        logger.error(f"Erro no processamento: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

### 2. Exemplo com Librosa (Processamento Real)

```python
import librosa
import numpy as np
import soundfile as sf
from scipy import signal

class AdvancedAudioProcessor:
    def __init__(self):
        self.sample_rate = 44100
    
    def process_audio_with_librosa(self, audio_data: bytes) -> list:
        """
        Processamento avançado com librosa
        """
        # Converter bytes para array numpy
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        
        # Normalizar
        audio_normalized = audio_array.astype(np.float32) / 32768.0
        
        # Aplicar redução de ruído
        denoised_audio = self.apply_spectral_subtraction(audio_normalized)
        
        # Dividir em chunks
        chunk_size = int(self.sample_rate * 0.1)  # 100ms chunks
        chunks = []
        
        for i in range(0, len(denoised_audio), chunk_size):
            chunk = denoised_audio[i:i + chunk_size]
            if len(chunk) > 0:
                # Converter de volta para bytes
                chunk_bytes = (chunk * 32768.0).astype(np.int16).tobytes()
                chunks.append(chunk_bytes)
        
        return chunks
    
    def apply_spectral_subtraction(self, audio: np.ndarray) -> np.ndarray:
        """
        Aplica subtração espectral para redução de ruído
        """
        # Implementar algoritmo de subtração espectral
        # Este é um exemplo simplificado
        
        # FFT
        fft = np.fft.fft(audio)
        
        # Aplicar filtro (exemplo simples)
        magnitude = np.abs(fft)
        phase = np.angle(fft)
        
        # Reduzir magnitudes baixas (ruído)
        threshold = np.mean(magnitude) * 0.1
        magnitude[magnitude < threshold] *= 0.1
        
        # Reconstruir sinal
        denoised_fft = magnitude * np.exp(1j * phase)
        denoised_audio = np.real(np.fft.ifft(denoised_fft))
        
        return denoised_audio
```

## 🗺️ Mapeamento e Ordenação

### ✅ **Mapeamento de Usuário**
- Cada **session_id** é vinculado a um **user_id** específico
- Token JWT garante que apenas o usuário correto acesse sua sessão
- Múltiplas sessões por usuário são suportadas

### 🔢 **Sistema de Ordenação de Chunks**
A API implementa um sistema robusto de ordenação:

```javascript
// Frontend envia chunks com índice sequencial
{
  "type": "audio_chunk",
  "chunk_data": "base64_audio_data",
  "chunk_index": 0,  // ← Índice sequencial
  "sample_rate": 44100,
  "channels": 1,
  "bit_depth": 16
}
```

**Como funciona:**
1. **Frontend** envia chunks com `chunk_index` sequencial (0, 1, 2, 3...)
2. **API** armazena chunks processados em buffer ordenado
3. **Sistema de ordenação** garante que chunks sejam enviados na ordem correta
4. **Frontend** recebe chunks processados na sequência exata

### 🎯 **Garantias do Sistema**
- ✅ **Mapeamento correto**: Cada chunk é associado ao usuário correto
- ✅ **Ordenação garantida**: Chunks chegam na ordem correta
- ✅ **Streaming em tempo real**: Processamento individual de chunks
- ✅ **Múltiplas sessões**: Suporte a várias sessões simultâneas por usuário

## 🔄 Fluxo Completo de Streaming em Tempo Real

### 1. Sequência de Eventos

```mermaid
sequenceDiagram
    participant F as Frontend
    participant A as CalmWave API
    participant M as Microserviço IA
    
    F->>A: POST /auth/login
    A-->>F: JWT Token
    
    F->>A: POST /streaming/start-streaming
    A-->>F: session_id
    
    F->>A: WebSocket Connect
    A-->>F: connection_established
    
    Note over F,M: STREAMING EM TEMPO REAL
    
    loop Gravação Contínua (10+ minutos)
        F->>A: audio_chunk (chunk N)
        A->>M: POST /audio/denoise-chunk
        A-->>F: chunk_received
        
        M->>A: POST /webhook/processed-audio
        A-->>F: processed_chunk (chunk N)
    end
    
    F->>A: end_streaming
    A-->>F: streaming_completed
```

### 2. Estados da Sessão

```
created → connected → streaming → processed
   ↓         ↓           ↓
cancelled  cancelled  cancelled
```

### 3. Endpoints Atualizados

#### 🖥️ **Frontend → API**
- **WebSocket**: `ws://localhost:5000/streaming/ws/{session_id}?token={jwt_token}`
- **Iniciar Sessão**: `POST /streaming/start-streaming`
- **Status**: `GET /streaming/streaming-status/{session_id}`
- **Cancelar**: `DELETE /streaming/cancel-streaming/{session_id}`

#### 🤖 **API → Microserviço IA**
- **Chunks Individuais**: `POST /audio/denoise-chunk` (NOVO - streaming em tempo real)
- **Áudio Completo**: `POST /audio/denoise` (legado)

#### 🔄 **Microserviço IA → API**
- **Webhook**: `POST /streaming/webhook/processed-audio`

## ❌ Tratamento de Erros

### 1. Frontend

```javascript
class ErrorHandler {
  static handleWebSocketError(error) {
    switch (error.code) {
      case 4001:
        console.error('Token inválido - reconectar');
        this.reconnect();
        break;
      case 4002:
        console.error('Sessão não encontrada');
        this.restartSession();
        break;
      case 4003:
        console.error('Erro de processamento');
        this.retryProcessing();
        break;
      default:
        console.error('Erro desconhecido:', error);
    }
  }
  
  static async reconnect() {
    // Implementar lógica de reconexão
  }
  
  static async restartSession() {
    // Implementar reinício de sessão
  }
  
  static async retryProcessing() {
    // Implementar retry de processamento
  }
}
```

### 2. Microserviço

```python
import time
from functools import wraps

def retry_on_failure(max_retries=3, delay=1):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
                    logger.warning(f"Tentativa {attempt + 1} falhou: {e}")
                    time.sleep(delay * (2 ** attempt))  # Backoff exponencial
            return None
        return wrapper
    return decorator

@retry_on_failure(max_retries=3)
def send_processed_chunk(self, session_id: str, user_id: str, 
                        chunk_data: bytes, chunk_index: int):
    # Implementação com retry automático
    pass
```

## ✅ Boas Práticas

### 1. Frontend
- ✅ Sempre verificar estado do WebSocket antes de enviar
- ✅ Implementar reconexão automática
- ✅ Usar chunks pequenos (100-200ms)
- ✅ Implementar buffer para chunks processados
- ✅ Tratar erros graciosamente

### 2. Microserviço
- ✅ Implementar retry com backoff exponencial
- ✅ Logs detalhados para debugging
- ✅ Validação de dados de entrada
- ✅ Processamento assíncrono
- ✅ Monitoramento de performance

### 3. Geral
- ✅ Usar HTTPS/WSS em produção
- ✅ Implementar rate limiting
- ✅ Monitorar uso de recursos
- ✅ Backup de dados importantes
- ✅ Testes automatizados

## 🔧 Troubleshooting

### Problemas Comuns

**1. WebSocket não conecta**
- Verificar token JWT
- Verificar URL do WebSocket
- Verificar CORS

**2. Chunks não são processados**
- Verificar formato dos dados
- Verificar conexão com microserviço
- Verificar logs do servidor

**3. Áudio processado não chega**
- Verificar webhook endpoint
- Verificar formato do payload
- Verificar logs do microserviço

### Logs Úteis

```bash
# Logs da API
tail -f logs/calmwave.log

# Logs do microserviço
tail -f logs/ai-service.log

# Logs do MongoDB
tail -f logs/mongodb.log
```

---

**CalmWave API** - Guia de Integração v1.0.0
