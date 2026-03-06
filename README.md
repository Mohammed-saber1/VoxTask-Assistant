<h1 align="center">🤖 VoxTask-Assistant</h1>

<p align="center">
  <strong>An AI-powered personal assistant built with FastAPI, Ollama (llama3.2), and Vapi AI</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Framework-FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/LLM-Ollama_llama3.2-FF6F00?style=for-the-badge" alt="Ollama"/>
  <img src="https://img.shields.io/badge/Voice-Vapi_AI-8B5CF6?style=for-the-badge" alt="Vapi"/>
  <img src="https://img.shields.io/badge/DB-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite"/>
  <img src="https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/License-Apache_2.0-blue?style=for-the-badge" alt="License"/>
</p>

<p align="center">
  Created with ❤️ by <strong><a href="https://github.com/Mohammed-saber1">Mohammed Saber</a></strong>
</p>

<p align="center">
  Manage your <b>todos</b>, <b>reminders</b>, and <b>calendar events</b> through natural language chat or voice — all processed <b>locally</b> on your machine. No data leaves your computer.
</p>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [How It Works — Flowchart](#-how-it-works--flowchart)
- [Sequence Diagram — Chat with Tools](#-sequence-diagram--chat-with-tools)
- [Project Structure](#-project-structure)
- [Directory & File Reference](#-directory--file-reference)
- [Getting Started](#-getting-started)
- [API Endpoints](#-api-endpoints)
- [Development](#-development)
- [Tech Stack](#-tech-stack)

---

## 🔍 Overview

This project is a **full-stack personal assistant** that combines:

| Feature | How It Works |
|---------|-------------|
| 💬 **Natural Language Chat** | Type a message like *"Remind me to call Mom"* — the LLM understands intent and calls the right tool |
| 🎙️ **Voice Interaction** | Speak to the assistant via the Vapi AI voice widget in your browser |
| 📝 **Todo Management** | Create, list, complete, and delete tasks |
| ⏰ **Reminder System** | Set reminders with low/medium/high importance |
| 📅 **Calendar Events** | Schedule events with start and end times |
| 📊 **Streamlit Dashboard** | Visual UI to manage everything and chat with the AI |

Everything runs **locally** with **Ollama** — your conversations and data never leave your machine.

---

## 🏗️ Architecture

The project follows the **Cookiecutter Data Science** layout, adapted for an NLP/LLM application:

```
┌──────────────────────────────────────────────────────────┐
│                    USER INTERFACES                       │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Chat (API)  │  │ Voice (Vapi) │  │  Dashboard   │    │
│  │  /chat/      │  │ /voice       │  │ (Streamlit)  │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │
│         └─────────┬───────┴─────────────────┘            │
├───────────────────┼──────────────────────────────────────┤
│              API LAYER (FastAPI)                         │
│  Routes → Schemas → Dependencies → Services              │
├───────────────────┼──────────────────────────────────────┤
│          ML / DATA SCIENCE CORE                          │
│  Features → Models (OllamaService) → Pipelines           │
├───────────────────┼──────────────────────────────────────┤
│              DATA LAYER                                  │
│  Ingestion → ORM Models → Repositories → SQLite          │
└──────────────────────────────────────────────────────────┘
```

---

## 🔄 How It Works — Flowchart

```mermaid
flowchart TD
    A["🧑 User"] -->|"Types message"| B["💬 /chat/ endpoint"]
    A -->|"Speaks"| C["🎙️ Vapi Voice Widget"]
    A -->|"Uses UI"| D["📊 Streamlit Dashboard"]

    C -->|"Tool call webhook"| E["🔗 /vapi/tool-call"]
    D -->|"HTTP requests"| B
    D -->|"HTTP requests"| F["🔌 CRUD Endpoints"]

    B --> G{"🤖 OllamaService"}
    E --> H["🔧 Direct DB Execution"]

    G -->|"1. Send message + tools"| I["🧠 Ollama LLM\n(llama3.2)"]
    I -->|"2. Tool call response"| G
    G -->|"3. Execute tool"| J["🗄️ Repository Layer"]
    J -->|"4. CRUD operation"| K[("💾 SQLite DB")]
    J -->|"5. Return result"| G
    G -->|"6. Send results back to LLM"| I
    I -->|"7. Natural language summary"| G
    G -->|"8. Reply to user"| B

    H --> J

    F --> L["📋 Service Layer"]
    L --> J

    style A fill:#4ade80,stroke:#22c55e,color:#000
    style I fill:#8b5cf6,stroke:#7c3aed,color:#fff
    style K fill:#3b82f6,stroke:#2563eb,color:#fff
    style G fill:#f59e0b,stroke:#d97706,color:#000
```

---

## 📊 Sequence Diagram — Chat with Tools

```mermaid
sequenceDiagram
    actor User
    participant API as FastAPI<br/>/chat/
    participant Svc as OllamaService
    participant LLM as Ollama LLM<br/>(llama3.2)
    participant Repo as Repository
    participant DB as SQLite

    User->>API: POST /chat/ {"message": "Create a todo to buy milk"}
    API->>Svc: chat(message, session_id)

    Note over Svc: Append user message to session history

    Svc->>LLM: chat(model, messages, tools)
    LLM-->>Svc: tool_call: createTodo(title="buy milk")

    Note over Svc: Execute the requested tool

    Svc->>Repo: save(Todo(title="buy milk"))
    Repo->>DB: INSERT INTO todos
    DB-->>Repo: id=1
    Repo-->>Svc: Todo(id=1, title="buy milk")

    Note over Svc: Send tool result back to LLM

    Svc->>LLM: chat(messages + tool_result)
    LLM-->>Svc: "I've created a todo 'buy milk' for you!"

    Svc-->>API: reply
    API-->>User: {"reply": "I've created a todo 'buy milk' for you!"}
```

---

## 📁 Project Structure

```
personal_assistant_voice_agent/
│
├── api/                          # 🌐 FastAPI HTTP Layer
│   ├── __init__.py
│   ├── main.py                   #     App entry point, CORS, lifespan, /voice
│   ├── dependencies.py           #     DI providers (DB sessions, repos, validation)
│   ├── routes/                   #     Endpoint handlers
│   │   ├── llm.py                #       /chat/, /chat/health, /vapi/tool-call
│   │   ├── todo.py               #       /create_todo/, /get_todos/, etc.
│   │   ├── reminder.py           #       /add_reminder/, /get_reminders/, etc.
│   │   ├── calendar_event.py     #       /add_calendar_entry/, etc.
│   │   └── call.py               #       /make_call/ (outbound Vapi calls)
│   ├── schemas/                  #     Pydantic I/O models
│   │   └── request_response.py   #       All request/response schemas
│   └── services/                 #     Business-logic orchestration
│       ├── todo_service.py       #       Todo CRUD service
│       ├── reminder_service.py   #       Reminder CRUD service
│       ├── calendar_event_service.py  #  Calendar CRUD service
│       └── call_service.py       #       Vapi outbound call service
│
├── src/                          # 🧪 ML / Data Science Core
│   ├── __init__.py
│   ├── main.py                   #     Legacy redirect → api.main
│   ├── data/                     #     Data layer
│   │   ├── ingestion.py          #       SQLAlchemy engine, SessionLocal, create_tables
│   │   ├── models.py             #       ORM models (Todo, Reminder, CalendarEvent)
│   │   ├── preprocessing.py      #       Text cleaning, chunking, arg normalisation
│   │   ├── validation.py         #       Schema checks, token-length validation
│   │   └── repositories.py       #       Generic BaseRepository + concrete repos
│   ├── features/                 #     Feature engineering
│   │   ├── engineering.py        #       TOOLS definitions, SYSTEM_PROMPT, context builder
│   │   └── selection.py          #       Relevance filtering (placeholder)
│   ├── models/                   #     Model management
│   │   ├── predict.py            #       OllamaService — LLM inference + tool execution
│   │   ├── train.py              #       Fine-tuning logic (placeholder)
│   │   ├── evaluate.py           #       BLEU/ROUGE metrics (placeholder)
│   │   └── registry.py           #       Model versioning (placeholder)
│   ├── pipelines/                #     Orchestration
│   │   ├── training_pipeline.py  #       End-to-end training (placeholder)
│   │   └── inference_pipeline.py #       End-to-end inference wrapper
│   └── utils/                    #     Shared utilities
│       ├── logger.py             #       Loguru setup + InterceptHandler
│       ├── config.py             #       YAML + .env → Pydantic AppSettings
│       └── helpers.py            #       JSON parsing, error handling
│
├── dashboard/                    # 📊 Streamlit Dashboard
│   ├── __init__.py
│   ├── app.py                    #     Dashboard orchestrator (tabs + sidebar)
│   ├── client.py                 #     Typed HTTP client for the FastAPI backend
│   └── components/               #     Reusable UI components
│       ├── chat_ui.py            #       AI chat interface
│       ├── todo_ui.py            #       Todo management panel
│       ├── reminder_ui.py        #       Reminder management panel
│       ├── calendar_ui.py        #       Calendar event panel
│       └── voice_ui.py           #       Voice assistant sidebar link
│
├── configs/                      # ⚙️ YAML Configuration
│   ├── model_config.yaml         #     Ollama model parameters
│   ├── training_config.yaml      #     Fine-tuning hyperparameters
│   └── logging_config.yaml       #     Log level, format, output path
│
├── data/                         # 📦 Data Storage
│   ├── raw/                      #     Unprocessed datasets
│   ├── processed/                #     Cleaned / transformed data
│   ├── external/                 #     Third-party data
│   └── interim/                  #     Intermediate processing artifacts
│
├── tests/                        # 🧪 Test Suite
│   ├── conftest.py               #     Shared fixtures (in-memory SQLite)
│   ├── unit/
│   │   └── test_imports.py       #     Smoke tests for all modules
│   └── integration/              #     Integration tests (placeholder)
│
├── docker/                       # 🐳 Containerisation
│   ├── Dockerfile                #     Python 3.11-slim, EXPOSE 8000
│   └── docker-compose.yml        #     App service with volume mounts
│
├── docs/                         # 📚 Documentation
│   ├── architecture.md           #     Architecture overview + design decisions
│   └── architecture_infographic.png
│
├── notebooks/                    # 📓 Jupyter Notebooks
│   └── README.md                 #     Notebook index
│
├── streamlit_app.py              # ▶️  Streamlit entry point → dashboard.app.run()
├── index.html                    # 🎙️  Standalone Vapi voice page (legacy)
├── Makefile                      # 🔧 setup, run, test, lint, train, clean
├── requirements.txt              # 📋 Python dependencies
├── .env.example                  # 🔑 Environment variable template
├── .gitignore                    # Git ignore rules
├── LICENSE                       # Apache 2.0
└── README.md                     # 📖 This file
```

---

## 📂 Directory & File Reference

### `api/` — FastAPI HTTP Layer

The HTTP interface. Receives requests from users, the Streamlit dashboard, and Vapi voice webhooks.

| File | Purpose |
|------|---------|
| `main.py` | Creates the FastAPI app, configures CORS, registers routers, sets up the `/voice` page, and runs database initialisation on startup via the lifespan handler. **This is the server entry point.** |
| `dependencies.py` | FastAPI dependency-injection providers: yields DB sessions, repository instances, and a reusable Vapi tool-call validator. |
| `routes/llm.py` | Three endpoints: `POST /chat/` (natural language chat via Ollama), `GET /chat/health` (Ollama health check), and `POST /vapi/tool-call` (Vapi voice webhook that executes tools directly). |
| `routes/todo.py` | CRUD endpoints for todos (`/create_todo/`, `/get_todos/`, `/complete_todo/`, `/delete_todo/`), each wrapped in the Vapi tool-call validation format. |
| `routes/reminder.py` | CRUD endpoints for reminders (`/add_reminder/`, `/get_reminders/`, `/delete_reminder/`). |
| `routes/calendar_event.py` | CRUD endpoints for calendar events (`/add_calendar_entry/`, `/get_calendar_entries/`, `/delete_calendar_entry/`). |
| `routes/call.py` | `POST /make_call/` — initiates an outbound voice call via the Vapi REST API. |
| `schemas/request_response.py` | All Pydantic models: `TodoCreate`, `TodoResponse`, `ReminderCreate`, `CalendarEventCreate`, `ChatRequest`, `ChatResponse`, `VapiRequest`, `ToolResponse`, etc. Single source of truth for API contracts. |
| `services/todo_service.py` | Thin orchestration between routes and `TodoRepository`. Handles create, list, complete, delete. |
| `services/reminder_service.py` | Orchestration for reminder operations. |
| `services/calendar_event_service.py` | Orchestration for calendar event operations. |
| `services/call_service.py` | Loads Vapi settings and makes authenticated HTTP calls to the Vapi API to initiate outbound calls. |

---

### `src/` — ML / Data Science Core

The computation engine. Contains everything the LLM uses to understand requests and act on them.

| File | Purpose |
|------|---------|
| `data/ingestion.py` | Sets up the SQLAlchemy engine and `SessionLocal` factory. Provides `create_tables()` called at startup to ensure the DB schema exists. |
| `data/models.py` | SQLAlchemy ORM classes: `Todo`, `Reminder`, `CalendarEvent`. Each maps to a SQLite table. |
| `data/preprocessing.py` | Text utilities: `clean_text()` for whitespace normalisation, `chunk_text()` for splitting long inputs, `normalize_tool_args()` for fixing malformed LLM outputs. |
| `data/validation.py` | `validate_schema()` validates dicts against Pydantic models, `validate_token_length()` estimates if text fits within token limits, `validate_required_fields()` checks for missing keys. |
| `data/repositories.py` | Generic `BaseRepository[T]` with async CRUD methods (`get_by_id`, `get_all`, `save`, `delete`). Concrete subclasses: `TodoRepository`, `ReminderRepository`, `CalendarEventRepository`. |
| `features/engineering.py` | **The brain's instructions**: defines the `TOOLS` list (10 function-calling schemas the LLM can invoke) and the `SYSTEM_PROMPT` that tells the model it's a personal assistant. |
| `features/selection.py` | Placeholder for future semantic relevance filtering — would prune irrelevant tools to reduce prompt size. |
| `models/predict.py` | `OllamaService` — the core inference engine. Manages multi-turn conversations, sends messages+tools to Ollama, executes tool calls against repositories, and returns the final text response. |
| `models/train.py` | Placeholder for LoRA / full fine-tuning workflows. |
| `models/evaluate.py` | Placeholder for BLEU, ROUGE, and LLM-as-judge evaluation. |
| `models/registry.py` | Placeholder for model versioning and checkpointing. |
| `pipelines/inference_pipeline.py` | High-level wrapper: provides `run_inference(message)` for using the OllamaService outside the API layer. |
| `pipelines/training_pipeline.py` | Placeholder for end-to-end training orchestration. |
| `utils/logger.py` | Configures **loguru** with console + rotating file sinks. `InterceptHandler` bridges stdlib `logging` so uvicorn/SQLAlchemy logs also flow through loguru. |
| `utils/config.py` | Loads `configs/*.yaml`, merges with `.env` via `python-dotenv`, and exposes a cached `AppSettings` Pydantic model with `OllamaSettings`, `VapiSettings`, `DatabaseSettings`, `LoggingSettings`. |
| `utils/helpers.py` | `parse_json_args()` handles string-or-dict arguments, `handle_service_error()` logs and raises HTTPException, `normalize_tool_args()` fixes dict-wrapped values. |

---

### `dashboard/` — Streamlit Dashboard

A modular Streamlit frontend that talks to the FastAPI backend via HTTP.

| File | Purpose |
|------|---------|
| `app.py` | Orchestrator — configures the page, renders the voice sidebar widget, and assembles the 4 tabs (Chat, Todos, Reminders, Calendar). |
| `client.py` | Typed HTTP client with functions for every API endpoint: `chat()`, `get_todos()`, `create_todo()`, `create_reminder()`, `add_calendar_event()`, etc. All responses are parsed through `_extract_result()`. |
| `components/chat_ui.py` | Scrollable chat interface with persistent session state and a sidebar health-check button. |
| `components/todo_ui.py` | Two-column layout: create form + quick actions (complete/delete) on the left, live data table on the right with status badges (`✅ Done` / `⏳ Pending`). |
| `components/reminder_ui.py` | Two-column layout with colour-coded importance badges (`🟢 Low` / `🟡 Medium` / `🔴 High`). |
| `components/calendar_ui.py` | Date + side-by-side time pickers, formatted datetime display in the event table. |
| `components/voice_ui.py` | Sidebar widget linking to the standalone `/voice` page (Vapi can't be embedded in Streamlit iframes). |

---

### `configs/` — Configuration Files

| File | Purpose |
|------|---------|
| `model_config.yaml` | Ollama model name, base URL, max tokens, temperature |
| `training_config.yaml` | Batch size, learning rate, epochs, LoRA parameters |
| `logging_config.yaml` | Log level, format string, output file path |

---

## 🚀 Getting Started

### Prerequisites

| Requirement | Details |
|---|---|
| **Python** | 3.9 or higher |
| **[Ollama](https://ollama.com/)** | Installed and running locally |
| **pip** | Python package manager |
| (Optional) **[Vapi AI](https://vapi.ai/)** | Account + API keys for voice calls |
| (Optional) **[ngrok](https://ngrok.com/)** | To expose local server for Vapi webhooks |

### Quick Start

**1. Clone the repository**

```bash
git clone https://github.com/Mohammed-saber1/VoxTask-Assistant.git
cd VoxTask-Assistant
```

**2. Create a virtual environment (recommended)**

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows
```

**3. Install dependencies**

```bash
make setup
# or manually:
pip install -r requirements.txt
```

**4. Configure environment variables**

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
VAPI_API_KEY=your_vapi_api_key_here        # optional, for voice
VAPI_PUBLIC_KEY=your_vapi_public_key_here   # optional, for voice
VAPI_API_URL=https://api.vapi.ai
```

**5. Pull the Ollama model**

```bash
ollama pull llama3.2
```

**6. Start the FastAPI server**

```bash
make run
# or manually:
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

**7. (Optional) Start the Streamlit dashboard**

Open a **second terminal** (keep the API server running):

```bash
streamlit run streamlit_app.py
```

**8. (Optional) Expose for Vapi voice webhooks**

If you want to use voice features with Vapi, expose your local server:

```bash
ngrok http 8000
```

Then set the ngrok URL as your Vapi webhook URL.

### 🔗 Access Points

| Service | URL |
|---|---|
| **API Docs (Swagger)** | http://localhost:8000/docs |
| **Voice UI** | http://localhost:8000/voice |
| **Streamlit Dashboard** | http://localhost:8501 |

---

## 🔌 API Endpoints

### Chat (Natural Language)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/chat/` | Send a message to the AI assistant |
| `GET` | `/chat/health` | Check Ollama backend connectivity |
| `POST` | `/vapi/tool-call` | Vapi voice webhook for tool execution |

### CRUD (Webhook Format)

| Domain | Endpoint | Action |
|--------|----------|--------|
| **Todo** | `POST /create_todo/` | Create a new todo |
| | `POST /get_todos/` | List all todos |
| | `POST /complete_todo/` | Mark a todo as done |
| | `POST /delete_todo/` | Delete a todo |
| **Reminder** | `POST /add_reminder/` | Create a reminder |
| | `POST /get_reminders/` | List all reminders |
| | `POST /delete_reminder/` | Delete a reminder |
| **Calendar** | `POST /add_calendar_entry/` | Create an event |
| | `POST /get_calendar_entries/` | List all events |
| | `POST /delete_calendar_entry/` | Delete an event |
| **Call** | `POST /make_call/` | Initiate an outbound voice call |

### Example

```bash
# Chat with the assistant
curl -X POST http://localhost:8000/chat/ \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a todo to buy groceries", "session_id": "demo"}'
```

---

## 🛠️ Development

```bash
make test    # Run the pytest suite
make lint    # Lint with ruff
make clean   # Remove __pycache__ and artifacts
```

### Docker

```bash
cd docker
docker-compose up --build
```

---

## 🧰 Tech Stack

| Layer | Technology | Role |
|-------|-----------|------|
| **Web Framework** | FastAPI | Async HTTP API with auto-generated docs |
| **LLM Runtime** | Ollama (llama3.2) | Local model inference with function calling |
| **Voice Platform** | Vapi AI | Browser-based voice widget + outbound calls |
| **ORM** | SQLAlchemy | Database abstraction and ORM models |
| **Database** | SQLite | Lightweight, zero-config persistence |
| **Validation** | Pydantic | Request/response schema enforcement |
| **Logging** | Loguru | Structured logging with rotation and colours |
| **Config** | PyYAML + python-dotenv | YAML configs merged with environment variables |
| **Dashboard** | Streamlit | Interactive web UI for data management |
| **Testing** | pytest | Unit and integration test framework |
| **Linting** | ruff | Fast Python linter and formatter |
| **Container** | Docker | Reproducible deployments |

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/Mohammed-saber1"><strong>Mohammed Saber</strong></a>
</p>
