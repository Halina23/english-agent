# US English Agent — AI English Coach

A full-stack English learning agent focused on **listening**, **conversation**, and **reading** for intermediate (B1/B2) learners. Built with Python, FastAPI, React, and Claude AI.

---

## Features

| Module | Description |
|--------|-------------|
| 💬 **Conversation** | Voice or text chat with AI coach "Alex". 8 scenarios including job interviews, travel, debate, and free chat. Real-time corrections in Portuguese after each message. |
| 🎧 **Listening Lab** | YouTube videos filtered by topic with synchronized subtitles. Shadow mode: record yourself repeating a line and get pronunciation feedback. |
| 📖 **Reading Sprint** | AI-generated 150–200 word texts on chosen topics. 3 comprehension questions. Grammar corrections in Portuguese. |

---

## Stack

| Layer | Technology |
|-------|-----------|
| AI | [Claude API](https://console.anthropic.com) (claude-opus-4-5) |
| Speech-to-Text | [Whisper](https://github.com/openai/whisper) (runs locally) |
| Text-to-Speech | [Edge-TTS](https://github.com/rany2/edge-tts) (Microsoft, free) |
| Backend | FastAPI (Python 3.11) |
| Frontend | React 18 |
| Video | YouTube Data API v3 + youtube-transcript-api |
| Infra | Docker, Jenkins CI/CD |

---

## Quick Start

### 1. Clone and configure

```bash
git clone https://github.com/YOUR_USERNAME/english-agent
cd english-agent
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Run backend

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Run frontend

```bash
cd frontend
npm install
npm start
# Opens at http://localhost:3000
```

### Or with Docker

```bash
docker-compose up --build
# Backend at http://localhost:8000
# Then start frontend separately: cd frontend && npm start
```

---

## API Keys

| Key | Required | Free Tier | Where to get |
|-----|----------|-----------|-------------|
| `ANTHROPIC_API_KEY` | ✅ Yes | $5 credit on signup | [console.anthropic.com](https://console.anthropic.com) |
| `YOUTUBE_API_KEY` | ❌ Optional | 10,000 requests/day | [console.cloud.google.com](https://console.cloud.google.com) → YouTube Data API v3 |

Without `YOUTUBE_API_KEY`, mock/fallback videos are used.

---

## Architecture

```
english-agent/
├── backend/
│   ├── main.py                    # FastAPI app
│   ├── routers/
│   │   ├── conversation.py        # /conversation/* endpoints
│   │   ├── listening.py           # /listening/* endpoints
│   │   ├── reading.py             # /reading/* endpoints
│   │   └── speech.py              # /speech/tts endpoint
│   └── services/
│       ├── ai_service.py          # Claude prompts and calls
│       ├── speech_service.py      # Whisper STT + Edge-TTS
│       └── video_service.py       # YouTube API + transcripts
├── frontend/
│   └── src/
│       ├── App.js                 # Root with sidebar navigation
│       ├── pages/
│       │   ├── Dashboard.js       # Home + streak tracker
│       │   ├── ConversationPage.js
│       │   ├── ListeningPage.js
│       │   └── ReadingPage.js
│       └── styles/global.css
├── docker-compose.yml
├── Jenkinsfile                    # CI/CD pipeline
└── .env.example
```

---

## DevOps / Portfolio Highlights

- **Docker**: Backend containerized with multi-stage build
- **Jenkins**: Full CI pipeline — lint → build → Docker build → health check
- **Whisper**: Local ML model, no external STT API needed
- **API design**: RESTful FastAPI with Pydantic validation

---

## Extending the Project

- Add a **spaced repetition vocabulary tracker** (save unknown words to SQLite)
- Add a **pronunciation score history** chart
- Deploy backend to a VPS with **Terraform + Nginx**
- Add **Electron wrapper** for a native desktop app experience

---

## License

MIT — use freely for portfolio, learning, or personal projects.
