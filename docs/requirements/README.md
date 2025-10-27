# Requisitos do Sistema CalmWave

## 1. Requisitos Funcionais

### RF01 - Autenticação de Usuários
**Descrição:** O sistema deve permitir que professores e estudantes se autentiquem utilizando email e senha.

**Critérios de Aceitação:**
- Usuário pode criar uma conta com email, senha e tipo (professor/estudante)
- Usuário pode fazer login com credenciais válidas
- Sistema retorna token JWT após login bem-sucedido
- Senha deve ter no mínimo 8 caracteres

**Prioridade:** Alta  
**Status:** 🔄 Em desenvolvimento

---

### RF02 - Captura de Áudio (Professor)
**Descrição:** O aplicativo mobile deve permitir que o professor capture áudio através do microfone do dispositivo ou Arduino Bluetooth.

**Critérios de Aceitação:**
- Professor pode iniciar/pausar/parar gravação
- Áudio é capturado em qualidade adequada (16kHz+, 16-bit)
- Indicador visual mostra que gravação está ativa
- Áudio é segmentado em chunks de 5-10 segundos

**Prioridade:** Alta  
**Status:** ✅ Implementado

---

### RF03 - Transmissão de Áudio
**Descrição:** O sistema deve transmitir segmentos de áudio do app do professor para a API backend.

**Critérios de Aceitação:**
- Áudio é enviado em tempo real via HTTPS
- Sistema lida com falhas de rede (retry/buffer)
- Latência máxima de 2 segundos
- Suporte para conexões 3G/4G/WiFi

**Prioridade:** Alta  
**Status:** 🔄 Em desenvolvimento

---

### RF04 - Processamento de Áudio com IA
**Descrição:** A API deve processar o áudio utilizando módulo de IA para filtrar ruídos e realçar voz.

**Critérios de Aceitação:**
- Redução de ruído de fundo em pelo menos 20dB
- Manutenção da inteligibilidade da fala
- Processamento em tempo real (< 1 segundo por chunk)
- Suporte para múltiplos algoritmos de filtragem

**Prioridade:** Alta  
**Status:** ✅ Implementado

---

### RF05 - Entrega de Áudio Processado (Estudante)
**Descrição:** O aplicativo do estudante deve receber e reproduzir o áudio processado em tempo real.

**Critérios de Aceitação:**
- Áudio é reproduzido com latência < 3 segundos do original
- Buffer adequado para evitar interrupções
- Controles de volume e play/pause
- Qualidade de áudio mantida após processamento

**Prioridade:** Alta  
**Status:** 🔄 Em desenvolvimento

---

### RF06 - Gerenciamento de Perfil
**Descrição:** Usuários devem poder visualizar e editar suas informações de perfil.

**Critérios de Aceitação:**
- Visualização de dados pessoais
- Edição de nome, foto de perfil
- Alteração de senha
- Exclusão de conta

**Prioridade:** Média  
**Status:** 📋 Planejado

---

### RF07 - Histórico de Sessões
**Descrição:** O sistema deve manter um histórico de sessões de áudio para consulta posterior.

**Critérios de Aceitação:**
- Lista de sessões anteriores com data/hora
- Metadados: duração, qualidade de áudio, participantes
- Opção de excluir sessões antigas
- Filtros por data/professor/turma

**Prioridade:** Baixa  
**Status:** 📋 Planejado

---

### RF08 - Configurações de Áudio
**Descrição:** Usuários devem poder ajustar configurações de processamento de áudio.

**Critérios de Aceitação:**
- Ajuste de nível de redução de ruído (baixo/médio/alto)
- Equalização de frequências
- Controle de ganho/volume
- Presets para diferentes ambientes (sala de aula, auditório, etc.)

**Prioridade:** Média  
**Status:** 📋 Planejado

---

## 2. Requisitos Não-Funcionais

### RNF01 - Performance
**Descrição:** O sistema deve processar áudio com latência mínima.

