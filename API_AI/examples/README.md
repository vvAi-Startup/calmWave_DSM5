# CalmWave API - Exemplos de Teste

## Arquivo HTML de Teste

O arquivo `streaming_example.html` é um frontend de teste completo para a API CalmWave que permite:

### Funcionalidades

1. **Registro de Usuário**: Criar uma nova conta
2. **Login**: Autenticar com credenciais existentes
3. **Streaming de Áudio**: Gravar e enviar áudio em tempo real via WebSocket
4. **Processamento em Tempo Real**: Receber chunks processados de volta
5. **Reprodução**: Ouvir o áudio processado

### Como Usar

1. **Inicie a API**:
   ```bash
   cd API_gateway
   python run_dev.py
   ```

2. **Abra o arquivo HTML**:
   - Abra `streaming_example.html` em um navegador
   - Ou sirva via servidor HTTP local

3. **Configure a conexão**:
   - URL da API: `http://localhost:5000` (padrão)
   - Email: `teste@calmwave.com` (padrão)
   - Senha: `teste123` (padrão)
   - Nome: `Usuário Teste` (para registro)

4. **Teste o fluxo**:
   - Clique em "Registrar" para criar um usuário
   - Ou clique em "Conectar" se já tiver uma conta
   - Clique em "Iniciar Gravação" para começar o streaming
   - Fale no microfone
   - Clique em "Parar Gravação" para finalizar
   - O áudio processado será reproduzido automaticamente

### Características Técnicas

- **WebSocket**: Comunicação em tempo real com a API
- **MediaRecorder API**: Captura de áudio do navegador
- **Chunks de 100ms**: Envio de dados em pequenos pedaços
- **Base64 Encoding**: Codificação dos dados de áudio
- **Ordenação de Chunks**: Recebimento ordenado dos chunks processados
- **Reprodução Automática**: Combina e reproduz o áudio processado

### Compatibilidade

- **Navegadores**: Chrome, Firefox, Safari, Edge (versões recentes)
- **HTTPS**: Necessário para acesso ao microfone em produção
- **WebSocket**: Suporte nativo nos navegadores modernos

### Estrutura da API Testada

- `POST /auth/register` - Registro de usuário
- `POST /auth/login` - Login de usuário
- `POST /streaming/start-streaming` - Iniciar sessão de streaming
- `WebSocket /streaming/ws/{session_id}?token={token}` - Conexão WebSocket
- `POST /streaming/webhook/processed-audio` - Webhook para chunks processados

### Logs e Debug

O arquivo HTML inclui um sistema de logs completo que mostra:
- Status da conexão
- Chunks enviados e recebidos
- Erros e avisos
- Progresso do processamento

### Notas Importantes

- Este é um arquivo de **teste apenas**
- Não deve ser usado em produção
- Requer a API rodando localmente
- Testa toda a funcionalidade de streaming em tempo real
