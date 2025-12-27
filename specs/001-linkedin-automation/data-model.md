# Data Model: AutoLink Agent

**Feature**: 001-linkedin-automation  
**Date**: 2025-12-27

## Entities

### CuratedNews

Representa uma notícia encontrada durante a curadoria.

| Field | Type | Description |
|-------|------|-------------|
| title | string | Título da notícia |
| url | string | URL original do artigo |
| summary | string | Resumo breve (max 500 chars) |
| published_date | datetime | Data de publicação |
| theme | string | Tema relacionado (keyword) |
| scraped_at | datetime | Quando foi coletada |

### GeneratedPost

Representa um post criado para publicação no LinkedIn.

| Field | Type | Description |
|-------|------|-------------|
| id | string | UUID único |
| content | string | Texto completo do post |
| hashtags | list[string] | Lista de 3 hashtags |
| source_news | CuratedNews? | Notícia que originou o post |
| status | enum | draft, approved, published |
| created_at | datetime | Quando foi gerado |
| published_at | datetime? | Quando foi publicado |

### Interaction

Representa uma interação com post de terceiro.

| Field | Type | Description |
|-------|------|-------------|
| id | string | UUID único |
| post_url | string | URL do post no LinkedIn |
| action_type | enum | like, comment |
| comment_text | string? | Texto do comentário (se aplicável) |
| author_name | string | Nome do autor do post original |
| timestamp | datetime | Quando a interação ocorreu |
| success | bool | Se a ação foi bem-sucedida |

### DailyStats

Registros diários para controle de limites.

| Field | Type | Description |
|-------|------|-------------|
| date | date | Data do registro |
| posts_count | int | Posts publicados no dia |
| comments_count | int | Comentários feitos no dia |
| likes_count | int | Likes dados no dia |

## State Transitions

### GeneratedPost.status

```
draft --> approved --> published
  |           |
  v           v
 (deleted)  (deleted)
```

## Relationships

```
CuratedNews 1 <---> 0..1 GeneratedPost
Interaction * <---> 1 DailyStats (by date)
```

## Storage Format

Arquivo `data/history.json`:

```json
{
  "posts": [...],
  "interactions": [...],
  "daily_stats": {...}
}
```
