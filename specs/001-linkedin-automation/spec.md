# Feature Specification: AutoLink Agent - LinkedIn Automation

**Feature Branch**: `001-linkedin-automation`  
**Created**: 2025-12-27  
**Status**: Draft  
**Input**: User description: "Sistema de automação em Python que gerencia presença digital no LinkedIn com curadoria de conteúdo, criação de posts e engajamento comunitário."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Curadoria Automática de Notícias (Priority: P1)

O profissional deseja que o sistema busque automaticamente as notícias mais relevantes sobre seus temas de interesse (Geoprocessamento, Monitoramento Ambiental, Python para Engenharia) nas últimas 24 horas.

**Why this priority**: Esta funcionalidade é a base para todo o sistema. Sem conteúdo curado, não há posts nem engajamento significativo.

**Independent Test**: Pode ser testado executando a busca e verificando se retorna 3 notícias com título, URL e resumo.

**Acceptance Scenarios**:

1. **Given** palavras-chave configuradas, **When** o sistema executa a curadoria, **Then** retorna 3 notícias das últimas 24h com título, URL e resumo
2. **Given** nenhuma notícia encontrada para o tema, **When** o sistema executa busca, **Then** loga o resultado vazio e continua sem crashar

---

### User Story 2 - Geração de Post com IA (Priority: P1)

O profissional deseja que o sistema gere automaticamente um post formatado para LinkedIn baseado nas notícias curadas, com tom profissional de Engenheiro Florestal.

**Why this priority**: Posts de qualidade são o principal valor do sistema para construção de autoridade profissional.

**Independent Test**: Pode ser testado enviando um resumo de notícia e verificando se o post gerado contém Hook, Corpo, 3 Hashtags e Call to Action.

**Acceptance Scenarios**:

1. **Given** resumo de notícia curada, **When** o sistema gera post, **Then** retorna texto com Hook (2 linhas), Corpo (2-3 parágrafos), 3 Hashtags e Call to Action
2. **Given** post gerado, **When** usuário revisa, **Then** sistema PODE pausar para aprovação humana antes de publicar

---

### User Story 3 - Publicação Automática no LinkedIn (Priority: P2)

O profissional deseja que o sistema navegue até o LinkedIn e publique o post gerado automaticamente.

**Why this priority**: Automatiza a publicação, mas depende das stories P1 para ter conteúdo.

**Independent Test**: Pode ser testado navegando até página de criação de post, inserindo texto e clicando em publicar.

**Acceptance Scenarios**:

1. **Given** post aprovado e perfil Chrome autenticado, **When** sistema publica, **Then** post aparece no perfil do LinkedIn
2. **Given** limite diário atingido (1 post), **When** sistema tenta publicar, **Then** ação é bloqueada e logada

---

### User Story 4 - Engajamento Comunitário Automatizado (Priority: P2)

O profissional deseja que o sistema interaja (like + comentário) com posts relevantes sobre seus temas de interesse.

**Why this priority**: Aumenta visibilidade e networking, mas é menos crítico que publicar conteúdo próprio.

**Independent Test**: Pode ser testado buscando posts por palavra-chave e verificando se sistema consegue dar like e gerar/publicar comentário contextualizado.

**Acceptance Scenarios**:

1. **Given** busca por palavras-chave, **When** sistema encontra posts, **Then** interage com os 3 primeiros (não-anúncios) com like e comentário
2. **Given** post já comentado anteriormente (registrado em history.json), **When** sistema encontra mesmo post, **Then** pula para próximo
3. **Given** limite diário atingido (10 comentários), **When** sistema tenta comentar, **Then** ação é bloqueada e logada

---

### Edge Cases

- O que acontece quando o LinkedIn muda a interface e seletores quebram? Sistema deve logar erro e pular ação.
- O que acontece quando perfil Chrome não está autenticado? Sistema deve detectar e avisar usuário com mensagem clara.
- O que acontece quando perfil Chrome está corrompido? Sistema deve detectar e instruir usuário a recriar perfil.
- O que acontece quando API do LLM retorna erro? Sistema deve usar retry com backoff exponencial (3 tentativas) ou pular tarefa.
- O que acontece quando elemento não é encontrado em 10s? Sistema deve pular para próxima tarefa sem crashar.
- O que acontece quando LinkedIn apresenta CAPTCHA? Sistema deve pausar execução e notificar usuário para resolução manual.
- O que acontece quando LinkedIn detecta comportamento anormal? Sistema deve pausar por 24h e logar evento.
- O que acontece quando latência de rede afeta timing? Sistema deve ajustar delays dinamicamente baseado em tempo de resposta.
- O que acontece quando página carrega parcialmente? Sistema deve aguardar até timeout antes de tentar seletores.

