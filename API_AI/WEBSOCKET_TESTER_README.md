# 🎤 WebSocket Audio Tester - CalmWave

Interface gráfica desenvolvida com **tkinter** para testar a funcionalidade de streaming de áudio em tempo real via WebSocket da API CalmWave.

## 🚀 Como usar

##### 🔧 **Correção: Sample Rate e Qualidade de Voz**

### **Problema identificado:**
- **Voz fina/acelerada:** Modelo IA usa 16kHz, cliente enviava 44kHz
- **Incompatibilidade de formato:** Sample rate incorreto alterava tom/velocidade
- **Perda de naturalidade:** Voz soava artificial após processamento

### **Solução implementada:**
- **16kHz como padrão** - alinhado com modelo IA
- **Conversão automática** - se usar outro sample rate, converte temporariamente
- **Preservação do formato original** - mantém sample rate do cliente no resultado
- **Indicadores visuais** - mostra se está otimizado ou requer conversão

### **Benefícios:**
- ✅ **Voz natural preservada** - tom e velocidade corretos
- ✅ **Qualidade IA otimizada** - modelo funciona no sample rate nativo
- ✅ **Flexibilidade total** - aceita qualquer sample rate com conversão automática
- ✅ **Feedback visual** - usuário sabe quando está otimizado

## 🔧 **Otimização: Formato WAV Nativo**

### **Problema anterior:**
- Conversões desnecessárias (WebM → WAV)
- Perda de qualidade nas conversões
- Dependência de FFmpeg
- Overhead de processamento

### **Solução WAV nativa:**
- **WAV direto** - cliente gera WAV 16-bit PCM padrão
- **Zero conversões** - servidor processa WAV diretamente
- **Validação automática** - verifica integridade do formato
- **Compatibilidade máxima** - formato universal

### **Benefícios:**
- ✅ **Qualidade preservada** - sem perdas na conversão
- ✅ **Performance superior** - menos processamento
- ✅ **Compatibilidade total** - WAV é padrão universal
- ✅ **Debug simplificado** - formato conhecido e validável

## 🔧 **Melhoria: Chunks de 5 Segundos**

### **Problema com chunks pequenos:**
- Chunks de 23ms (1024 samples) geram chiado
- Pouco contexto para processamento de IA
- Muitas mensagens WebSocket

### **Solução implementada:**
- **Chunks de 5 segundos** (220.500 samples a 44100Hz)
- **Buffer inteligente** acumula áudio antes de enviar
- **Melhor qualidade** para processamento de denoising
- **Menos overhead** de rede

### **Benefícios:**
- ✅ **Áudio mais limpo** - sem fragmentação
- ✅ **Melhor IA** - mais contexto para processamento  
- ✅ **Menos tráfego** - chunks maiores e menos frequentes
- ✅ **Qualidade superior** - áudio contínuo de 5 segundosI CalmWave**
```bash
python run.py
```
A API deve estar rodando em `http://localhost:5000`

### 2. **Executar o testador**
```bash
python websocket_audio_tester.py
```

### 3. **Testar a funcionalidade**

1. **Conectar ao WebSocket:**
   - URL padrão: `ws://localhost:5000/api/v1/streaming/ws/audio-streaming`
   - Clique em "🔌 Conectar"
   - Aguarde a confirmação de conexão

2. **Configurar áudio:**
   - **Sample Rate:** 44100 Hz (recomendado)
   - **Chunk Duration:** 5.0 segundos (recomendado)

3. **Testar streaming:**
   - Clique em "🔴 Iniciar Gravação"
   - Fale no microfone por alguns segundos
   - Observe os chunks sendo enviados no log
   - **Para reprodução em tempo real:** Clique em "📻 Reprodução Live"
   - Continue falando e ouça o áudio processado sendo reproduzido conforme chega
   - Clique em "⏹️ Parar Gravação"
   - **Para ouvir o áudio completo:** Clique em "▶️ Reproduzir Final"
   - **Para salvar:** Clique em "💾 Salvar Final"

## 🔧 Funcionalidades

### 🎯 **Interface Principal**
- **Conexão WebSocket:** Conecta/desconecta do servidor
- **Status em tempo real:** Mostra estado da conexão e sessão
- **Configuração de áudio:** Ajusta sample rate e chunk size
- **Log detalhado:** Registra todas as operações e mensagens

