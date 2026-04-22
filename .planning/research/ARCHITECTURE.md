# Architecture Research: Interview Reviewer

## System Components

```
┌─────────────────┐
│   Browser       │
│  (Vanilla JS)   │
│                 │
│ • Upload UI     │
│ • Audio capture │
│ • Audio playback│
│ • Pulsing mic   │
│ • Scorecard     │
└────────┬────────┘
         │ WebSocket
         │ (ws://localhost:8000/ws/interview/{session_id})
         ▼
┌─────────────────────────────┐
│   FastAPI Backend           │
│                             │
│ • POST /upload_resume       │
│ • WebSocket /ws/interview/* │
│ • PDF text extraction       │
│ • Session management        │
└────────┬────────────────────┘
         │ WebSocket
         │ (wss://{azure_endpoint}/openai/realtime)
         ▼
┌─────────────────────────────┐
│   Azure OpenAI Realtime API │
│                             │
│ • GPT-4o Realtime model     │
│ • Voice-to-voice inference  │
│ • Tool calling              │
│ • Audio analysis            │
└─────────────────────────────┘
```

## Data Flow

### 1. Resume Upload Phase
```
Browser → POST /upload_resume (PDF)
                ↓
FastAPI → Extract text (PyPDF2)
                ↓
FastAPI → Generate session_id
                ↓
Browser ← {session_id, resume_text_preview}
```

### 2. Interview Phase (WebSocket)
```
Browser → WS connect /ws/interview/{session_id}
                ↓
FastAPI → session.update to Azure
          (inject resume text in instructions)
                ↓
Loop:
  Browser → input_audio_buffer.append (base64 PCM)
                  ↓
  FastAPI → forward to Azure
                  ↓
  Azure   → response.audio.delta (base64)
                  ↓
  FastAPI → forward to Browser
                  ↓
  Browser → queue and play audio
```

### 3. Completion Phase
```
Azure   → response.function_call_arguments.done
                ↓
FastAPI → Parse submit_interview_review JSON
                ↓
FastAPI → Store results in session
                ↓
FastAPI → Send {type: "interview_complete", data: {...}} to Browser
                ↓
Browser → Wait for audio queue to drain
                ↓
Browser → Transition to Scorecard UI
```

## Session State Management

```python
sessions: Dict[str, SessionData] = {
    "session_id": {
        "resume_text": str,
        "interview_results": Optional[dict],
        "turn_count": int,
        "azure_ws": WebSocketConnection,
    }
}
```

## Build Order

1. **Backend foundation** — FastAPI, upload endpoint, PDF parsing
2. **Azure WebSocket proxy** — Connection management, event forwarding
3. **System prompt & tools** — Interview behavior, submit_interview_review schema
4. **Frontend skeleton** — HTML structure, screen transitions
5. **Audio capture** — getUserMedia, AudioContext, PCM encoding
6. **Audio playback** — Queue management, completion detection
7. **Integration** — End-to-end flow testing
8. **UI polish** — Pulsing mic, scorecard styling

## Key Technical Decisions

- **No database** — In-memory sessions, stateless design
- **WebSocket proxy** — Browser never sees Azure credentials
- **PCM 16kHz mono** — Standard format, no transcoding needed
- **Session-based** — No user accounts, simpler v1