**Critérios:**
- Latência end-to-end < 3 segundos
- API responde em < 500ms (exceto processamento de áudio)
- App mobile inicia em < 2 segundos
- Consumo de bateria otimizado (< 15%/hora em uso)

**Prioridade:** Alta  
**Status:** 🔄 Em avaliação

---

### RNF02 - Disponibilidade
**Descrição:** O sistema deve estar disponível durante horário escolar.

**Critérios:**
- Uptime de 99% durante dias úteis (7h-18h)
- Recuperação automática de falhas em < 5 minutos
- Backup diário de dados
- Monitoramento de saúde dos serviços

**Prioridade:** Alta  
**Status:** 📋 Planejado

---

### RNF03 - Escalabilidade
**Descrição:** O sistema deve suportar crescimento de usuários.

**Critérios:**
- Suporte para até 100 usuários simultâneos (MVP)
- Suporte para até 1000 usuários simultâneos (produção)
- Processamento paralelo de múltiplas sessões
- Auto-scaling em cloud

**Prioridade:** Média  
**Status:** 📋 Planejado

---

### RNF04 - Segurança
**Descrição:** O sistema deve proteger dados de usuários e comunicações.

**Critérios:**
- Comunicação HTTPS/TLS 1.3
- Autenticação JWT com expiração
- Senhas hasheadas com bcrypt
- Conformidade com LGPD
- Criptografia de dados sensíveis em repouso

**Prioridade:** Alta  
**Status:** 🔄 Em implementação

---

### RNF05 - Usabilidade
**Descrição:** O sistema deve ser intuitivo e fácil de usar.

**Critérios:**
- Interface mobile responsiva e adaptável
- Tempo de aprendizado < 5 minutos
- Acessibilidade WCAG 2.1 AA
- Suporte a modo claro/escuro
- Feedback visual para todas as ações

**Prioridade:** Alta  
**Status:** 🔄 Em desenvolvimento

---

### RNF06 - Compatibilidade
**Descrição:** O sistema deve funcionar em diferentes dispositivos e plataformas.

**Critérios:**
- Android 8.0+ (API 26+)
- iOS 12+
- Navegadores modernos (Chrome, Firefox, Safari, Edge)
- Resolução mínima 320x568 (iPhone SE)

**Prioridade:** Alta  
**Status:** ✅ Suportado

---

### RNF07 - Manutenibilidade
**Descrição:** O código deve ser bem documentado e estruturado.

**Critérios:**
- Cobertura de testes > 70%
- Documentação de APIs (Swagger/OpenAPI)
- Código segue padrões de estilo (PEP8, ESLint)
- Arquitetura modular e desacoplada

**Prioridade:** Média  
**Status:** 🔄 Em progresso

---

### RNF08 - Portabilidade
**Descrição:** O sistema deve ser facilmente implantado em diferentes ambientes.

**Critérios:**
- Containerização com Docker
- Configuração via variáveis de ambiente
- Deploy automatizado com CI/CD
- Suporte para múltiplos provedores de cloud

**Prioridade:** Baixa  
**Status:** 📋 Planejado

---

## 3. Requisitos de Domínio

### RD01 - Processamento de Áudio Específico para TPAC
**Descrição:** Os algoritmos devem ser otimizados para as necessidades de pessoas com TPAC.

**Critérios:**
- Foco em frequências de fala humana (300-3400 Hz)
- Redução seletiva de frequências fora da faixa vocal
- Preservação de pistas temporais e tonais
- Validação com especialistas em audiologia

**Prioridade:** Alta  
**Status:** 🔄 Em pesquisa

---

### RD02 - Conformidade com Normas de Acessibilidade
**Descrição:** O sistema deve seguir diretrizes de acessibilidade educacional.

**Critérios:**
- WCAG 2.1 nível AA
- Suporte a leitores de tela
- Contraste de cores adequado
- Navegação por teclado completa

**Prioridade:** Alta  
**Status:** ✅ Implementado (landing page)

---

