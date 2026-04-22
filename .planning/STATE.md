# Project State: Interview Reviewer

**Current Phase:** 3 — Interview Configuration (Complete)  
**Last Updated:** 2025-04-22

---

## Project Reference

See: `.planning/PROJECT.md` (updated 2025-04-22)

**Core value:** Users receive realistic, personalized technical interview practice with detailed feedback on their technical knowledge, communication skills, and speaking clarity

**Current focus:** Phase 4 — Audio Capture

---

## Phase Status

| Phase | Status | Requirements | Complete |
|-------|--------|--------------|----------|
| 1: Backend Foundation | ✅ Complete | 8 | 8/8 |
| 2: Azure WebSocket Proxy | ✅ Complete | 10 | 10/10 |
| 3: Interview Configuration | ✅ Complete | 11 | 11/11 |
| 4: Audio Capture | ○ Not Started | 2 | 0/2 |
| 5: Frontend Integration | ○ Not Started | 18 | 0/18 |

---

## Current Context

### Completed
- Project initialized with PROJECT.md
- Config.json created with workflow preferences
- Domain research completed (Azure Realtime API patterns)
- Requirements defined with 39 REQ-IDs
- Roadmap created with 5 phases
- **Phase 1: Backend Foundation**
  - FastAPI application with PDF upload endpoint
  - PyPDF2 text extraction
  - Session management (in-memory)
  - Static file serving
  - Environment variable loading
  - Plan 01-01 complete (01-01-PLAN.md, SUMMARY.md)
- **Phase 2: Azure WebSocket Proxy**
  - WebSocket endpoint at `/ws/interview/{session_id}`
  - Bidirectional proxy to Azure Realtime API
  - Per-session connection pairs
  - Tool call capture and storage
  - Session validation and error handling
  - Plan 02-02 complete (02-02-PLAN.md, SUMMARY.md)
- **Phase 3: Interview Configuration**
  - System prompt builder with resume injection
  - submit_interview_review tool schema
  - Session update event on WebSocket connection
  - 8-turn interview limit configuration
  - Cross-questioning and tracking rules
  - Plan 03-03 complete (03-PLAN.md, 03-03-SUMMARY.md)

### In Progress
- None

### Blocked
- None

---

## Next Actions

1. Start Phase 4: Audio Capture
2. Implement frontend microphone access (getUserMedia)
3. Encode audio to PCM 16kHz mono format

---

## Recent Decisions

- **WebSocket Library:** websockets>=12.0 (async, clean API)
- **Connection Model:** Per-session pairs (browser ↔ Azure)
- **Message Handling:** Transparent passthrough without transformation
- **Tool Storage:** sessions[f"{session_id}_review"] pattern
- **Turn Counting:** AI tracks turns internally via system prompt
- **Tool Call Timing:** Prompt-engineered sequence (farewell → tool call)
- **Audio Format:** PCM 16kHz mono, base64-encoded

---

## Notes

- Project uses Azure OpenAI GPT-4o Realtime API
- Session-based (no persistent storage for v1)
- WebSocket proxy architecture required
- Audio format: PCM 16kHz mono
- Azure endpoint: `wss://{endpoint}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}`
- Interview configured with 8-turn limit, resume-based questions, and automated review submission

---

*State file — update after each phase transition*