### 🎤 **Captura de Áudio (Otimizado WAV)**
- **Gravação em tempo real:** Captura áudio do microfone
- **Chunks de 5 segundos:** Acumula 5 segundos de áudio antes de enviar
- **Formato WAV nativo:** Gera WAV 16-bit PCM padrão
- **Validação automática:** Verifica integridade do formato WAV
- **Zero conversões:** Servidor processa WAV diretamente
- **Base64 encoding:** Codifica áudio para transmissão JSON

### 🌐 **WebSocket**
- **Conexão assíncrona:** Mantém conexão persistente
- **Protocolo completo:** Implementa todo o protocolo da API
- **Tratamento de erros:** Captura e exibe erros de conexão
- **Mensagens estruturadas:** JSON para comunicação

### 🎵 **Processamento e Reprodução**
- **Envio de chunks:** Stream de áudio em tempo real (5s por chunk)
- **Recebimento processado:** Recebe áudio com denoising aplicado
- **📻 Reprodução Live:** Como streaming - reproduz conforme processado
- **▶️ Reprodução Final:** Reproduz todo o áudio processado em sequência
- **💾 Salvamento:** Salva o áudio final processado em arquivo WAV
- **Buffer inteligente:** Gerencia fila de reprodução em tempo real

## 📊 **Protocolo WebSocket**

### **Mensagens enviadas pelo cliente:**

1. **Início de sessão:**
```json
{
    "type": "start_session",
    "session_id": "uuid-da-sessao"
}
```

2. **Chunk de áudio:**
```json
{
    "type": "audio_chunk",
    "session_id": "uuid-da-sessao", 
    "chunk_id": "chunk_1",
    "audio_data": "base64-encoded-wav-data",
    "is_final": false
}
```

3. **Fim de sessão:**
```json
{
    "type": "stop_session",
    "session_id": "uuid-da-sessao"
}
```

### **Mensagens recebidas do servidor:**

1. **Conexão estabelecida:**
```json
{
    "type": "connection_established",
    "message": "Conexão WebSocket estabelecida com sucesso"
}
```

2. **Áudio processado:**
```json
{
    "type": "audio_processed",
    "session_id": "uuid-da-sessao",
    "processed_audio_data": "base64-encoded-processed-audio",
    "status": "success"
}
```

3. **Erro:**
```json
{
    "type": "error",
    "message": "Descrição do erro"
}
```

## 🛠️ **Dependências**

```bash
pip install websockets sounddevice numpy
```

- **websockets:** Cliente WebSocket assíncrono
- **sounddevice:** Captura e reprodução de áudio
- **numpy:** Processamento de arrays de áudio
- **tkinter:** Interface gráfica (nativo do Python)

## 🐛 **Troubleshooting**

### **Problema: "websockets não está instalado"**
```bash
pip install websockets
```

### **Problema: "Biblioteca de áudio não disponível"**
```bash
pip install sounddevice
# ou alternativemente
pip install pyaudio
```

### **Problema: "Erro de conexão WebSocket"**
- Verifique se a API está rodando
- Confirme a URL: `ws://localhost:5000/api/v1/streaming/ws/audio-streaming`
- Verifique firewall/antivirus

### **Problema: "Voz fina/acelerada após processamento"**
- **Causa:** Sample rate incompatível com modelo IA (16kHz)
- **Solução:** Use Sample Rate 16000Hz na interface
- **Alternativa:** Outros sample rates são convertidos automaticamente
- **Verificação:** Observe indicador "IA OTIMIZADO" vs "CONVERSÃO AUTOMÁTICA"

### **Problema: "Sem permissão de microfone"**
- No Windows: Configurações > Privacidade > Microfone
- Permita acesso ao Python/aplicação

### **Problema: "Áudio não reproduz"**
- Verifique se há alto-falantes/fones conectados
- Use 16000Hz para melhor compatibilidade
- Verifique configurações de áudio do sistema

## 📈 **Testando Performance**

### **Métricas a observar:**
- **Latência de envio:** Tempo entre captura e envio
- **Taxa de chunks:** Chunks por segundo enviados
- **Taxa de processamento:** Chunks processados retornados
- **Qualidade do áudio:** Compare original vs processado

