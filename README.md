# Mission Control
### A Voice-Interactive AI Browser Agent

> Dispatch a task. The agent browses autonomously — and calls you when it's stuck.

Built for **CIS 6930 — Agentic AI** at the University of Florida.

---

## Team

| Member | Contribution |
|--------|-------------|
| **Hamza** | AI brain — browser agent, LLM integration, stuck detection, FastAPI backend, React frontend |
| **Arslaan** | Voice layer — Twilio integration, Whisper transcription, Flask webhook server, voice-human loop, Windows compatibility fixes |

---

## What It Does

1. You submit a task via the Mission Control web UI (e.g. `go to gmail.com and login`)
2. The browser agent autonomously navigates the web to complete it using GPT-4o-mini
3. If the agent gets stuck (login required, CAPTCHA, 2FA, etc.), it calls your phone via Twilio
4. You speak your response after the beep (e.g. your credentials)
5. Whisper transcribes your voice, injects it as context, and the agent resumes automatically

---

## Project Structure

```
Mission-Control/
├── agent/                  # AI browser agent (Hamza)
│   ├── browser.py          # browser-use Agent initialization
│   ├── loop.py             # Core agent loop with retry logic
│   ├── llm.py              # GPT-4o-mini wrapper for summarization
│   └── stuck_detector.py   # Keyword-based stuck detection
├── api/                    # FastAPI backend (Hamza)
│   ├── main.py             # FastAPI app with CORS
│   ├── models.py           # Pydantic request/response models
│   ├── state.py            # In-memory task state store
│   ├── routes/
│   │   └── tasks.py        # REST endpoints
│   └── services/
│       └── runner.py       # Background task runner
├── voice/                  # Voice layer (Arslaan)
│   ├── caller.py           # Twilio outbound call initiator
│   ├── handler.py          # TwiML builder + Whisper transcription
│   └── webhook.py          # Flask webhook server for Twilio callbacks
├── frontend/               # React + TypeScript UI (Hamza)
│   └── src/
│       ├── App.tsx
│       ├── components/     # Header, TaskInput, AgentPanel, etc.
│       ├── hooks/useTask.ts
│       └── api/tasks.ts
├── tests/                  # Test suite
│   ├── test_api.py         # 21 FastAPI endpoint tests
│   ├── test_browser.py     # 7 agent + LLM tests
│   └── test_voice.py       # 7 voice layer tests
├── main.py                 # CLI entry point (for testing without UI)
├── run.py                  # Production server entry point
├── requirements.txt
└── .env.example
```

---

## Prerequisites

- Python 3.11
- Node.js 18+
- A valid OpenAI API key (GPT-4o-mini + Whisper)
- A Twilio account with:
  - An active Twilio phone number
  - Your personal phone number verified as a Caller ID
- localtunnel (`npm install -g localtunnel`)

---

## From-Scratch Setup Guide

### Step 1 — Install Python 3.11

1. Go to https://www.python.org/downloads/release/python-3119/
2. Download **Windows installer (64-bit)**
3. Run the installer — **check "Add Python to PATH"** at the bottom
4. Verify:
```cmd
python --version
```

---

### Step 2 — Install Node.js

1. Go to https://nodejs.org/
2. Download the **LTS version** and install with default settings
3. Verify:
```cmd
node --version
npm --version
```

---

### Step 3 — Install localtunnel

```cmd
npm install -g localtunnel
```

---

### Step 4 — Install Git

1. Go to https://git-scm.com/download/win
2. Install with default settings
3. Verify:
```cmd
git --version
```

---

### Step 5 — Clone the repository

```cmd
git clone <github-repo-url>
cd Mission-Control-main
```

---

### Step 6 — Create a Python virtual environment

```cmd
python -m venv my_env
my_env\Scripts\activate.bat
```

You should see `(my_env)` at the start of your terminal line.

---

### Step 7 — Install Python dependencies

```cmd
pip install -r requirements.txt
playwright install
```

---

### Step 8 — Install frontend dependencies

```cmd
cd frontend
npm install
cd ..
```

---

### Step 9 — Get your API keys

**OpenAI:**
1. Go to https://platform.openai.com/
2. Sign up and add credits (minimum $5)
3. Go to API Keys → Create new key → copy it

**Twilio:**
1. Go to https://twilio.com and sign up
2. From the dashboard, copy your **Account SID** and **Auth Token**
3. Go to **Phone Numbers → Buy a Number** → buy any US number with Voice capability
4. Go to **Phone Numbers → Verified Caller IDs** → add and verify your personal phone number

---

### Step 10 — Configure environment variables

```cmd
copy .env.example .env
```

Open `.env` and fill in your values:

```env
OPENAI_API_KEY=sk-...
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX        # Your Twilio number
USER_PHONE_NUMBER=+1XXXXXXXXXX          # Your personal phone (must be verified)
WEBHOOK_BASE_URL=                       # Leave blank — fill in at runtime (Step 12)
```

Also create `frontend/.env`:

```cmd
echo VITE_API_URL=http://localhost:8000 > frontend\.env
```

---

## Running the Application

You need **3 terminals** open simultaneously. Follow this exact order every time.

### Terminal 1 — Start localtunnel FIRST

```cmd
lt --port 5050
```

You will see something like:
```
your url is: https://dull-frogs-poke.loca.lt
```

