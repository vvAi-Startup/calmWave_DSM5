# Guia de Contribuição - CalmWave

Obrigado pelo seu interesse em contribuir com o projeto CalmWave! Este documento fornece diretrizes para contribuições.

## 📋 Código de Conduta

Ao participar deste projeto, você concorda em manter um ambiente respeitoso e inclusivo para todos os colaboradores.

### Nossas Responsabilidades

- Usar linguagem acolhedora e inclusiva
- Respeitar diferentes pontos de vista e experiências
- Aceitar críticas construtivas com elegância
- Focar no que é melhor para a comunidade
- Mostrar empatia com outros membros da comunidade

## 🚀 Como Contribuir

### Reportando Bugs

Antes de reportar um bug:
1. Verifique se o bug já não foi reportado nas [Issues](https://github.com/vvAi-Startup/calmWave_DSM5/issues)
2. Certifique-se de que está usando a versão mais recente

Para reportar um bug, crie uma issue incluindo:
- **Título descritivo**
- **Passos para reproduzir** o problema
- **Comportamento esperado** vs. **comportamento observado**
- **Screenshots** (se aplicável)
- **Ambiente** (SO, versões de software, etc.)

### Sugerindo Melhorias

Para sugerir uma nova funcionalidade:
1. Verifique se já não existe uma issue similar
2. Crie uma nova issue com o template de Feature Request
3. Descreva claramente:
   - O problema que a funcionalidade resolve
   - Como você imagina a solução
   - Alternativas consideradas

### Pull Requests

#### Processo

1. **Fork o repositório** e crie sua branch a partir da `main`:
   ```bash
   git checkout -b feature/minha-feature
   ```

2. **Faça suas alterações** seguindo as diretrizes de código

3. **Teste suas alterações**:
   ```bash
   # Backend
   pytest

   # Frontend
   npm test
   ```

4. **Commit suas mudanças** usando commits semânticos:
   ```bash
   git commit -m "feat: adiciona processamento de áudio em tempo real"
   ```

5. **Push para seu fork**:
   ```bash
   git push origin feature/minha-feature
   ```

6. **Abra um Pull Request** na branch `main`

#### Checklist do PR

- [ ] Código segue os padrões do projeto
- [ ] Testes foram adicionados/atualizados
- [ ] Documentação foi atualizada
- [ ] Build passa sem erros
- [ ] Sem conflitos com a branch main
- [ ] Code review foi solicitado

## 💻 Padrões de Código

### Python (Backend/IA)

Seguimos o [PEP 8](https://www.python.org/dev/peps/pep-0008/):

```python
# Bom ✅
def process_audio(audio_data: np.ndarray, sample_rate: int) -> np.ndarray:
    """
    Processa áudio removendo ruído de fundo.
    
    Args:
        audio_data: Array numpy com dados de áudio
        sample_rate: Taxa de amostragem em Hz
        
    Returns:
        Array numpy com áudio processado
    """
    # Implementação
    pass

# Ruim ❌
def ProcessAudio(AudioData,SampleRate):
    pass
```

**Ferramentas**:
- Formatador: `black`
- Linter: `flake8`
- Type checker: `mypy`

```bash
# Formatar código
black .

# Verificar estilo
flake8 .

# Verificar tipos
mypy .
```

### JavaScript/TypeScript (Frontend)

Seguimos [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript):

```javascript
// Bom ✅
const processAudio = async (audioData) => {
  try {
    const response = await fetch('/api/audio/process', {
      method: 'POST',
      body: audioData,
    });
    return response.json();
  } catch (error) {
    console.error('Erro ao processar áudio:', error);
    throw error;
  }
};

// Ruim ❌
function ProcessAudio(AudioData) {
  var response = fetch('/api/audio/process', {method: 'POST', body: AudioData})
  return response.json()
}
```

**Ferramentas**:
- Formatador: `prettier`
- Linter: `eslint`

```bash
# Formatar código
npm run format

# Verificar estilo
npm run lint
```

### Git Commits

Seguimos [Conventional Commits](https://www.conventionalcommits.org/):

**Formato**:
```
<tipo>(<escopo>): <descrição>

[corpo opcional]

[rodapé opcional]
```

**Tipos**:
- `feat`: Nova funcionalidade
- `fix`: Correção de bug
- `docs`: Mudanças na documentação
- `style`: Formatação (não afeta código)
- `refactor`: Refatoração de código
- `test`: Adição/modificação de testes
- `chore`: Tarefas de manutenção

**Exemplos**:
```bash
feat(api): adiciona endpoint de processamento de áudio
fix(mobile): corrige crash ao iniciar gravação
docs(readme): atualiza instruções de instalação
test(ia): adiciona testes para módulo de filtragem
refactor(api): melhora estrutura de rotas
```

## 🧪 Testes

### Backend (Python)

```bash
# Executar todos os testes
pytest

# Com cobertura
pytest --cov=.

# Testes específicos
pytest tests/test_audio_processing.py
```

**Estrutura de teste**:
```python
import pytest
from app.audio import process_audio

def test_process_audio_removes_noise():
    """Testa se o processamento remove ruído."""
    # Arrange
    noisy_audio = load_test_audio('noisy_sample.wav')
    
    # Act
    clean_audio = process_audio(noisy_audio)
    
    # Assert
    assert calculate_snr(clean_audio) > calculate_snr(noisy_audio)
```

### Frontend (JavaScript/TypeScript)

```bash
# Executar todos os testes
npm test

# Com cobertura
npm test -- --coverage

# Modo watch
npm test -- --watch
```

**Estrutura de teste**:
```javascript
import { render, fireEvent } from '@testing-library/react-native';
import AudioRecorder from '../AudioRecorder';

describe('AudioRecorder', () => {
  it('should start recording when button is pressed', () => {
    const { getByText } = render(<AudioRecorder />);
    const button = getByText('Iniciar Gravação');
    
    fireEvent.press(button);
    
    expect(getByText('Pausar Gravação')).toBeTruthy();
  });
});
```

## 📝 Documentação

### Documentando Código

#### Python
Use docstrings no formato Google:

```python
def filter_audio(audio: np.ndarray, cutoff_freq: float) -> np.ndarray:
    """
    Aplica filtro passa-baixa no áudio.
    
    Args:
        audio: Sinal de áudio como array numpy
        cutoff_freq: Frequência de corte em Hz
        
    Returns:
        Áudio filtrado
        
    Raises:
        ValueError: Se cutoff_freq for negativo
        
    Example:
        >>> audio = load_audio('sample.wav')
        >>> filtered = filter_audio(audio, 3000.0)
    """
    pass
```

#### JavaScript/TypeScript
Use JSDoc:

```javascript
/**
 * Processa e envia áudio para a API
 * 
 * @param {Blob} audioBlob - Dados de áudio em formato Blob
 * @param {Object} options - Opções de processamento
 * @param {number} options.noiseReduction - Nível de redução de ruído (0-1)
 * @returns {Promise<Object>} Resposta da API com áudio processado
 * @throws {Error} Se o upload falhar
 * 
 * @example
 * const result = await processAndUpload(audioBlob, { noiseReduction: 0.7 });
 */
async function processAndUpload(audioBlob, options) {
  // Implementação
}
```

### Atualizando Documentação

Ao fazer mudanças significativas:
1. Atualize o README.md correspondente
2. Atualize diagramas se necessário
3. Adicione exemplos de uso
4. Verifique links quebrados

## 🔍 Code Review

### Para Revisores

Ao revisar um PR, considere:
- ✅ O código resolve o problema proposto?
- ✅ O código segue os padrões do projeto?
- ✅ Há testes adequados?
- ✅ A documentação está atualizada?
- ✅ Há possíveis bugs ou edge cases?
- ✅ O código é eficiente?
- ✅ Há vulnerabilidades de segurança?

### Para Autores

Ao receber feedback:
- Seja receptivo a críticas construtivas
- Explique suas decisões quando necessário
- Faça as alterações solicitadas
- Agradeça aos revisores

## 🏗️ Estrutura do Projeto

```
calmWave_DSM5/
├── docs/                 # Documentação
│   ├── architecture/     # Arquitetura do sistema
│   ├── requirements/     # Requisitos
│   ├── setup/           # Guias de instalação
│   └── reports/         # Relatórios de entrega
├── sprints/             # Documentação de sprints
├── assets/              # Recursos visuais
│   ├── images/          # Imagens
│   ├── diagrams/        # Diagramas
│   └── mockups/         # Protótipos
├── CONTRIBUTING.md      # Este arquivo
├── README.md           # Documento principal
└── LICENSE             # Licença GPL-3.0
```

## 🎯 Prioridades

Nosso foco atual (DSM5 - 2025.2):
1. **Alta prioridade**: Processamento de áudio em tempo real
2. **Alta prioridade**: Interface mobile aprimorada
3. **Média prioridade**: Autenticação e perfis
4. **Média prioridade**: Dashboard de métricas
5. **Baixa prioridade**: Integrações externas

## 📞 Contato

Dúvidas sobre contribuições?
- **Issues**: [GitHub Issues](https://github.com/vvAi-Startup/calmWave_DSM5/issues)
- **Email**: contato@calmwave.com.br
- **Discussions**: [GitHub Discussions](https://github.com/vvAi-Startup/calmWave_DSM5/discussions)

## 🙏 Reconhecimentos

Agradecemos a todos que contribuem para tornar o CalmWave melhor!

### Principais Contribuidores
- [Lista será atualizada]

---

**Última atualização**: Outubro 2025  
**Versão**: 1.0
