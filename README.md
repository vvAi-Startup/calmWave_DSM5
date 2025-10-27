# 🌊 CalmWave - Projeto Integrador DSM5 (2025.2)

![License](https://img.shields.io/badge/license-GPL--3.0-blue.svg)
![Status](https://img.shields.io/badge/status-Em%20Desenvolvimento-yellow.svg)
![Semester](https://img.shields.io/badge/DSM-5º%20Semestre-green.svg)

## 📋 Sobre o Projeto

**CalmWave** é uma solução tecnológica inovadora desenvolvida para auxiliar crianças com **Transtorno do Processamento Auditivo Central (TPAC)** em ambientes educacionais. O sistema utiliza Inteligência Artificial para processar áudio em tempo real, filtrando ruídos de fundo e entregando a voz do professor com clareza cristalina através de dispositivos móveis.

Este repositório contém a documentação e artefatos de entrega do Projeto Integrador do 5º semestre do curso de Desenvolvimento de Software Multiplataforma (DSM) - período 2025.2.

### 🎯 Problema Identificado

Estudantes com TPAC enfrentam dificuldades significativas em ambientes ruidosos, como salas de aula, comprometendo:
- Compreensão do conteúdo ministrado
- Desempenho acadêmico
- Desenvolvimento social e emocional
- Qualidade de vida geral

### 💡 Solução Proposta

Um sistema integrado composto por:
1. **Aplicativo Mobile** (React Native) - Interface para professores e estudantes
2. **API de Processamento** (Python/Flask) - Backend para gerenciamento e orquestração
3. **Módulo de IA** - Processamento de áudio com técnicas avançadas de Machine Learning
4. **Landing Page** (Next.js) - Apresentação do projeto e divulgação
5. **Hardware IoT** (Arduino) - Captura e transmissão de áudio em tempo real

## 🏗️ Arquitetura do Sistema

```
┌─────────────────┐         ┌──────────────────┐         ┌─────────────────┐
│   Professor     │         │   API Backend    │         │   Estudante     │
│  (Microfone)    │────────▶│  Python/Flask    │────────▶│  (Fone/App)     │
│                 │         │                  │         │                 │
└─────────────────┘         └──────────────────┘         └─────────────────┘
                                     │
                                     ▼
                            ┌──────────────────┐
                            │  Módulo de IA    │
                            │ Processamento de │
                            │      Áudio       │
                            └──────────────────┘
```

## 🎓 Alinhamento com ODS

Este projeto está alinhado com os **Objetivos de Desenvolvimento Sustentável (ODS)** da ONU:

- **ODS 3** - Saúde e Bem-Estar: Melhorando a qualidade de vida de pessoas com TPAC
- **ODS 4** - Educação de Qualidade: Promovendo inclusão e acessibilidade na educação
- **ODS 10** - Redução das Desigualdades: Democratizando o acesso à tecnologia assistiva

## 📚 Estrutura do Repositório

```
calmWave_DSM5/
├── docs/                           # Documentação do projeto
│   ├── architecture/               # Diagramas e arquitetura
│   ├── requirements/               # Levantamento de requisitos
│   ├── reports/                    # Relatórios de entrega
│   └── presentations/              # Apresentações e slides
├── assets/                         # Recursos visuais
│   ├── images/                     # Imagens e capturas de tela
│   ├── diagrams/                   # Diagramas técnicos
│   └── mockups/                    # Protótipos de interface
├── sprints/                        # Documentação de sprints
│   ├── sprint-01/                  # Sprint 1
│   ├── sprint-02/                  # Sprint 2
│   └── ...
├── README.md                       # Este arquivo
└── LICENSE                         # Licença GPL-3.0
```

## 🔗 Repositórios Relacionados

O projeto CalmWave é distribuído em múltiplos repositórios especializados:

| Repositório | Descrição | Tecnologias |
|-------------|-----------|-------------|
| [CalmWave_DSM4](https://github.com/vvAi-Startup/CalmWave_DSM4) | Versão do 4º semestre (base do projeto) | Python, Flask, React Native, Arduino |
| [calmwave-landingpage](https://github.com/vvAi-Startup/calmwave-landingpage) | Landing page institucional | Next.js, React, Tailwind CSS |
| **calmWave_DSM5** (este) | Documentação e entrega do 5º semestre | Markdown, Documentação |

## 🚀 Funcionalidades Principais

### ✅ Implementadas (DSM4)
- ✅ Captura de áudio através de microfone Bluetooth
- ✅ Transmissão sem fio para dispositivo central
- ✅ API REST para processamento de áudio
- ✅ Integração com modelo de IA para filtragem
- ✅ Aplicativo mobile básico
- ✅ Landing page responsiva e acessível

### 🔄 Em Desenvolvimento (DSM5)
- 🔄 Processamento de áudio em tempo real otimizado
- 🔄 Interface mobile aprimorada com melhor UX
- 🔄 Sistema de autenticação e perfis de usuário
- 🔄 Dashboard de métricas e estatísticas
- 🔄 Melhorias no modelo de IA para maior precisão
- 🔄 Testes automatizados e CI/CD
- 🔄 Documentação técnica completa

### 📋 Planejadas (Futuro)
- 📋 Integração com plataformas educacionais (Google Classroom, etc.)
- 📋 Modo offline para uso sem conexão
- 📋 Suporte multiplataforma (iOS, Android, Web)
- 📋 Análise avançada de padrões de aprendizagem
- 📋 Personalização baseada em perfil do usuário

## 🛠️ Tecnologias Utilizadas

### Backend
- ![Python](https://img.shields.io/badge/-Python-3776AB?style=flat-square&logo=python&logoColor=white) Python 3.11+
- ![Flask](https://img.shields.io/badge/-Flask-000000?style=flat-square&logo=flask&logoColor=white) Flask
- ![TensorFlow](https://img.shields.io/badge/-TensorFlow-FF6F00?style=flat-square&logo=tensorflow&logoColor=white) TensorFlow/PyTorch

### Frontend Mobile
- ![React Native](https://img.shields.io/badge/-React%20Native-61DAFB?style=flat-square&logo=react&logoColor=black) React Native
- ![TypeScript](https://img.shields.io/badge/-TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white) TypeScript
- ![Expo](https://img.shields.io/badge/-Expo-000020?style=flat-square&logo=expo&logoColor=white) Expo

### Frontend Web (Landing Page)
- ![Next.js](https://img.shields.io/badge/-Next.js-000000?style=flat-square&logo=next.js&logoColor=white) Next.js 15
- ![React](https://img.shields.io/badge/-React-61DAFB?style=flat-square&logo=react&logoColor=black) React 19
- ![Tailwind CSS](https://img.shields.io/badge/-Tailwind%20CSS-38B2AC?style=flat-square&logo=tailwind-css&logoColor=white) Tailwind CSS

### Hardware/IoT
- ![Arduino](https://img.shields.io/badge/-Arduino-00979D?style=flat-square&logo=arduino&logoColor=white) Arduino
- Módulos Bluetooth HC-05/HC-06

### DevOps & Tools
- ![Docker](https://img.shields.io/badge/-Docker-2496ED?style=flat-square&logo=docker&logoColor=white) Docker
- ![Git](https://img.shields.io/badge/-Git-F05032?style=flat-square&logo=git&logoColor=white) Git/GitHub
- ![VS Code](https://img.shields.io/badge/-VS%20Code-007ACC?style=flat-square&logo=visual-studio-code&logoColor=white) Visual Studio Code

## 📖 Documentação

Para informações detalhadas sobre o projeto, consulte:

- [Arquitetura do Sistema](docs/architecture/README.md)
- [Requisitos Funcionais e Não-Funcionais](docs/requirements/README.md)
- [Guia de Instalação e Configuração](docs/setup/README.md)
- [Relatórios de Sprints](sprints/README.md)
- [Apresentações](docs/presentations/README.md)

## 👥 Equipe de Desenvolvimento

O projeto CalmWave é desenvolvido pela **vvAi Startup** com os seguintes membros:

- **Product Owner**: [Nome]
- **Scrum Master**: [Nome]
- **Desenvolvedores**:
  - [Nome] - Backend/IA
  - [Nome] - Frontend Mobile
  - [Nome] - Frontend Web
  - [Nome] - Hardware/IoT
  - [Nome] - QA/Testes

## 📅 Cronograma (2025.2)

| Sprint | Período | Objetivos | Status |
|--------|---------|-----------|--------|
| Sprint 1 | Semana 1-2 | Planejamento e setup | ✅ Concluído |
| Sprint 2 | Semana 3-4 | Desenvolvimento core features | 🔄 Em andamento |
| Sprint 3 | Semana 5-6 | Integração e testes | 📋 Planejado |
| Sprint 4 | Semana 7-8 | Refinamento e documentação | 📋 Planejado |
| Entrega Final | Semana 9 | Apresentação e entrega | 📋 Planejado |

## 🤝 Como Contribuir

Este é um projeto acadêmico, mas contribuições são bem-vindas! Para contribuir:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFuncionalidade`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova funcionalidade'`)
4. Push para a branch (`git push origin feature/NovaFuncionalidade`)
5. Abra um Pull Request

## 📄 Licença

Este projeto está licenciado sob a licença **GNU General Public License v3.0** - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 📞 Contato

- **Email**: contato@calmwave.com.br
- **Website**: [Em desenvolvimento]
- **LinkedIn**: [vvAi Startup]

---

<div align="center">

**Desenvolvido com 💙 pela equipe vvAi Startup**

*Transformando a educação através da tecnologia e inclusão*

</div>