Copy that URL and paste it into your root `.env`:
```env
WEBHOOK_BASE_URL=https://dull-frogs-poke.loca.lt
```

> ⚠️ The tunnel URL changes every session. You must update `.env` and restart the backend each time.

---

### Terminal 2 — Start the backend

```cmd
my_env\Scripts\activate.bat
python run.py
```

You should see:
```
[Main] 🎙️  Flask voice webhook running on http://0.0.0.0:5050
[Main] 🚀 FastAPI agent API running on http://0.0.0.0:8000
INFO: Uvicorn running on http://127.0.0.1:8000
```

---

### Terminal 3 — Start the frontend

```cmd
cd frontend
npm run dev
```

You should see:
```
VITE ready
➜  Local: http://localhost:5173/
```

---

### Verify everything is working

| Service | URL | Expected |
|---------|-----|----------|
| Frontend | http://localhost:5173 | Mission Control UI loads |
| Backend API | http://localhost:8000/docs | FastAPI docs load |
| Voice webhook | http://127.0.0.1:5050/voice/health | `{"status":"ok"}` |
| Tunnel | https://your-url.loca.lt/voice/health | `{"status":"ok"}` |

---

## Using the Application

1. Open **http://localhost:5173**
2. Type a task in the input field (e.g. `go to youtube.com and search cats`)
3. Click **RUN AGENT**
4. Watch the agent work in real time via the logs panel
5. For tasks requiring credentials (e.g. `go to gmail.com and login`):
   - The agent will get stuck and **call your phone automatically**
   - Pick up and speak your response after the beep
   - The agent will resume with your transcribed response

---

## Running Tests

```cmd
my_env\Scripts\activate.bat
pytest tests/ -v
```

Expected output: **35 passed**

```
tests/test_api.py        21 passed   (API endpoint tests, no real calls)
tests/test_browser.py     7 passed   (agent tests, makes real OpenAI calls)
tests/test_voice.py       7 passed   (voice tests, no real Twilio calls)
```

> ⚠️ `test_browser.py` makes real OpenAI API calls and will consume a small amount of tokens.

---

## Architecture

```
User (Browser)
     │
     ▼
React Frontend (port 5173)
     │  REST API
     ▼
FastAPI Backend (port 8000)
     │
     ├── Background Task Runner
     │        │
     │        ▼
     │   browser-use Agent (GPT-4o-mini)
     │        │ stuck?
     │        ▼
     │   Stuck Detector (keyword analysis)
     │        │ yes
     │        ▼
     │   Twilio Caller ──────────► User's Phone
     │                                  │ speaks response
     │                                  ▼
     │   Flask Webhook (port 5050) ◄── Twilio Recording
     │        │
     │        ▼
     │   Whisper Transcription
     │        │
     │        ▼
     │   Context Re-injection
     │        │
     └────────► Agent resumes task
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `NotImplementedError` on startup | Use `python run.py`, not `uvicorn` directly |
| Twilio call fails with 401 | Check `TWILIO_ACCOUNT_SID` and `TWILIO_AUTH_TOKEN` in `.env` |
| Twilio call fails with 400 | Verify `USER_PHONE_NUMBER` in Twilio Verified Caller IDs |
| Call hangs up immediately | Localtunnel URL expired — restart localtunnel and update `.env` |
| Frontend shows blank page | Make sure backend is running on port 8000 |
| `429 Rate limit` errors | Wait 60 seconds and try again |
| Browser doesn't open | Run `playwright install` |
| `Module not found` errors | Make sure venv is activated and `pip install -r requirements.txt` was run |

---

## Code Attribution

### Written by Hamza
- `agent/` — browser agent, LLM integration, stuck detection, agent loop
- `api/` — FastAPI backend, routes, state management, models
- `frontend/` — React + TypeScript Mission Control UI
- `main.py` — CLI test script

### Written by Arslaan
- `voice/` — Twilio caller, TwiML handler, Flask webhook server
- `run.py` — dual-server startup script (FastAPI + Flask)
- `tests/test_voice.py` — voice layer test suite
- Windows `asyncio` `ProactorEventLoop` compatibility fixes

### Third-Party Libraries
| Library | Purpose | Source |
|---------|---------|--------|
| browser-use | Browser automation framework | https://github.com/browser-use/browser-use |
| OpenAI Python SDK | GPT-4o-mini reasoning + Whisper transcription | https://github.com/openai/openai-python |
| Twilio Python SDK | Outbound calls and webhook handling | https://github.com/twilio/twilio-python |
| FastAPI | REST API framework | https://fastapi.tiangolo.com |
| Flask | Lightweight webhook server | https://flask.palletsprojects.com |
| React + Vite | Frontend framework | https://react.dev |
| Playwright | Browser automation driver | https://playwright.dev |

---

## Environment Variables Reference

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key for GPT-4o-mini and Whisper |
| `TWILIO_ACCOUNT_SID` | Twilio Account SID from console.twilio.com |
| `TWILIO_AUTH_TOKEN` | Twilio Auth Token from console.twilio.com |
| `TWILIO_PHONE_NUMBER` | Your Twilio phone number (format: +12345678901) |
| `USER_PHONE_NUMBER` | Your personal phone number to receive calls |
| `WEBHOOK_BASE_URL` | Public localtunnel URL (changes each session) |

---

*CIS 6930 — Agentic AI | University of Florida*
