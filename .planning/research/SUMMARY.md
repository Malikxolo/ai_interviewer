# Research Summary: Interview Reviewer

**Domain**: AI-powered voice interview platform  
**Date**: 2025-04-22  
**Sources**: Azure OpenAI Realtime API documentation

---

## Key Findings

### Stack
- **Backend**: FastAPI with WebSocket support
- **AI**: Azure OpenAI GPT-4o Realtime API via WebSocket
- **PDF**: PyPDF2 for text extraction
- **Frontend**: Vanilla JS with Web Audio API
- **Audio**: PCM 16kHz mono, base64-encoded

### Critical Architecture Pattern
Browser cannot connect directly to Azure (auth exposure). Required:
```
Browser ←→ FastAPI WebSocket ←→ Azure Realtime WebSocket
```

### Table Stakes Features
1. PDF upload and resume text extraction
2. Real-time bidirectional audio streaming
3. AI interviewer with resume context
4. 7-8 turn limit with graceful verbal exit
5. Tool calling for structured results
6. Scorecard display (technical, communication, feedback)

### Differentiators
- **Cross-questioning**: AI picks terms from answers and drills deeper
- **Audio analysis**: Native model assesses clarity, confidence, fumbling
- **Strict turn discipline**: Hard limit with synchronized completion

### Major Pitfalls
1. **WebSocket lifecycle** — Handle `session.created`, proper auth headers
2. **Audio format** — Must be PCM 16kHz mono exactly
3. **Tool call timing** — Must come AFTER verbal farewell
4. **Audio sync** — Wait for playback queue to drain before showing results
5. **Turn counting** — Must track user message items only
6. **Token limits** — Resume text may need truncation

### Build Order
1. Backend foundation (FastAPI, upload, PDF parsing)
2. Azure WebSocket proxy (connection, forwarding)
3. System prompt & tools (interview behavior)
4. Frontend skeleton (screens, transitions)
5. Audio capture (getUserMedia, PCM encoding)
6. Audio playback (queue, completion detection)
7. Integration testing
8. UI polish

---

## Confidence Assessment

| Component | Confidence | Notes |
|-----------|------------|-------|
| FastAPI WebSocket | High | Well-documented, proven pattern |
| Azure Realtime API | High | Production-ready, clear event model |
| PDF Parsing | High | PyPDF2/pdfplumber mature libraries |
| Web Audio API | Medium | Browser compatibility considerations |
| Tool Calling | Medium | Timing coordination required |
| Cross-questioning | Medium | Depends on prompt engineering |

## Open Questions

1. Exact token limit for system instructions with resume injection
2. Browser compatibility for Web Audio API (especially mobile)
3. Optimal buffer sizes for audio streaming
4. Network resilience strategies for long interviews

## Research Files

- `STACK.md` — Technical stack recommendations
- `FEATURES.md` — Table stakes vs differentiators
- `ARCHITECTURE.md` — Component diagram and data flow
- `PITFALLS.md` — Critical mistakes to avoid
