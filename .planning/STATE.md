# Project State: Interview Reviewer

**Current Phase:** 2 — Azure WebSocket Proxy (Complete)  
**Last Updated:** 2025-04-22

---

## Project Reference

See: `.planning/PROJECT.md` (updated 2025-04-22)

**Core value:** Users receive realistic, personalized technical interview practice with detailed feedback on their technical knowledge, communication skills, and speaking clarity

**Current focus:** Phase 3 — Interview Configuration

---

## Phase Status

| Phase | Status | Requirements | Complete |
|-------|--------|--------------|----------|
| 1: Backend Foundation | ✅ Complete | 8 | 8/8 |
| 2: Azure WebSocket Proxy | ✅ Complete | 10 | 10/10 |
| 3: Interview Configuration | ○ Not Started | 11 | 0/11 |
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

### In Progress
- None

### Blocked
- None

---

## Next Actions

1. Start Phase 3: Interview Configuration
2. Define system prompt and tool schema for interview behavior
3. Configure Azure session with instructions and tools

---

## Recent Decisions

- **WebSocket Library:** websockets>=12.0 (async, clean API)
- **Connection Model:** Per-session pairs (browser ↔ Azure)
- **Message Handling:** Transparent passthrough without transformation
- **Tool Storage:** sessions[f"{session_id}_review"] pattern

---

## Notes

- Project uses Azure OpenAI GPT-4o Realtime API
- Session-based (no persistent storage for v1)
- WebSocket proxy architecture required
- Audio format: PCM 16kHz mono
- Azure endpoint: `wss://{endpoint}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}`

---

*State file — update after each phase transition*
