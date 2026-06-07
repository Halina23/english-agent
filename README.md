# 🇺🇸 English Agent — AI English Coach

A full-stack English learning agent focused on **listening**, **conversation**, and **reading** for intermediate (B1/B2) learners. Built with Python, FastAPI, React, and Google Gemini AI.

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
| AI | [Google Gemini API](https://aistudio.google.com) (gemini-1.5-flash) |
| Text-to-Speech | [Edge-TTS](https://github.com/rany2/edge-tts) (Microsoft, free) |
| Backend | FastAPI (Python 3.12) |
| Frontend | React 18 |
| Video | YouTube Data API v3 + youtube-transcript-api |
| Infra | Docker, Jenkins CI/CD |

---

## Quick Start

### 1. Clone and configure

```bash
git clone https://github.com/Halina23/english-agent
cd english-agent
cp .env.example .env
# Edit .env and add your API keys
```

### 2. Run backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

### 3. Run frontend

```bash
cd frontend
npm install
PORT=3001 npm start
```

---

## API Keys

| Key | Required | Free Tier | Where to get |
|-----|----------|-----------|-------------|
| `GEMINI_API_KEY` | ✅ Yes | Free, no credit card | [aistudio.google.com](https://aistudio.google.com) |
| `YOUTUBE_API_KEY` | ❌ Optional | 10,000 requests/day | [console.cloud.google.com](https://console.cloud.google.com) → YouTube Data API v3 |

Without `YOUTUBE_API_KEY`, mock/fallback videos are used.

---

## Architecture