### **Configurações recomendadas:**
- **🥇 IA Otimizado:** Sample Rate 16000Hz, Chunk Duration 5.0s (RECOMENDADO)
- **🔄 Conversão Automática:** Sample Rate 44100Hz, Chunk Duration 5.0s  
- **⚡ Teste rápido:** Sample Rate 16000Hz, Chunk Duration 2.0s
- **🎵 Alta fidelidade:** Sample Rate 44100Hz, Chunk Duration 10.0s

## 🧪 **Testes e Validação**

### **Botão "🧪 Testar WAV":**
- Gera tom de teste (440Hz por 1 segundo)
- Valida formato WAV gerado
- Verifica cabeçalhos RIFF/WAVE
- Testa reprodução local
- **Use antes de testar WebSocket**

### **Logs de Validação:**
- ✅ **WAV válido** - formato correto detectado
- ⚠️ **Formato inválido** - problema na geração
- 📊 **Métricas detalhadas** - tamanho, duração, formato
- 🔍 **Validação de headers** - RIFF, WAVE, fmt, data

### **Fluxo de Teste Recomendado:**
1. **Teste WAV local:** Clique em "🧪 Testar WAV"
2. **Conecte WebSocket:** Verifique conexão
3. **Ping servidor:** Teste comunicação
4. **Grave áudio:** Monitore logs de validação
5. **Verifique processamento:** Observe respostas do servidor

## � **Sistema de Reprodução Live**

### **Reprodução em Tempo Real:**
O testador agora simula um **streaming ao vivo** onde o áudio processado é reproduzido conforme chega do servidor, como em uma transmissão live.

### **Três Modos de Reprodução:**

1. **📻 Reprodução Live (Streaming)**
   - Reproduz áudio conforme é processado
   - Simula experiência de live streaming
   - Buffer inteligente para sincronização
   - Ative durante a gravação para ouvir em tempo real

2. **▶️ Reprodução Final (Completa)**
   - Reproduz todo o áudio processado em sequência
   - Para reprodução live automaticamente
   - Ideal para revisão completa da sessão

3. **💾 Salvamento Final**
   - Combina todos os chunks em arquivo WAV único
   - Dialog para escolher local de salvamento
   - Preserva qualidade original processada
   - Inclui metadados de duração e tamanho

### **Indicadores Visuais:**
- **🟢 Status Live:** Ativo/Inativo com cores
- **📊 Progress:** Chunks processados vs enviados  
- **🔊 Buffer:** Quantidade na fila de reprodução
- **⚙️ Processamento:** Progresso em tempo real

## �🔧 **Melhoria: Chunks de 5 Segundos**

### **Problema com chunks pequenos:**
- Chunks de 23ms (1024 samples) geram chiado
- Pouco contexto para processamento de IA
- Muitas mensagens WebSocket

### **Solução implementada:**
- **Chunks de 5 segundos** (220.500 samples a 44100Hz)
- **Buffer inteligente** acumula áudio antes de enviar
- **Melhor qualidade** para processamento de denoising
- **Menos overhead** de rede

### **Benefícios:**
- ✅ **Áudio mais limpo** - sem fragmentação
- ✅ **Melhor IA** - mais contexto para processamento  
- ✅ **Menos tráfego** - chunks maiores e menos frequentes
- ✅ **Qualidade superior** - áudio contínuo de 5 segundos

## 🎯 **Casos de Uso**

1. **Teste de conectividade:** Verifica se WebSocket funciona
2. **Teste de latência:** Mede tempo de resposta (agora com chunks de 5s)
3. **Teste de qualidade:** Compara áudio original vs processado
4. **Teste de estabilidade:** Sessões longas de streaming
5. **Debug de protocolo:** Análise de mensagens WebSocket

## 🔄 **Fluxo Completo de Teste**

```
[Microfone] → [Captura] → [WAV] → [Base64] → [WebSocket] 
     ↓
[Servidor] → [Denoising] → [Processamento] → [Base64] → [WebSocket]
     ↓  
[Cliente] → [Decode] → [WAV] → [Reprodução] → [Alto-falantes]
```

Este testador permite validar todo o pipeline de streaming de áudio em tempo real da CalmWave API! 🎉