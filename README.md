# AI Film Background Score Tool

Generate cinematic background scores based on scene mood, pacing, and genre.

## Demo

**Live Demo:** [https://ai-film-background-score-tool.onrender.com](https://ai-film-background-score-tool.onrender.com)

## Features

- Describe a film scene and get a detailed background score recommendation
- AI-powered analysis using OpenRouter / HuggingFace / Groq APIs
- Deterministic fallback when no API key is available
- Mood detection, instrumentation, tempo, key, dynamics, and structure suggestions

## Deploy on Render

1. Push this repo to GitHub
2. Go to [https://render.com](https://render.com) → **New** → **Web Service**
3. Connect your GitHub repo
4. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`
   - **Environment:** Python 3
   - **Instance Type:** Free

## Environment Variables

Set these in Render dashboard → Environment:

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | Optional | OpenRouter API key for AI responses |
| `HUGGINGFACE_API_KEY` | Optional | HuggingFace Inference API key |
| `GROQ_API_KEY` | Optional | Groq API key |

The app works without any API keys using local deterministic logic.

## Run Locally

```bash
pip install -r requirements.txt
python app.py
```

Open [http://localhost:8000](http://localhost:8000)

## API

**POST** `/solve`

```json
{"data": "a tense chase through dark alleys at night"}
```

Response:

```json
{"output": "🎬 Scene Mood: TENSE\n\n🎵 Recommended Score:\n  Key: F# Minor\n  Tempo: Allegro (130-160 BPM)\n  ..."}
```

## Files

- `app.py` — FastAPI backend
- `index.html` — Frontend
- `requirements.txt` — Dependencies
- `README.md` — This file
