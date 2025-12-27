# Implementation Plan: AutoLink Agent - LinkedIn Automation

**Branch**: `001-linkedin-automation` | **Date**: 2025-12-27 | **Spec**: [spec.md](file:///c:/Linkrobot/specs/001-linkedin-automation/spec.md)
**Input**: Feature specification from `/specs/001-linkedin-automation/spec.md`

## Summary

Sistema de automação Python para gerenciamento de presença no LinkedIn. Inclui curadoria de notícias via DuckDuckGo, geração de posts com GPT-4o/Ollama, e engajamento automatizado (likes/comentários) via Selenium com simulação de comportamento humano.

## Technical Context

**Language/Version**: Python 3.10+  
**Primary Dependencies**: Selenium WebDriver, webdriver-manager, openai, duckduckgo-search, python-dotenv  
**Storage**: JSON (history.json) para histórico de interações  
**Testing**: pytest com mocks para APIs externas  
**Target Platform**: Windows/Linux com Chrome instalado  
**Project Type**: Single CLI application  
**Performance Goals**: Curadoria em <2min, delays 4.5-12s entre ações  
**Constraints**: Max 1 post/dia, 10 comentários/dia, 15 likes/dia  
**Scale/Scope**: Uso individual, single-user automation

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Validation |
|-----------|--------|------------|
| I. Stealth-First | ✅ PASS | Design inclui delays randômicos e XPath relativo |
| II. Safety Caps | ✅ PASS | Limites configuráveis em config.py |
| III. Graceful Degradation | ✅ PASS | Try/except com logging em cada ação |
| IV. Human-in-the-Loop | ✅ PASS | Flag --approve para revisão manual |
| V. Modular Architecture | ✅ PASS | Estrutura modular definida abaixo |

## Project Structure

### Documentation (this feature)

```text
specs/001-linkedin-automation/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── checklists/          # Quality checklists
```

### Source Code (repository root)

```text
linkedin_bot/
├── main.py              # Orquestrador principal (CLI entry point)
├── config.py            # Configurações (Temas, Limites, Paths)
├── .env.example         # Template para chaves de API
│
├── modules/
│   ├── __init__.py
│   ├── browser.py       # Classes Selenium (Driver, Actions)
│   ├── content.py       # Busca de notícias e Scraping
│   ├── ai_writer.py     # Integração com LLM (OpenAI/Ollama)
│   └── logger.py        # Logs de execução estruturados
│
└── data/
    └── history.json     # Registro de posts já comentados

tests/
├── unit/
│   ├── test_content.py
│   ├── test_ai_writer.py
│   └── test_browser.py
└── integration/
    └── test_workflow.py
```

**Structure Decision**: Single project structure (Option 1) - aplicação CLI standalone sem frontend web.

## Phase 0: Research

### Decisions

| Topic | Decision | Rationale |
|-------|----------|-----------|
| LLM Provider | OpenAI GPT-4o (default), Ollama (fallback) | GPT-4o para qualidade, Ollama para uso offline/custo zero |
| Search API | duckduckgo-search | Gratuito, sem API key, suficiente para curadoria |
| Browser | Selenium + Chrome | Suporte robusto, user-data-dir para sessão persistente |
| Storage | JSON simples | Escala pequena, não precisa de banco de dados |

### Alternatives Considered

- **Playwright vs Selenium**: Selenium escolhido por melhor suporte a perfis persistentes
- **SQLite vs JSON**: JSON suficiente para volume de dados esperado (<1000 registros)
- **Google Search vs DuckDuckGo**: DDG escolhido para evitar rate limits e CAPTCHAs

## Phase 1: Design

### Data Model

Ver [data-model.md](file:///c:/Linkrobot/specs/001-linkedin-automation/data-model.md) para detalhes.

**Entidades principais**:
- `CuratedNews`: título, url, summary, published_date, theme
- `GeneratedPost`: content, hashtags, status, created_at
- `Interaction`: post_url, action_type, comment_text, timestamp
- `Config`: keywords, limits, llm_provider, chrome_profile_path

### API Contracts

Ver [contracts/](file:///c:/Linkrobot/specs/001-linkedin-automation/contracts/) para schemas.

**Módulos internos**:
- `ContentScouter.search(keywords) -> List[CuratedNews]`
- `AIWriter.generate_post(news) -> GeneratedPost`
- `AIWriter.generate_comment(post_context) -> str`
- `LinkedInDriver.publish_post(content) -> bool`
- `LinkedInDriver.engage(post_url, action) -> bool`

## Complexity Tracking

> Nenhuma violação de Constitution Check - tracking não necessário.

## Next Steps

1. Execute `/speckit.tasks` para gerar lista de tarefas implementáveis
2. Revise os artefatos gerados (research.md, data-model.md)
3. Inicie implementação com `main.py` e módulos base
