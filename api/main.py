"""FastAPI application entry point.

Creates and configures the FastAPI application with CORS, lifespan
management, route registration, and the /voice UI endpoint.

Run with::

    uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from api.routes import calendar_event, call, llm, reminder, todo
from src.data.ingestion import create_tables
from src.utils.config import get_settings
from src.utils.logger import get_logger, setup_logging

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler — startup and shutdown hooks."""
    settings = get_settings()
    setup_logging(
        level=settings.logging.level,
        log_format=settings.logging.format,
        log_file=settings.logging.output_path,
    )
    logger.info("Starting application, initialising database…")
    create_tables()
    logger.info("Application startup complete!")
    yield
    logger.info("Application shutdown")


app = FastAPI(title="Personal Assistant Voice Agent", lifespan=lifespan)

# ── CORS ────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register routers ───────────────────────────────────────────────────────
app.include_router(todo.router)
app.include_router(reminder.router)
app.include_router(calendar_event.router)
app.include_router(call.router)
app.include_router(llm.router)


# ── Voice UI page ──────────────────────────────────────────────────────────
@app.get("/voice", response_class=HTMLResponse)
async def get_voice_ui(request: Request):
    """Serve a minimal Vapi Voice widget page for debugging."""
    settings = get_settings()
    public_key = settings.vapi.public_key or ""
    
    # Use the requested host (e.g., the ngrok URL) for the webhook callbacks
    scheme = request.headers.get("x-forwarded-proto", request.url.scheme)
    host = request.headers.get("x-forwarded-host", request.url.netloc)
    server_url = f"{scheme}://{host}/vapi/tool-call"

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Voice Assistant</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{
            font-family: 'Segoe UI', sans-serif;
            background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
            color: white;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }}
        .container {{
            text-align: center;
            padding: 40px;
            border-radius: 16px;
            background: rgba(255,255,255,0.05);
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255,255,255,0.1);
            max-width: 500px;
        }}
        h1 {{ font-size: 2rem; margin-bottom: 8px; }}
        p {{ color: #aaa; margin-bottom: 20px; font-size: 0.95rem; }}
        #status {{
            margin-top: 20px;
            padding: 10px;
            border-radius: 8px;
            font-size: 0.85rem;
            background: rgba(255,255,255,0.05);
        }}
        .success {{ color: #4ade80; }}
        .error {{ color: #f87171; }}
        .info {{ color: #60a5fa; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎙️ Voice Assistant</h1>
        <p>Click the button that appears below to start talking.</p>
        <div id="status" class="info">Loading Vapi SDK...</div>
    </div>

    <script>
        var statusEl = document.getElementById('status');

        function setStatus(msg, cls) {{
            statusEl.textContent = msg;
            statusEl.className = cls;
        }}

        window.onerror = function(msg, url, line, col, error) {{
            setStatus('JS Error: ' + msg, 'error');
            console.error('Global error:', msg, url, line, col, error);
            return true;
        }};

        window.addEventListener('unhandledrejection', function(event) {{
            setStatus('Promise Error: ' + event.reason, 'error');
            console.error('Unhandled rejection:', event.reason);
            event.preventDefault();
        }});
    </script>

    <script
        src="https://cdn.jsdelivr.net/gh/VapiAI/html-script-tag@latest/dist/assets/index.js"
        defer
        async
        onload="initVapi()"
        onerror="setStatus('Failed to load Vapi SDK from CDN', 'error')"
    ></script>

    <script>
        function initVapi() {{
            try {{
                setStatus('Vapi SDK loaded! Initializing...', 'info');

                var vapiInstance = window.vapiSDK.run({{
                    apiKey: "{public_key}",
                    assistant: {{
                        "name": "Personal Assistant",
                        "firstMessage": "Hi! I am your personal assistant. I can create todos, set reminders, and manage your calendar. What would you like to do?",
                        "voice": {{
                            "provider": "11labs",
                            "voiceId": "paula"
                        }},
                        "model": {{
                            "provider": "openai",
                            "model": "gpt-4o",
                            "messages": [
                                {{
                                    "role": "system",
                                    "content": "You are a personal assistant that helps manage todos, reminders, and calendar events. When users ask to create, list, complete, or delete items, use the appropriate tool. Always confirm what you did."
                                }}
                            ],
                            "tools": [
                                {{
                                    "type": "function",
                                    "async": false,
                                    "function": {{
                                        "name": "createTodo",
                                        "description": "Create a new todo/task item for the user",
                                        "parameters": {{
                                            "type": "object",
                                            "properties": {{
                                                "title": {{"type": "string", "description": "Title of the todo"}},
                                                "description": {{"type": "string", "description": "Optional description"}}
                                            }},
                                            "required": ["title"]
                                        }}
                                    }},
                                    "server": {{
                                        "url": "{server_url}"
                                    }}
                                }},
                                {{
                                    "type": "function",
                                    "async": false,
                                    "function": {{
                                        "name": "getTodos",
                                        "description": "List all todo items",
                                        "parameters": {{"type": "object", "properties": {{}}}}
                                    }},
                                    "server": {{
                                        "url": "{server_url}"
                                    }}
                                }},
                                {{
                                    "type": "function",
                                    "async": false,
                                    "function": {{
                                        "name": "addReminder",
                                        "description": "Create a new reminder",
                                        "parameters": {{
                                            "type": "object",
                                            "properties": {{
                                                "reminder_text": {{"type": "string", "description": "Text of the reminder"}},
                                                "importance": {{"type": "string", "description": "low, medium, or high"}}
                                            }},
                                            "required": ["reminder_text", "importance"]
                                        }}
                                    }},
                                    "server": {{
                                        "url": "{server_url}"
                                    }}
                                }},
                                {{
                                    "type": "function",
                                    "async": false,
                                    "function": {{
                                        "name": "getReminders",
                                        "description": "List all reminders",
                                        "parameters": {{"type": "object", "properties": {{}}}}
                                    }},
                                    "server": {{
                                        "url": "{server_url}"
                                    }}
                                }},
                                {{
                                    "type": "function",
                                    "async": false,
                                    "function": {{
                                        "name": "addCalendarEntry",
                                        "description": "Add a calendar event",
                                        "parameters": {{
                                            "type": "object",
                                            "properties": {{
                                                "title": {{"type": "string", "description": "Event title"}},
                                                "description": {{"type": "string", "description": "Event description"}},
                                                "event_from": {{"type": "string", "description": "Start datetime ISO-8601"}},
                                                "event_to": {{"type": "string", "description": "End datetime ISO-8601"}}
                                            }},
                                            "required": ["title", "event_from", "event_to"]
                                        }}
                                    }},
                                    "server": {{
                                        "url": "{server_url}"
                                    }}
                                }},
                                {{
                                    "type": "function",
                                    "async": false,
                                    "function": {{
                                        "name": "getCalendarEntries",
                                        "description": "List all calendar events",
                                        "parameters": {{"type": "object", "properties": {{}}}}
                                    }},
                                    "server": {{
                                        "url": "{server_url}"
                                    }}
                                }}
                            ]
                        }}
                    }},
                    config: {{}}
                }});

                setStatus('Ready! Click the button to start a voice call.', 'success');
            }} catch (err) {{
                setStatus('Init Error: ' + err.message, 'error');
                console.error('Vapi init error:', err);
            }}
        }}
    </script>
</body>
</html>"""
    return HTMLResponse(content=html_content)


if __name__ == "__main__":
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)