## Requirements *(mandatory)*

### Functional Requirements

**Módulo 1: Curador de Conteúdo (The Scouter)**
- **FR-001**: Sistema DEVE aceitar lista de palavras-chave temáticas configuráveis
- **FR-002**: Sistema DEVE buscar as 3 notícias mais relevantes das últimas 24 horas usando DuckDuckGo. Critério de relevância: (1) correspondência exata de palavra-chave no título, (2) data mais recente, (3) domínios confiáveis (.gov, .edu, portais de notícias)
- **FR-003**: Sistema DEVE extrair Título, URL e resumo breve (máximo 500 caracteres) de cada notícia encontrada
- **FR-003a**: Sistema DEVE validar URLs extraídas (formato válido, domínio acessível) antes de processar
- **FR-003b**: Sistema DEVE retornar lista vazia (não erro) quando DuckDuckGo não retornar resultados

**Módulo 2: O Criador (The Copywriter)**
- **FR-004**: Sistema DEVE detectar provider LLM disponível na seguinte ordem: (1) OpenAI API (se OPENAI_API_KEY presente), (2) Ollama local (se OLLAMA_HOST presente)
- **FR-004a**: Sistema DEVE usar modelo GPT-4o para OpenAI ou llama3/mistral para Ollama
- **FR-004b**: Sistema DEVE enviar resumo da notícia para LLM com prompt estruturado:
  ```
  Você é um Engenheiro Florestal especializado em [temas]. 
  Crie um post profissional para LinkedIn baseado nesta notícia: {resumo}
  Formato obrigatório:
  - Hook: 2 linhas impactantes
  - Corpo: 2-3 parágrafos técnicos mas acessíveis
  - Hashtags: exatamente 3, relevantes ao tema
  - Call to Action: 1 linha engajadora
  ```
- **FR-004c**: Sistema DEVE implementar fallback automático: se OpenAI falhar após 3 tentativas, tentar Ollama (se disponível)
- **FR-005**: Sistema DEVE validar resposta LLM contém todos os elementos obrigatórios (Hook, Corpo, Hashtags, CTA)
- **FR-005a**: Sistema DEVE truncar post se exceder 3000 caracteres (limite LinkedIn)
- **FR-005b**: Sistema DEVE rejeitar resposta LLM se contiver conteúdo inapropriado (palavrões, linguagem ofensiva) e gerar novamente
- **FR-006**: Sistema PODE permitir aprovação humana antes de postar (flag --approve)
- **FR-006a**: Sistema DEVE logar custo estimado de API (tokens usados) para OpenAI

**Módulo 3: O Navegador (The Driver)**
- **FR-007**: Sistema DEVE usar Perfil de Usuário Persistente do Chrome (user-data-dir) para sessão
- **FR-008**: Sistema DEVE navegar até página de criação de posts, colar texto e clicar em publicar
- **FR-009**: Sistema DEVE buscar no LinkedIn pelas palavras-chave definidas
- **FR-010**: Sistema DEVE interagir com os 3 primeiros posts (não-anúncios): like + comentário contextualizado

**Requisitos Não-Funcionais (Críticos para Automação)**

**Stealth e Anti-Detecção:**
- **NFR-001**: Sistema NÃO DEVE usar seletores CSS fixos. DEVE preferir XPath relativo (ex: `//button[contains(text(), 'Publicar')]`) ou busca por texto com fallback hierárquico: (1) texto exato, (2) contains, (3) XPath por atributos aria-label
- **NFR-002**: Sistema DEVE inserir delays randômicos entre 4.5 e 12 segundos entre CADA ação visível (cliques, digitação, navegação)
- **NFR-003**: Sistema DEVE randomizar sequência de ações quando possível (ex: variar ordem de like/comentário, variar posts selecionados)
- **NFR-004**: Sistema NÃO DEVE simular movimento de mouse (explicitamente excluído para simplificar implementação inicial)
- **NFR-005**: Sistema DEVE limitar duração máxima de sessão a 30 minutos para evitar detecção por tempo de uso contínuo

