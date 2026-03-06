# Architecture Overview

## High-Level Design

The project follows a **Cookiecutter Data Science** layout adapted for an **NLP/LLM application** — specifically a personal assistant powered by a local Ollama model with voice integration via Vapi AI.

```
project/
├── api/                        ← FastAPI HTTP layer
│   ├── main.py                 ← App creation, CORS, lifespan, /voice
│   ├── dependencies.py         ← DI providers (DB sessions, repos, tool-call validation)
│   ├── routes/
│   │   ├── llm.py              ← /chat/, /chat/health, /vapi/tool-call
│   │   ├── todo.py             ← /create_todo/, /get_todos/, …
│   │   ├── reminder.py         ← /add_reminder/, /get_reminders/, …
│   │   ├── calendar_event.py   ← /add_calendar_entry/, …
│   │   └── call.py             ← /make_call/
│   ├── schemas/
│   │   └── request_response.py ← All Pydantic request/response models
│   └── services/
│       ├── todo_service.py
│       ├── reminder_service.py
│       ├── calendar_event_service.py
│       └── call_service.py
│
├── src/                        ← ML/data science core
│   ├── data/
│   │   ├── ingestion.py        ← SQLAlchemy engine, SessionLocal, create_tables
│   │   ├── models.py           ← ORM models (Todo, Reminder, CalendarEvent)
│   │   ├── preprocessing.py    ← Text cleaning, chunking, arg normalisation
│   │   ├── validation.py       ← Schema checks, token-length validation
│   │   └── repositories.py     ← Generic BaseRepository + concrete repos
│   ├── features/
│   │   ├── engineering.py      ← TOOLS definitions, SYSTEM_PROMPT
│   │   └── selection.py        ← Relevance filtering (placeholder)
│   ├── models/
│   │   ├── predict.py          ← OllamaService (LLM inference + tool loop)
│   │   ├── train.py            ← Fine-tuning (placeholder)
│   │   ├── evaluate.py         ← BLEU/ROUGE metrics (placeholder)
│   │   └── registry.py         ← Model versioning (placeholder)
│   ├── pipelines/
│   │   ├── training_pipeline.py
│   │   └── inference_pipeline.py
│   └── utils/
│       ├── logger.py           ← Loguru + InterceptHandler
│       ├── config.py           ← YAML + .env → Pydantic AppSettings
│       └── helpers.py          ← JSON parsing, error handling
│
├── configs/                    ← YAML configuration files
├── data/                       ← Raw, processed, external, interim datasets
├── tests/                      ← pytest unit & integration tests
├── docker/                     ← Dockerfile + docker-compose.yml
├── frontend/                   ← Streamlit dashboard
└── notebooks/                  ← Exploration notebooks
```

## Data Flow

```
User Input → FastAPI Route → Service Layer → Repository → SQLite
                ↕                    ↕
         Pydantic Schemas    OllamaService (LLM + Tools)
                                     ↕
                              Tool Definitions
                           (src/features/engineering.py)
```

## Key Design Decisions

1. **`api/` vs `src/`**: The HTTP layer lives in `api/` (a top-level package), while the ML/data science core lives in `src/`. This separates "how we serve" from "what we compute".

2. **Centralized config**: All YAML and `.env` configuration flows through `src/utils/config.py` → `AppSettings`. No module loads its own env vars.

3. **Centralized logging**: Every module uses `src/utils/logger.py` → `get_logger(__name__)`. The `InterceptHandler` bridges stdlib logging so third-party libraries (uvicorn, sqlalchemy) also route through loguru.

4. **Repository pattern**: Database CRUD is abstracted into `src/data/repositories.py` with a generic `BaseRepository[T]` and concrete subclasses.
