# Arquitetura do Sistema CalmWave

## Visão Geral

O CalmWave é composto por múltiplos componentes que trabalham de forma integrada para processar áudio em tempo real e entregar uma experiência auditiva aprimorada para estudantes com TPAC.

## Componentes Principais

### 1. Aplicativo Mobile (React Native)

**Responsabilidades:**
- Interface para professores gravarem/transmitirem áudio
- Interface para estudantes receberem áudio processado
- Gerenciamento de conexões Bluetooth
- Configurações de perfil e preferências

**Tecnologias:**
- React Native
- TypeScript
- Expo
- React Navigation
- AsyncStorage

### 2. API Backend (Python/Flask)

**Responsabilidades:**
- Receber segmentos de áudio do app mobile
- Orquestrar o processamento com módulo de IA
- Gerenciar autenticação e sessões
- Armazenar metadados e configurações
- Retornar áudio processado ao app

**Endpoints Principais:**
```
POST /api/audio/upload       - Upload de segmento de áudio
GET  /api/audio/processed    - Recuperar áudio processado
POST /api/auth/login         - Autenticação de usuário
POST /api/auth/register      - Registro de novo usuário
GET  /api/user/profile       - Perfil do usuário
```

**Tecnologias:**
- Python 3.11+
- Flask
- Flask-CORS
- Flask-JWT-Extended
- SQLAlchemy
- PostgreSQL

### 3. Módulo de IA

**Responsabilidades:**
- Filtragem de ruído de fundo
- Realce de voz humana
- Normalização de volume
- Redução de reverberação

**Técnicas Utilizadas:**
- Spectral Gating
- Wiener Filtering
- Deep Learning (U-Net para separação de fontes)
- STFT (Short-Time Fourier Transform)

**Tecnologias:**
- Python
- TensorFlow/PyTorch
- Librosa
- NumPy
- SciPy

### 4. Hardware IoT (Arduino)

**Responsabilidades:**
- Captura de áudio através de microfone
- Transmissão via Bluetooth para dispositivo mobile
- Sincronização de clock para streaming

**Componentes:**
- Arduino Uno/Nano
- Módulo Bluetooth HC-05
- Microfone analógico/digital
- Bateria/Fonte de alimentação

### 5. Landing Page (Next.js)

**Responsabilidades:**
- Apresentação do projeto
- Divulgação de funcionalidades
- Acessibilidade e internacionalização
- Captação de leads

**Tecnologias:**
- Next.js 15
- React 19
- Tailwind CSS
- Framer Motion

## Fluxo de Dados

```
1. Professor ativa microfone no app
2. App conecta via Bluetooth ao dispositivo Arduino
3. Arduino captura áudio e transmite para app
4. App segmenta áudio e envia para API via HTTP
5. API encaminha áudio para módulo de IA
6. IA processa e retorna áudio filtrado
7. API devolve áudio processado ao app
8. App do estudante recebe e reproduz áudio em streaming
```

## Diagrama de Arquitetura

```
┌─────────────────────────────────────────────────────────────────┐
│                        Camada de Apresentação                   │
├─────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐      ┌──────────────────┐                │
│  │   App Mobile     │      │  Landing Page    │                │
│  │  (React Native)  │      │   (Next.js)      │                │
│  └────────┬─────────┘      └──────────────────┘                │
└───────────┼──────────────────────────────────────────────────────┘
            │
            │ HTTPS/WebSocket
            │
┌───────────▼──────────────────────────────────────────────────────┐
│                      Camada de Aplicação                         │
├──────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────┐ │
│  │                    API Backend (Flask)                      │ │
│  │  - Autenticação (JWT)                                       │ │
│  │  - Roteamento de requisições                               │ │
│  │  - Validação de dados                                       │ │
│  └──────────────────┬──────────────────────────────────────────┘ │
└─────────────────────┼────────────────────────────────────────────┘
                      │
                      │ RPC/Queue
                      │
┌─────────────────────▼────────────────────────────────────────────┐
│                    Camada de Processamento                       │
├──────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              Módulo de IA (Python)                          │ │
│  │  - Pré-processamento de áudio                              │ │
│  │  - Modelos de Deep Learning                                │ │
│  │  - Filtragem e realce                                      │ │
│  │  - Pós-processamento                                       │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
            │
            │ Bluetooth
            │
┌───────────▼──────────────────────────────────────────────────────┐
│                       Camada de Hardware                         │
├──────────────────────────────────────────────────────────────────┤
│  ┌────────────────────────────────────────────────────────────┐ │
│  │              Dispositivo Arduino + Bluetooth                │ │
│  │  - Captura de áudio                                        │ │
│  │  - Transmissão sem fio                                     │ │
│  └────────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────┘
```

## Padrões Arquiteturais Utilizados

### 1. **Arquitetura em Camadas (Layered Architecture)**
Separação clara entre apresentação, aplicação, processamento e hardware.

### 2. **API RESTful**
Comunicação entre mobile e backend usando princípios REST.

### 3. **Microserviços (Parcial)**
Módulo de IA pode ser escalado independentemente.

### 4. **Pipeline de Processamento**
Fluxo sequencial de transformações no áudio.

## Escalabilidade

### Estratégias Implementadas:
- **Processamento assíncrono**: Uso de filas para processar áudio
- **Caching**: Cache de áudios processados recentemente
- **CDN**: Distribuição de conteúdo estático da landing page
- **Load Balancing**: Balanceamento de carga na API (planejado)

### Limites Atuais:
- Processamento síncrono de áudio (gargalo)
- Single instance da API
- Armazenamento local de áudios

### Melhorias Futuras:
- Containerização completa com Docker/Kubernetes
- Processamento paralelo com GPU
- Armazenamento em nuvem (S3/Cloud Storage)
- Auto-scaling baseado em demanda

## Segurança

### Medidas Implementadas:
- ✅ HTTPS em todas as comunicações
- ✅ Autenticação JWT
- ✅ Validação de entrada
- ✅ CORS configurado adequadamente
- ✅ Sanitização de dados

### A Implementar:
- 🔄 Criptografia de áudio em trânsito
- 🔄 Rate limiting
- 🔄 Auditoria de logs
- 🔄 Conformidade com LGPD
- 🔄 Testes de penetração

## Dependências Externas

- **Cloud Services**: AWS/GCP (planejado)
- **CDN**: Vercel/Netlify (landing page)
- **Banco de Dados**: PostgreSQL
- **Armazenamento**: Local/S3 (futuro)

## Decisões Arquiteturais

| Decisão | Justificativa |
|---------|---------------|
| React Native para mobile | Cross-platform, comunidade ativa, reutilização de código |
| Flask para backend | Simplicidade, flexibilidade, boa integração com Python/ML |
| Python para IA | Ecossistema rico em bibliotecas de ML/Audio Processing |
| PostgreSQL | Confiável, suporta JSON, open-source |
| Next.js para landing | SSR, performance, SEO otimizado |

## Referências

- [Clean Architecture - Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Microservices Patterns](https://microservices.io/patterns/index.html)
- [REST API Best Practices](https://restfulapi.net/)