**Limites de Segurança:**
- **NFR-006**: Sistema DEVE respeitar limites rígidos diários: máximo 1 post, 10 comentários, 15 likes por dia (sem exceções)
- **NFR-007**: Sistema DEVE pausar automaticamente por 24h se detectar possível shadowban ou restrição temporária

**Robustez e Recuperação:**
- **NFR-008**: Sistema DEVE continuar operando se elemento não for encontrado em 10s (logar erro, não crashar)
- **NFR-009**: Sistema DEVE usar retry com backoff exponencial (3 tentativas, 2s/4s/8s) para falhas de API LLM
- **NFR-010**: Sistema DEVE validar existência e integridade do perfil Chrome persistente antes de iniciar automação

**Performance e Recursos:**
- **NFR-011**: Sistema DEVE operar com consumo máximo de 500MB RAM e 30% CPU em média
- **NFR-012**: Sistema DEVE completar curadoria de notícias em menos de 2 minutos

**Integração de APIs:**
- **NFR-013**: Sistema DEVE usar timeout de 30 segundos para chamadas DuckDuckGo
- **NFR-014**: Sistema DEVE usar timeout de 60 segundos para chamadas LLM (geração de texto é mais lenta)
- **NFR-015**: Sistema DEVE implementar retry com backoff exponencial para APIs: 3 tentativas com intervalos de 2s, 4s, 8s
- **NFR-016**: Sistema DEVE logar todas as chamadas de API com: timestamp, provider, status, latência, tokens (se LLM)
- **NFR-017**: Sistema DEVE alertar usuário quando custo estimado OpenAI exceder $1.00/dia
- **NFR-018**: Sistema DEVE validar formato de resposta de APIs antes de processar (schema validation)
- **NFR-019**: Sistema DEVE continuar operação em modo degradado se DuckDuckGo estiver indisponível (pular curadoria)
- **NFR-020**: Sistema DEVE detectar falhas de conectividade de rede e pausar execução até conexão ser restaurada

**Métricas e Observabilidade:**
- **NFR-021**: Sistema DEVE detectar possível shadowban baseado em: (1) posts sem visualizações por 48h, (2) comentários sem respostas por 7 dias, (3) mensagens de erro do LinkedIn
- **NFR-022**: Sistema DEVE medir "simulação humana" via: (1) variação de delays (desvio padrão > 2s), (2) randomização de sequências (sem padrões repetitivos), (3) tempo total de sessão < 30min

### Key Entities

- **Notícia Curada**: Representa conteúdo encontrado na web. Atributos: título, URL, resumo, data de publicação, tema relacionado.
- **Post Gerado**: Representa conteúdo criado para LinkedIn. Atributos: texto completo, hashtags, status (rascunho/publicado), data de criação.
- **Interação**: Representa engajamento com post de terceiro. Atributos: URL do post, tipo (like/comentário), texto do comentário, data/hora.
- **Histórico**: Registro de todas as interações para evitar duplicatas. Atributos: URL do post, ação realizada, timestamp.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Sistema consegue buscar e retornar 3 notícias relevantes em menos de 2 minutos
- **SC-002**: Posts gerados seguem formato especificado (Hook + Corpo + Hashtags + CTA) em 100% dos casos
- **SC-003**: Sistema respeita limites de segurança (1 post/dia, 10 comentários/dia) sem exceções
- **SC-004**: Taxa de falha por elemento não encontrado resulta em recuperação graciosa (log + próxima tarefa) em 100% dos casos
- **SC-005**: Nenhum post/comentário é duplicado (mesmo conteúdo ou mesma URL) devido ao histórico de interações
- **SC-006**: Tempo médio entre ações fica entre 4.5 e 12 segundos (simulação humana)

## Assumptions

- Usuário possui conta no LinkedIn já autenticada via perfil Chrome persistente
- Perfil Chrome deve estar íntegro e não corrompido (sistema valida antes de iniciar)
- Usuário possui Chrome versão 120+ instalado
- Usuário possui chave de API do OpenAI OU Ollama instalado localmente (pelo menos um)
- Usuário aceita os termos de uso do LinkedIn (automação é de responsabilidade do usuário)
- Sistema será executado em ambiente Windows ou Linux com Chrome instalado
- Sistema assume que webdriver-manager gerencia atualizações automáticas do ChromeDriver
- Sistema assume conexão de internet estável (valida antes de iniciar, pausa se perder conexão)
- Dependências Python: selenium >=4.15.0, webdriver-manager >=4.0.0, openai >=1.0.0, duckduckgo-search >=4.0.0, python-dotenv >=1.0.0
