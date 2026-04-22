# Stack Research: Interview Reviewer

## Recommended Stack

### Backend
- **Framework**: FastAPI (Python) — async-native, WebSocket support excellent
- **PDF Parsing**: PyPDF2 (lightweight) or pdfplumber (better formatting preservation)
- **Azure Client**: `azure-openai` package with Realtime API support
- **WebSocket**: FastAPI native WebSocket for browser ↔ backend
- **Session Store**: In-memory dict (v1) — session-scoped only, no persistence needed

### Frontend
- **Vanilla JS** — no build step, fastest iteration
- **Web Audio API**: AudioContext for mic capture and playback
- **PCM 16kHz mono** — standard format for Azure OpenAI Realtime
- **getUserMedia** for microphone access

### AI Service
- **Azure OpenAI GPT-4o Realtime API** — native voice-to-voice
- **WebSocket connection** to Azure endpoint
- **Tool calling** for `submit_interview_review` function

## Audio Pipeline

```
Browser Mic → Web Audio API (16kHz PCM) → Base64 → FastAPI WebSocket
                                                                  ↓
Browser Speaker ← Web Audio API ← Base64 ← Azure Realtime API ← [Proxy]
```

## Key Azure Realtime Events

### Client → Azure
- `session.update` — Configure session with instructions, tools
- `input_audio_buffer.append` — Stream audio chunks
- `input_audio_buffer.commit` — Commit audio for processing
- `conversation.item.create` — Add resume text as context

### Azure → Client
- `session.created` — Connection established
- `response.audio.delta` — Audio chunks to play
- `response.audio.done` — Audio stream complete
- `response.function_call_arguments.done` — Tool call ready
- `response.done` — Response complete

## Authentication Pattern

Browser cannot connect directly to Azure (exposes API key). Required architecture:

```
Browser ←→ FastAPI (WebSocket) ←→ Azure Realtime API (WebSocket)
         (handles auth)           (authenticated)
```

## Tool Calling Flow

1. Configure `tools` array in `session.update`
2. Model decides to call `submit_interview_review`
3. Receive `response.function_call_arguments.done` event
4. Parse JSON arguments
5. Send completion to frontend
6. Close connection after final audio plays

## Confidence: High

All components are well-documented and Azure Realtime API is production-ready.
