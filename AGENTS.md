# AGENTS.md — Interview Reviewer

This file provides context and workflow guidance for AI agents working on the Interview Reviewer project.

---

## Project Overview

**Interview Reviewer** is an AI-powered web application that conducts real-time, voice-to-voice technical interviews. Users upload their resume (PDF), and the system uses Azure OpenAI's GPT-4o Realtime API to act as a senior technical interviewer.

### Core Value
Users receive realistic, personalized technical interview practice with detailed feedback on their technical knowledge, communication skills, and speaking clarity.

### Key Features
- PDF resume upload and text extraction
- Real-time bidirectional audio streaming
- Resume-based questioning with cross-questioning
- 7-8 conversational turn limit with graceful exit
- Structured post-interview review via tool calling

---

## Architecture

```
Browser (Vanilla JS) ←→ FastAPI (WebSocket) ←→ Azure OpenAI Realtime API
```

### Tech Stack
- **Backend**: Python, FastAPI, WebSockets
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **AI**: Azure OpenAI GPT-4o Realtime API
- **PDF Parsing**: PyPDF2 or pdfplumber
- **Audio**: PCM 16kHz mono, base64-encoded

---

## Project Structure

```
interview_reviewer/
├── .planning/
│   ├── PROJECT.md          # Project context and requirements
│   ├── REQUIREMENTS.md     # REQ-IDs and traceability
│   ├── ROADMAP.md          # 5-phase execution plan
│   ├── STATE.md            # Current phase status
│   ├── config.json         # Workflow preferences
│   └── research/           # Domain research
│       ├── STACK.md
│       ├── FEATURES.md
│       ├── ARCHITECTURE.md
│       ├── PITFALLS.md
│       └── SUMMARY.md
├── main.py                 # FastAPI backend (to be created)
├── static/                 # Frontend files (to be created)
│   └── index.html
├── requirements.txt        # Python dependencies (to be created)
└── .env                    # Environment variables (user-created)
```

---

## Workflow

This project uses the GSD (Get Shit Done) workflow:

1. **Planning Phase** (`/gsd-discuss-phase N` → `/gsd-plan-phase N`)
2. **Execution Phase** (`/gsd-execute-phase N`)
3. **Verification** (`/gsd-verify-phase N`)
4. **Transition** (`/gsd-transition N`)

### Current State
- **Phase**: Not started
- **Next Step**: Phase 1 — Backend Foundation

---

## Critical Constraints

1. **Audio Format**: Must be PCM 16kHz mono for Azure compatibility
2. **WebSocket Proxy**: Browser cannot connect directly to Azure (auth exposure)
3. **Turn Limit**: Exactly 7-8 conversational turns
4. **Tool Call Timing**: `submit_interview_review` must be called AFTER verbal farewell
5. **Audio Sync**: Frontend must wait for audio playback to complete before showing results

---

## Environment Variables

Required in `.env`:
```
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT=gpt-4o-realtime-preview
```

---

## Azure Realtime API Key Events

### Client → Azure
- `session.update` — Configure session with instructions, tools
- `input_audio_buffer.append` — Stream audio chunks (base64 PCM)
- `input_audio_buffer.commit` — Commit audio for processing

### Azure → Client
- `session.created` — Connection established
- `response.audio.delta` — Audio chunks to play (base64)
- `response.audio.done` — Audio stream complete
- `response.function_call_arguments.done` — Tool call ready
- `response.done` — Response complete

---

## Tool Schema: submit_interview_review

```json
{
  "name": "submit_interview_review",
  "parameters": {
    "type": "object",
    "properties": {
      "technical_score": {"type": "number", "minimum": 1, "maximum": 100},
      "communication_score": {"type": "number", "minimum": 1, "maximum": 100},
      "fumbled_or_stuttered": {"type": "boolean"},
      "areas_of_improvement": {"type": "string"},
      "detailed_review": {"type": "string"}
    },
    "required": ["technical_score", "communication_score", "fumbled_or_stuttered", "areas_of_improvement", "detailed_review"]
  }
}
```

---

## Common Pitfalls

1. **WebSocket auth**: Use proper headers (`api-key`, `openai-beta: realtime=v1`)
2. **Audio format mismatch**: Ensure 16kHz PCM mono exactly
3. **Tool call timing**: Must come after verbal farewell, not before
4. **Audio sync**: Wait for playback queue to drain before showing results
5. **Turn counting**: Track user message items only

---

## Commands

```bash
# Run backend
uvicorn main:app --reload

# Install dependencies
pip install -r requirements.txt
```

---

## References

- `.planning/PROJECT.md` — Full project context
- `.planning/REQUIREMENTS.md` — All REQ-IDs
- `.planning/ROADMAP.md` — Phase breakdown
- `.planning/research/` — Domain research

---

*This file is auto-generated. Update manually when project context changes.*
