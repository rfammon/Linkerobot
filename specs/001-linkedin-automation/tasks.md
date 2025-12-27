# Tasks: AutoLink Agent - LinkedIn Automation

**Input**: Design documents from `/specs/001-linkedin-automation/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅

**Tests**: Tests NOT included (not requested in feature specification). Add manually if needed.

**Organization**: Tasks grouped by user story for independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create project structure: `linkedin_bot/`, `linkedin_bot/modules/`, `linkedin_bot/data/`, `tests/`
- [x] T002 Initialize Python project with `requirements.txt` (selenium, webdriver-manager, openai, duckduckgo-search, python-dotenv, pytest)
- [x] T003 [P] Create `linkedin_bot/.env.example` with API key templates
- [x] T004 [P] Create `linkedin_bot/config.py` with keywords, limits, and paths configuration

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T005 Create `linkedin_bot/modules/__init__.py` with module exports
- [x] T006 [P] Implement `linkedin_bot/modules/logger.py` with structured logging and HistoryManager class
- [x] T007 [P] Create `linkedin_bot/data/history.json` with empty initial structure
- [x] T008 Implement base `linkedin_bot/modules/browser.py` with LinkedInDriver class skeleton (init, close, random_delay)
- [x] T009 Create `linkedin_bot/main.py` with CLI argument parsing (--curate, --generate, --publish, --engage, --approve, --full)

**Checkpoint**: Foundation ready - user story implementation can now begin

---

## Phase 3: User Story 1 - Curadoria Automática de Notícias (Priority: P1) 🎯 MVP

**Goal**: Buscar automaticamente 3 notícias relevantes sobre temas de interesse nas últimas 24h

**Independent Test**: Executar `python main.py --curate` e verificar se retorna 3 notícias com título, URL e resumo

### Implementation for User Story 1

- [x] T010 [US1] Implement `ContentScouter.__init__()` in `linkedin_bot/modules/content.py` with keywords parameter
- [x] T011 [US1] Implement `ContentScouter.search()` using duckduckgo-search library in `linkedin_bot/modules/content.py`
- [x] T012 [US1] Add `CuratedNews` dataclass in `linkedin_bot/modules/content.py` (title, url, summary, theme, scraped_at)
- [x] T013 [US1] Add error handling for empty results and API failures in `linkedin_bot/modules/content.py`
- [x] T014 [US1] Integrate ContentScouter with CLI --curate flag in `linkedin_bot/main.py`
- [x] T015 [US1] Add logging for curated news operations in `linkedin_bot/modules/content.py`

**Checkpoint**: User Story 1 complete - curadoria funcional e independente

---

## Phase 4: User Story 2 - Geração de Post com IA (Priority: P1)

**Goal**: Gerar post formatado para LinkedIn com Hook, Corpo, Hashtags e CTA baseado em notícia curada

**Independent Test**: Enviar resumo de notícia e verificar se post contém todos os elementos

### Implementation for User Story 2

- [x] T016 [US2] Implement `AIWriter.__init__()` in `linkedin_bot/modules/ai_writer.py` with LLM provider detection (OpenAI/Ollama)
- [x] T017 [US2] Create professional persona system prompt in `linkedin_bot/modules/ai_writer.py`
- [x] T018 [US2] Implement `AIWriter.generate_post()` in `linkedin_bot/modules/ai_writer.py`
- [x] T019 [US2] Add `GeneratedPost` dataclass in `linkedin_bot/modules/ai_writer.py` (content, hashtags, status, created_at)
- [x] T020 [US2] Add retry logic with exponential backoff for LLM API failures in `linkedin_bot/modules/ai_writer.py`
- [x] T021 [US2] Implement optional human approval prompt (--approve flag) in `linkedin_bot/main.py`
- [x] T022 [US2] Integrate AIWriter with CLI --generate flag in `linkedin_bot/main.py`
- [x] T023 [US2] Add logging for post generation operations in `linkedin_bot/modules/ai_writer.py`

**Checkpoint**: User Stories 1 AND 2 complete - pode curar notícias e gerar posts

---

## Phase 5: User Story 3 - Publicação Automática no LinkedIn (Priority: P2)

**Goal**: Navegar até LinkedIn e publicar post gerado automaticamente

**Independent Test**: Navegar até página de post, inserir texto e clicar em publicar

### Implementation for User Story 3

- [ ] T024 [US3] Implement Chrome profile loading with user-data-dir in `linkedin_bot/modules/browser.py`
- [ ] T025 [US3] Implement `LinkedInDriver.navigate_to_post_page()` in `linkedin_bot/modules/browser.py`
- [ ] T026 [US3] Implement `LinkedInDriver.publish_post()` with XPath selectors in `linkedin_bot/modules/browser.py`
- [ ] T027 [US3] Add daily limit check (max 1 post/day) using HistoryManager in `linkedin_bot/modules/browser.py`
- [ ] T028 [US3] Add random delays (4.5-12s) between actions in `linkedin_bot/modules/browser.py`
- [ ] T029 [US3] Add graceful error handling (10s timeout, skip on failure) in `linkedin_bot/modules/browser.py`
- [ ] T030 [US3] Integrate LinkedInDriver.publish_post with CLI --publish flag in `linkedin_bot/main.py`
- [ ] T031 [US3] Add logging for publish operations and daily stats in `linkedin_bot/modules/browser.py`

**Checkpoint**: User Stories 1, 2 AND 3 complete - fluxo completo de curadoria→geração→publicação

---

## Phase 6: User Story 4 - Engajamento Comunitário Automatizado (Priority: P2)

**Goal**: Interagir (like + comentário) com posts relevantes sobre temas de interesse

**Independent Test**: Buscar posts por keyword, dar like e publicar comentário contextualizado

### Implementation for User Story 4

- [ ] T032 [US4] Implement `LinkedInDriver.search_posts()` in `linkedin_bot/modules/browser.py`
- [ ] T033 [US4] Implement `LinkedInDriver.filter_ads()` to skip sponsored posts in `linkedin_bot/modules/browser.py`
- [ ] T034 [US4] Implement `LinkedInDriver.like_post()` in `linkedin_bot/modules/browser.py`
- [ ] T035 [US4] Implement `AIWriter.generate_comment()` for contextual comments in `linkedin_bot/modules/ai_writer.py`
- [ ] T036 [US4] Implement `LinkedInDriver.post_comment()` in `linkedin_bot/modules/browser.py`
- [ ] T037 [US4] Add duplicate check using history.json in `linkedin_bot/modules/browser.py`
- [ ] T038 [US4] Add daily limit checks (max 10 comments, 15 likes) in `linkedin_bot/modules/browser.py`
- [ ] T039 [US4] Integrate engagement with CLI --engage flag in `linkedin_bot/main.py`
- [ ] T040 [US4] Add logging for engagement operations in `linkedin_bot/modules/browser.py`

**Checkpoint**: All user stories complete - sistema de automação completo

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements affecting multiple user stories

- [ ] T041 [P] Implement --full flag to run complete workflow (curate→generate→approve→publish→engage) in `linkedin_bot/main.py`
- [ ] T042 [P] Add README.md with installation and usage instructions
- [ ] T043 Implement DailyStats tracking in `linkedin_bot/modules/logger.py`
- [ ] T044 [P] Code cleanup and docstrings in all modules
- [ ] T045 Run quickstart.md validation (manual test)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup - BLOCKS all user stories
- **User Stories (Phase 3-6)**: All depend on Foundational completion
- **Polish (Phase 7)**: Depends on all user stories being complete

### User Story Dependencies

- **US1 (Curadoria)**: No dependencies on other stories
- **US2 (Geração)**: Uses output from US1 (CuratedNews) but can be tested independently
- **US3 (Publicação)**: Uses output from US2 (GeneratedPost) but can be tested independently
- **US4 (Engajamento)**: Independent of US1-3, uses separate search flow

### Parallel Opportunities

```bash
# Phase 1 - All can run in parallel:
T003, T004

# Phase 2 - Can run in parallel:
T006, T007

# Phase 3 - Sequential (same file)

# Phase 7 - Can run in parallel:
T041, T042, T044
```

---

## Implementation Strategy

### MVP First (User Stories 1+2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1 (Curadoria)
4. Complete Phase 4: User Story 2 (Geração de Post)
5. **STOP and VALIDATE**: Test workflow curate→generate
6. Deploy/demo if ready

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 (Curadoria) → Test independently → First milestone
3. Add US2 (Geração) → Test independently → Can generate posts from news
4. Add US3 (Publicação) → Test independently → Full post workflow
5. Add US4 (Engajamento) → Test independently → Complete automation

---

## Summary

- **Total Tasks**: 45
- **Phase 1 (Setup)**: 4 tasks
- **Phase 2 (Foundational)**: 5 tasks
- **Phase 3 (US1 - Curadoria)**: 6 tasks
- **Phase 4 (US2 - Geração)**: 8 tasks
- **Phase 5 (US3 - Publicação)**: 8 tasks
- **Phase 6 (US4 - Engajamento)**: 9 tasks
- **Phase 7 (Polish)**: 5 tasks
- **MVP Scope**: Phases 1-4 (23 tasks)
