# Research: AutoLink Agent

**Feature**: 001-linkedin-automation  
**Date**: 2025-12-27

## Decisions

### 1. LLM Provider

**Decision**: OpenAI GPT-4o (primary), Ollama (fallback)

**Rationale**: 
- GPT-4o oferece melhor qualidade de texto e compreensão de contexto
- Ollama permite uso offline e sem custo adicional
- Sistema detecta qual provider está configurado via .env

**Alternatives Considered**:
- Claude API: Excelente qualidade mas custo maior
- Gemini API: Boa alternativa, mas menor adoção para este caso
- Local LLMs only: Qualidade inconsistente para tom profissional

### 2. Search/Scraping

**Decision**: duckduckgo-search

**Rationale**:
- Gratuito e sem necessidade de API key
- Rate limits generosos para uso individual
- Retorna resultados relevantes e recentes

**Alternatives Considered**:
- Tavily API: Melhor para pesquisa semântica, mas requer pagamento
- Google Custom Search: Limitado a 100 queries/dia gratuitas
- BeautifulSoup + RSS: Mais trabalho de manutenção de feeds

### 3. Browser Automation

**Decision**: Selenium WebDriver + Chrome

**Rationale**:
- Suporte robusto a perfis persistentes (user-data-dir)
- Ampla documentação e comunidade
- webdriver-manager simplifica gestão de drivers

**Alternatives Considered**:
- Playwright: Mais moderno, mas menos suporte a perfis persistentes
- Puppeteer: Requer Node.js, adiciona dependência
- undetected-chromedriver: Alternativa se Selenium for detectado

### 4. Data Storage

**Decision**: JSON simples (history.json)

**Rationale**:
- Volume esperado pequeno (<1000 registros/mês)
- Sem necessidade de queries complexas
- Fácil backup e portabilidade

**Alternatives Considered**:
- SQLite: Overhead desnecessário para este volume
- PostgreSQL: Overkill para uso individual
- TinyDB: Dependência adicional sem benefício claro

## Unresolved Items

Nenhum item pendente de clarificação.
