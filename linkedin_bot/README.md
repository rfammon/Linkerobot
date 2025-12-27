# AutoLink Agent - LinkedIn Automation

Sistema de automação em Python para gerenciamento de presença digital no LinkedIn com curadoria de conteúdo, criação de posts e engajamento comunitário.

## 🎯 Funcionalidades

### ✅ Curadoria Automática de Notícias (US1)
- Busca automática de notícias relevantes usando DuckDuckGo
- Ranking por relevância (keyword match, data, domínios confiáveis)
- Extração de título, URL e resumo (máx 500 caracteres)

### ✅ Geração de Post com IA (US2)
- Geração automática de posts profissionais usando LLM
- Suporte para OpenAI GPT-4o e Ollama (llama3/mistral)
- Fallback automático entre provedores
- Validação de conteúdo e truncamento (3000 chars)
- Aprovação humana opcional (`--approve`)

### ✅ Publicação Automática no LinkedIn (US3)
- Navegação automática até LinkedIn feed
- Publicação de posts com seletores XPath resilientes
- Delays randômicos (4.5-12s) para simular comportamento humano
- Limite diário: 1 post/dia

### ✅ Engajamento Comunitário (US4)
- Busca de posts por palavras-chave
- Likes e comentários contextualizados (gerados por IA)
- Evita duplicatas via histórico
- Limites diários: 10 comentários, 15 likes/dia

## 🚀 Instalação

### Pré-requisitos
- Python 3.10+
- Chrome 120+ instalado
- Conta LinkedIn autenticada em perfil Chrome persistente

### Setup

```bash
# 1. Clone o repositório
cd linkedin_bot

# 2. Instale dependências
pip install -r requirements.txt

# 3. Configure variáveis de ambiente
cp .env.example .env
# Edite .env com suas credenciais
```

### Configuração do .env

```env
# OpenAI API (obrigatório OU Ollama)
OPENAI_API_KEY=sk-...

# Ollama (opcional, fallback)
OLLAMA_HOST=http://localhost:11434

# Chrome Profile Path
CHROME_PROFILE_PATH=C:/Users/SeuUsuario/AppData/Local/Google/Chrome/User Data

# Keywords (separados por vírgula)
KEYWORDS=Geoprocessamento,Monitoramento Ambiental,Python para Engenharia

# Limites Diários
MAX_POSTS_PER_DAY=1
MAX_COMMENTS_PER_DAY=10
MAX_LIKES_PER_DAY=15

# Delays (segundos)
MIN_DELAY=4.5
MAX_DELAY=12.0

# Sessão
MAX_SESSION_DURATION_MINUTES=30
```

## 📖 Uso

### Comandos Básicos

```bash
# Curadoria de notícias
python main.py --curate

# Gerar post (requer curadoria prévia)
python main.py --curate --generate

# Gerar com aprovação humana
python main.py --curate --generate --approve

# Publicar no LinkedIn
python main.py --curate --generate --publish

# Engajamento comunitário
python main.py --engage

# Workflow completo
python main.py --full
```

### Exemplos

```bash
# Workflow completo com aprovação
python main.py --full --approve

# Apenas engajamento
python main.py --engage

# Curadoria + geração (sem publicar)
python main.py --curate --generate --approve
```

## 🏗️ Arquitetura

```
linkedin_bot/
├── main.py              # CLI principal
├── config.py            # Configurações e constantes
├── requirements.txt     # Dependências Python
├── .env.example         # Template de variáveis
├── modules/
│   ├── __init__.py
│   ├── logger.py        # Logging + HistoryManager
│   ├── content.py       # ContentScouter (DuckDuckGo)
│   ├── ai_writer.py     # AIWriter (OpenAI/Ollama)
│   └── browser.py       # LinkedInDriver (Selenium)
└── data/
    └── history.json     # Histórico de interações
```

## 🔒 Segurança e Stealth

