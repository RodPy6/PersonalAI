# PersonalAI — Niki.404.OS

The chatbot of **[nikiforos.vip](https://nikiforos.vip)**: "Ψηφιακός Νικηφόρος", a digital version of me that answers questions about the site, its projects and its creator. It runs on a **local language model through Ollama**, with no paid cloud API.

I created it because it was a quick win: I had already built an AI tool for medical students. Later I migrated to a local AI model to get around token limits and improve privacy. This also lets me use models without built-in content filters, like Dolphin Mistral, for future apps where I set the rules myself.


![Niki.404.OS chatbot](screenshots/chatbot.png)

## Features

- **Persona chatbot** with its own personality, rules and facts about me
- **Multiple chat sessions** per user, each with an AI-generated title (and emoji)
- **Long-term memory per session**: every 10 messages the conversation is summarised, so the model remembers earlier topics without resending the whole history
- **Personalisation**: users can set their name and a short description, which the model uses when replying
- Greek by default, answering in English or Czech when the user writes in them
- Login through the platform's shared [Auth](https://github.com/RodPy6/Auth) session; all data deleted on request when a user deletes their account

## How a message is handled

```
user message
   │
   ├─ new session? → model generates a short title
   │
   ├─ build context: user's name/description + session summary + last 10 messages
   │
   ├─ POST to Ollama /api/chat (local, no streaming, thinking disabled)
   │
   ├─ save the exchange for display
   │
   └─ every 10th message → model rewrites the session summary
```

The persona and its rules live in an **Ollama Modelfile** (`SYSTEM` prompt), so they don't need to be sent with every request. Python only adds what changes per user and per session.

## Why a local model

The chatbot started on the Gemini API and moved to [Ollama](https://ollama.com) with Qwen 3:

- **No cost and no rate limits** for a non-commercial project
- **Privacy**: conversations never leave my server
- **Control** over the model, its parameters (temperature, response length, repetition penalty) and its system prompt

The trade-off is speed: replies depend on my hardware instead of a data centre.

## Error handling

Ollama's HTTP status codes are mapped to the platform's exceptions, so the logs show whose fault a failure was:

| Status | Meaning | Raised as |
|---|---|---|
| `400`, `404`, `429` | Bad request, unknown model name, too many requests | `OopsMyFaultError` (my configuration) |
| `500`, other | The model failed to generate | `APIError` |
| no response | Ollama down or timed out | `APIError` |

## Project structure

```
personal_ai_flask.py   Routes: chat, sessions, preferences, data erasure
api_handling.py        Ollama calls, session titles, memory summaries
ai_guidlines.py        Builds the per-user, per-session context
chatbot_db.py          SQLite queries (sessions, summaries, chat history, preferences)
central_intelligence.py  Shared platform settings (theme)
set_up.py              Creates the tables
exceptions.py          Custom exceptions
nikiforos_i18n.py      Greek / English translations shared across the platform
```

## Running it

Requires [Ollama](https://ollama.com) with a model created from the persona Modelfile:

```bash
ollama pull qwen3:8b
ollama create niki404os -f Modelfile-Niki404os
```

Then:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

set -a && . ./.env && set +a
python set_up.py
gunicorn -w 2 --timeout 300 -b 127.0.0.1:5001 personal_ai_flask:app
```

The long `--timeout` is needed because a local model on modest hardware can take a while, especially for a new session (title + reply).

### Environment variables

| Variable | Purpose |
|---|---|
| `AI_MODEL` | Ollama model name (e.g. `niki404os`) |
| `FLASK_SECRET_KEY`, `SESSION_COOKIE_DOMAIN` | Must match Auth, so the shared session cookie is accepted |
| `CENTRAL_DB_HOST`, `DB_USER`, `DB_PASSWORD`, `CENTRAL_DB_NAME` | Shared platform settings (theme) |

## Notes

- Based on an earlier project of mine, RodMed, an AI study tool for medical students.
- The frontend templates are generated with AI tools and are not part of this repository.
