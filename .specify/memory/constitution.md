<!-- Sync Impact Report
Version change: 0.0.0 → 1.0.0
Added sections: All (initial constitution)
Templates requiring updates: ⚠ pending (spec-template.md, plan-template.md, tasks-template.md)
Follow-up TODOs: None
-->

# AutoLink Agent Constitution

## Core Principles

### I. Stealth-First Automation
O sistema DEVE simular comportamento humano em todas as interações com o LinkedIn. Isso inclui:
- Uso de delays randômicos (4.5-12s) entre ações
- Preferência por XPath relativo ou busca por texto (`contains`) ao invés de seletores CSS fixos
- Perfil de usuário persistente para evitar logins repetidos

**Rationale**: Violação desta regra resulta em shadowban ou bloqueio permanente da conta.

### II. Safety Caps (Limites Rígidos)
O sistema DEVE respeitar limites diários de segurança:
- Máximo 1 post por dia
- Máximo 10 comentários por dia
- Máximo 15 likes por dia

**Rationale**: Limites rígidos protegem a conta contra detecção automatizada do LinkedIn.

### III. Graceful Degradation
O sistema DEVE continuar operando mesmo quando encontrar erros:
- Timeout de 10 segundos para cada elemento
- Falhas devem ser logadas, não crashar o programa
- Pular para próxima tarefa se uma falha ocorrer

**Rationale**: Automação robusta requer resiliência a falhas pontuais.

### IV. Human-in-the-Loop (Supervisão)
O sistema DEVE permitir aprovação humana antes de ações críticas:
- Posts podem requerer confirmação antes de publicar
- Comentários gerados podem ser revisados
- Logs detalhados para auditoria

**Rationale**: Automação supervisionada evita erros irreversíveis.

### V. Modular Architecture
O sistema DEVE seguir arquitetura modular clara:
- `browser.py` - Navegação Selenium
- `content.py` - Curadoria de conteúdo
- `ai_writer.py` - Integração LLM
- `logger.py` - Logs de execução

**Rationale**: Modularidade facilita manutenção e testes isolados.

## Technology Stack

- **Linguagem**: Python 3.10+
- **Browser Automation**: Selenium WebDriver (Chrome) + webdriver-manager
- **AI/LLM**: OpenAI API (GPT-4o) OU Ollama (Llama3/Mistral local)
- **Search/Scraping**: duckduckgo-search, BeautifulSoup, ou Tavily API
- **Environment**: python-dotenv
- **Data Storage**: SQLite3 ou JSON para histórico de interações

## Security Requirements

- Credenciais DEVEM ser armazenadas em `.env` (nunca no código)
- Perfil Chrome persistente (`user-data-dir`) para sessão
- Histórico de interações (`history.json`) para evitar duplicatas

## Governance

- Esta constituição é o documento mestre do projeto
- Alterações requerem documentação e justificativa
- Todos os PRs devem verificar conformidade com os princípios
- Use `.specify/memory/guidance.md` para orientações de runtime

**Version**: 1.0.0 | **Ratified**: 2025-12-27 | **Last Amended**: 2025-12-27