### Princípios Implementados
- **Delays Randômicos**: 4.5-12s entre ações (NFR-002)
- **XPath Resilientes**: Seletores com fallback hierarchy (NFR-001)
- **Limites Rígidos**: 1 post, 10 comentários, 15 likes/dia (NFR-006)
- **Sessão Limitada**: Máximo 30 minutos (NFR-005)
- **Randomização**: Ordem de ações e keywords aleatória (NFR-003)
- **Perfil Persistente**: Chrome user-data-dir (FR-007)

### Detecção de Problemas
- Shadowban: Posts sem visualizações 48h, comentários sem respostas 7 dias (NFR-021)
- CAPTCHA: Pausa execução para resolução manual
- Autenticação: Valida perfil Chrome antes de iniciar

## 📊 Monitoramento

### Logs
Todos os logs são exibidos no console com timestamp:
```
[2025-12-27 16:20:30] INFO: [CURATE] Found 3 articles
[2025-12-27 16:21:15] INFO: [GENERATE] Post generated (1250 chars)
[2025-12-27 16:22:45] INFO: [PUBLISH] Post published successfully!
```

### Histórico
Arquivo `data/history.json` rastreia:
- Posts publicados
- Comentários feitos
- Likes dados
- Estatísticas diárias

### Custos (OpenAI)
- Log automático de tokens usados
- Alerta se custo estimado > $1.00/dia (NFR-017)

## 🛠️ Troubleshooting

### Chrome profile não autenticado
```bash
# Solução: Autentique manualmente no Chrome com o perfil especificado
# Abra Chrome com: chrome.exe --user-data-dir="C:/path/to/profile"
# Faça login no LinkedIn
# Feche Chrome e execute o bot
```

### Seletores não encontrados
- LinkedIn mudou a interface
- Sistema usa fallback hierarchy (texto → aria-label → class)
- Logs indicam qual seletor falhou

### LLM provider indisponível
- Verifica OpenAI primeiro, depois Ollama
- Se ambos falharem, erro é logado
- Configure pelo menos um provider

## 📝 Requisitos Técnicos

### Dependências
- `selenium>=4.15.0` - Automação de navegador
- `webdriver-manager>=4.0.0` - Gerenciamento ChromeDriver
- `openai>=1.0.0` - API OpenAI
- `duckduckgo-search>=4.0.0` - Busca de notícias
- `python-dotenv>=1.0.0` - Variáveis de ambiente
- `pytest>=7.0.0` - Testes (opcional)

### Limites e Timeouts
- DuckDuckGo: 30s timeout (NFR-013)
- LLM: 60s timeout (NFR-014)
- Retry: 3 tentativas com backoff 2s/4s/8s (NFR-015)
- Elementos: 10s timeout por elemento

## ⚠️ Avisos Legais

- **Responsabilidade**: Uso de automação é de responsabilidade do usuário
- **Termos LinkedIn**: Verifique conformidade com ToS do LinkedIn
- **Rate Limits**: Respeite limites diários para evitar restrições
- **Dados**: Histórico armazenado localmente em `data/history.json`

## 📚 Documentação Adicional

- [Especificação Completa](../specs/001-linkedin-automation/spec.md)
- [Plano de Implementação](../specs/001-linkedin-automation/plan.md)
- [Tarefas](../specs/001-linkedin-automation/tasks.md)
- [Quickstart](../specs/001-linkedin-automation/quickstart.md)

## 🎯 Roadmap

### Implementado (v1.0)
- ✅ Curadoria automática
- ✅ Geração de posts com IA
- ✅ Publicação no LinkedIn
- ✅ Engajamento comunitário

### Futuro (v2.0)
- [ ] Interface web (dashboard)
- [ ] Agendamento de posts
- [ ] Análise de métricas
- [ ] Suporte multi-conta
- [ ] Integração com outras redes sociais

## 📄 Licença

Este projeto é fornecido "como está" para fins educacionais.

---

**Desenvolvido com** ❤️ **usando Python, Selenium, OpenAI e DuckDuckGo**