### RD03 - Privacidade de Dados de Menores
**Descrição:** O sistema deve proteger dados de estudantes menores de idade conforme LGPD.

**Critérios:**
- Consentimento parental para menores de 13 anos
- Minimização de coleta de dados
- Direito ao esquecimento
- Relatório de dados coletados sob demanda

**Prioridade:** Alta  
**Status:** 📋 Planejado

---

## 4. Restrições

### RT01 - Tecnológicas
- Backend deve ser em Python (requisito acadêmico)
- Frontend mobile deve ser React Native (requisito acadêmico)
- Banco de dados relacional (PostgreSQL preferencial)
- Código deve ser open-source (GPL-3.0)

### RT02 - Orçamentárias
- Orçamento limitado para infraestrutura cloud
- Uso preferencial de serviços gratuitos (Free Tier)
- Hardware Arduino de baixo custo

### RT03 - Temporais
- Entrega final: Final do semestre 2025.2
- Sprints de 2 semanas
- Apresentação intermediária na Sprint 2

### RT04 - Regulatórias
- Conformidade com LGPD
- Licença GPL-3.0 obrigatória
- Termos de uso e política de privacidade

---

## 5. Casos de Uso Principais

### UC01 - Realizar Aula com Áudio Filtrado
**Ator Principal:** Professor  
**Ator Secundário:** Estudante

**Fluxo Principal:**
1. Professor faz login no app
2. Professor cria nova sessão de aula
3. Professor inicia gravação de áudio
4. Sistema processa áudio em tempo real
5. Estudante conecta-se à sessão
6. Estudante recebe áudio filtrado
7. Professor encerra sessão
8. Sistema salva metadados da sessão

**Fluxos Alternativos:**
- 4a. Falha no processamento → Sistema usa áudio original
- 5a. Estudante não consegue conectar → Mensagem de erro e retry
- 7a. Perda de conexão → Sistema salva estado e permite reconexão

---

### UC02 - Configurar Preferências de Áudio
**Ator Principal:** Estudante

**Fluxo Principal:**
1. Estudante acessa configurações
2. Estudante ajusta nível de redução de ruído
3. Estudante testa configuração com áudio de exemplo
4. Estudante salva preferências
5. Sistema aplica configurações em próximas sessões

---

## 6. Métricas de Sucesso

| Métrica | Objetivo | Medição |
|---------|----------|---------|
| Redução de ruído | ≥ 20 dB | Análise espectral |
| Latência | < 3s end-to-end | Timestamps |
| Satisfação do usuário | ≥ 4.0/5.0 | Pesquisa NPS |
| Taxa de erro | < 5% | Logs de erro |
| Uptime | ≥ 99% | Monitoramento |
| Cobertura de testes | ≥ 70% | Coverage tools |

---

## 7. Priorização (MoSCoW)

### Must Have (Essencial)
- ✅ RF01 - Autenticação
- ✅ RF02 - Captura de áudio
- ✅ RF03 - Transmissão de áudio
- ✅ RF04 - Processamento com IA
- ✅ RF05 - Entrega de áudio
- ✅ RNF01 - Performance
- ✅ RNF04 - Segurança

### Should Have (Importante)
- 🔄 RF06 - Gerenciamento de perfil
- 🔄 RF08 - Configurações de áudio
- 🔄 RNF05 - Usabilidade
- 🔄 RNF07 - Manutenibilidade

### Could Have (Desejável)
- 📋 RF07 - Histórico de sessões
- 📋 RNF03 - Escalabilidade avançada
- 📋 RNF08 - Portabilidade completa

### Won't Have (Não será feito neste momento)
- Integração com LMS (Google Classroom, Moodle)
- Modo offline completo
- Suporte para múltiplos idiomas no app
- Análise avançada de métricas de aprendizagem

---

## Status Geral

- ✅ **Implementado**: 40%
- 🔄 **Em Desenvolvimento**: 35%
- 📋 **Planejado**: 25%

---

**Última atualização:** Outubro 2025  
**Responsável:** Equipe CalmWave
