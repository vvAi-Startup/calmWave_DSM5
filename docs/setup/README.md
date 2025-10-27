# Guia de Instalação e Configuração - CalmWave

Este guia fornece instruções detalhadas para configurar o ambiente de desenvolvimento do projeto CalmWave.

## Índice

1. [Pré-requisitos](#pré-requisitos)
2. [Configuração do Backend (API)](#configuração-do-backend-api)
3. [Configuração do Frontend Mobile](#configuração-do-frontend-mobile)
4. [Configuração da Landing Page](#configuração-da-landing-page)
5. [Configuração do Hardware Arduino](#configuração-do-hardware-arduino)
6. [Configuração do Módulo de IA](#configuração-do-módulo-de-ia)
7. [Docker e Containerização](#docker-e-containerização)
8. [Troubleshooting](#troubleshooting)

---

## Pré-requisitos

### Software Necessário

- **Git**: Controle de versão
  ```bash
  # Verificar instalação
  git --version
  ```

- **Python 3.11+**: Para backend e IA
  ```bash
  # Verificar instalação
  python --version
  # ou
  python3 --version
  ```

- **Node.js 18+**: Para frontend
  ```bash
  # Verificar instalação
  node --version
  npm --version
  ```

- **PostgreSQL 14+**: Banco de dados
  ```bash
  # Verificar instalação
  psql --version
  ```

- **Docker** (opcional): Para containerização
  ```bash
  # Verificar instalação
  docker --version
  docker-compose --version
  ```

### Hardware Recomendado

- **CPU**: Intel i5/AMD Ryzen 5 ou superior
- **RAM**: 8GB mínimo (16GB recomendado)
- **Armazenamento**: 10GB de espaço livre
- **GPU** (opcional): Para treinamento de modelos de IA

---

## Configuração do Backend (API)

### 1. Clone o Repositório

```bash
git clone https://github.com/vvAi-Startup/CalmWave_DSM4.git
cd CalmWave_DSM4/API
```

### 2. Crie um Ambiente Virtual Python

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Instale as Dependências

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Principais dependências:**
- Flask
- Flask-CORS
- Flask-JWT-Extended
- SQLAlchemy
- psycopg2-binary
- librosa
- numpy
- scipy

### 4. Configure o Banco de Dados

```bash
# Criar banco de dados PostgreSQL
createdb calmwave_db

# Ou via psql
psql -U postgres
CREATE DATABASE calmwave_db;
\q
```

### 5. Configure as Variáveis de Ambiente

Crie um arquivo `.env` na raiz do diretório API:

```bash
# .env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here-change-in-production
JWT_SECRET_KEY=your-jwt-secret-key-here

# Database
DATABASE_URL=postgresql://username:password@localhost:5432/calmwave_db

# API Configuration
API_HOST=0.0.0.0
API_PORT=5000

# Audio Processing
MAX_AUDIO_LENGTH=300  # 5 minutos
AUDIO_SAMPLE_RATE=16000
AUDIO_CHUNK_SIZE=1024

# CORS
CORS_ORIGINS=http://localhost:3000,http://localhost:19006
```

### 6. Inicialize o Banco de Dados

```bash
# Executar migrações
python manage.py db init
python manage.py db migrate
python manage.py db upgrade
```

### 7. Execute a API

```bash
# Desenvolvimento
flask run

# Ou
python app.py
```

A API estará disponível em `http://localhost:5000`

### 8. Teste a API

```bash
# Testar endpoint de health check
curl http://localhost:5000/api/health

# Resultado esperado:
# {"status": "ok", "message": "API is running"}
```

---

## Configuração do Frontend Mobile

### 1. Navegue para o Diretório Mobile

```bash
cd CalmWave_DSM4/MOBILE
```

### 2. Instale as Dependências

```bash
# Usando npm
npm install

# Ou usando yarn
yarn install
```

**Principais dependências:**
- React Native
- Expo
- React Navigation
- Axios
- React Native AsyncStorage

### 3. Configure as Variáveis de Ambiente

Crie um arquivo `.env` na raiz do diretório MOBILE:

```bash
# .env
API_URL=http://localhost:5000/api
WEBSOCKET_URL=ws://localhost:5000
```

**Nota:** Para testar em dispositivo físico, substitua `localhost` pelo IP da sua máquina:
```bash
API_URL=http://192.168.1.10:5000/api
```

### 4. Execute o Aplicativo

```bash
# Iniciar Metro Bundler
npm start

# Ou para plataforma específica
npm run android  # Android
npm run ios      # iOS (requer Mac)
npm run web      # Web
```

### 5. Teste no Dispositivo/Emulador

#### Usando Expo Go:
1. Instale o app Expo Go no seu dispositivo
2. Escaneie o QR code exibido no terminal
3. O app será carregado automaticamente

#### Usando Emulador Android:
```bash
# Certifique-se de que o Android Studio está instalado
npm run android
```

#### Usando Simulador iOS (apenas Mac):
```bash
npm run ios
```

---

## Configuração da Landing Page

### 1. Clone o Repositório da Landing Page

```bash
git clone https://github.com/vvAi-Startup/calmwave-landingpage.git
cd calmwave-landingpage
```

### 2. Instale as Dependências

```bash
npm install
```

**Principais dependências:**
- Next.js 15
- React 19
- Tailwind CSS
- Framer Motion

### 3. Execute em Desenvolvimento

```bash
npm run dev
```

A landing page estará disponível em `http://localhost:3000`

### 4. Build para Produção

```bash
# Criar build otimizado
npm run build

# Testar build localmente
npm run start
```

---

## Configuração do Hardware Arduino

### 1. Requisitos de Hardware

- Arduino Uno ou Nano
- Módulo Bluetooth HC-05 ou HC-06
- Microfone analógico (MAX4466, MAX9814, etc.)
- Jumpers e protoboard
- Fonte de alimentação (bateria 9V ou USB)

### 2. Conexões

```
Arduino    →    Bluetooth HC-05
  TX       →    RX
  RX       →    TX
  5V       →    VCC
  GND      →    GND

Arduino    →    Microfone
  A0       →    OUT
  5V       →    VCC
  GND      →    GND
```

### 3. Instale o Arduino IDE

Download: https://www.arduino.cc/en/software

### 4. Carregue o Código

```bash
# Navegue até o diretório Arduino
cd CalmWave_DSM4/Arduino

# Abra o arquivo .ino no Arduino IDE
# Selecione a placa correta (Tools > Board)
# Selecione a porta correta (Tools > Port)
# Faça upload do código
```

### 5. Configure o Módulo Bluetooth

```cpp
// Comandos AT para configurar HC-05
AT+NAME=CalmWave
AT+PSWD=1234
AT+UART=9600,0,0
```

### 6. Teste a Conexão

1. Pareie o módulo Bluetooth com seu smartphone
2. Use um app de terminal Bluetooth para verificar comunicação
3. Teste o envio de dados de áudio

---

## Configuração do Módulo de IA

### 1. Navegue para o Diretório IA

```bash
cd CalmWave_DSM4/IA
```

### 2. Instale Dependências Específicas

```bash
pip install -r requirements.txt
```

**Dependências específicas:**
- TensorFlow ou PyTorch
- Librosa
- SoundFile
- NumPy
- SciPy

### 3. Baixe Modelos Pré-treinados (se aplicável)

```bash
# Criar diretório para modelos
mkdir models

# Baixar modelos (exemplo)
wget https://example.com/modelo-audio.h5 -O models/audio_model.h5
```

### 4. Configure Parâmetros de Processamento

Edite o arquivo `config.py`:

```python
# config.py
SAMPLE_RATE = 16000
N_FFT = 2048
HOP_LENGTH = 512
N_MELS = 128

# Noise reduction
NOISE_REDUCE_STRENGTH = 0.7
NOISE_GATE_THRESHOLD = -40  # dB

# Model paths
MODEL_PATH = 'models/audio_model.h5'
```

### 5. Teste o Processamento

```bash
# Processar um arquivo de áudio de teste
python process_audio.py --input test.wav --output output.wav

# Ou execute o servidor
python audio_server.py
```

---

## Docker e Containerização

### 1. Estrutura de Containers

```
docker-compose.yml
├── api (Flask)
├── database (PostgreSQL)
├── ai-processor (Python)
└── redis (Cache - opcional)
```

### 2. Arquivo docker-compose.yml

```yaml
version: '3.8'

services:
  database:
    image: postgres:14
    environment:
      POSTGRES_DB: calmwave_db
      POSTGRES_USER: calmwave
      POSTGRES_PASSWORD: changeme
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  api:
    build: ./API
    depends_on:
      - database
    environment:
      DATABASE_URL: postgresql://calmwave:changeme@database:5432/calmwave_db
      FLASK_ENV: development
    ports:
      - "5000:5000"
    volumes:
      - ./API:/app

  ai-processor:
    build: ./IA
    depends_on:
      - api
    volumes:
      - ./IA:/app
      - ./models:/app/models

volumes:
  postgres_data:
```

### 3. Executar com Docker

```bash
# Construir e iniciar containers
docker-compose up --build

# Executar em background
docker-compose up -d

# Ver logs
docker-compose logs -f

# Parar containers
docker-compose down
```

---

## Troubleshooting

### Problema: API não conecta ao banco de dados

**Solução:**
```bash
# Verificar se PostgreSQL está rodando
sudo systemctl status postgresql

# Verificar credenciais no .env
# Testar conexão manualmente
psql -U username -d calmwave_db
```

### Problema: App mobile não conecta à API

**Solução:**
1. Verifique se a API está rodando
2. Use o IP correto da máquina (não `localhost` em dispositivo físico)
3. Desabilite firewall temporariamente para testar
4. Verifique CORS na API

### Problema: Módulo Bluetooth não pareia

**Solução:**
1. Verifique as conexões físicas
2. Use comandos AT para resetar módulo
3. Verifique se está no modo parável (LED piscando)
4. Tente parear com senha padrão (1234 ou 0000)

### Problema: Processamento de áudio muito lento

**Solução:**
1. Reduza o tamanho do chunk de áudio
2. Use GPU se disponível (TensorFlow-GPU)
3. Otimize parâmetros do modelo
4. Considere processamento assíncrono

### Problema: Erro de importação de módulos Python

**Solução:**
```bash
# Reinstale dependências
pip install --upgrade -r requirements.txt

# Verifique versão do Python
python --version

# Recrie ambiente virtual se necessário
deactivate
rm -rf venv
python -m venv venv
source venv/bin/activate  # ou venv\Scripts\activate no Windows
pip install -r requirements.txt
```

---

## Recursos Adicionais

- [Documentação Flask](https://flask.palletsprojects.com/)
- [Documentação React Native](https://reactnative.dev/)
- [Documentação Next.js](https://nextjs.org/docs)
- [Documentação Arduino](https://www.arduino.cc/reference/en/)
- [Documentação Librosa](https://librosa.org/doc/latest/index.html)

---

## Suporte

Para dúvidas ou problemas:
- **Email**: contato@calmwave.com.br
- **Issues**: [GitHub Issues](https://github.com/vvAi-Startup/calmWave_DSM5/issues)
- **Documentação**: [Wiki do projeto](https://github.com/vvAi-Startup/calmWave_DSM5/wiki)

---

**Última atualização:** Outubro 2025  
**Responsável:** Equipe CalmWave
