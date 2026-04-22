# Interview Reviewer

## What This Is

An AI-powered web application that conducts real-time, voice-to-voice technical interviews. Users upload their resume (PDF), and the system uses Azure OpenAI's GPT-4o Realtime API to act as a senior technical interviewer, asking personalized questions based on the resume content and providing detailed post-interview feedback with scoring.

## Core Value

Users receive realistic, personalized technical interview practice with detailed feedback on their technical knowledge, communication skills, and speaking clarity — all from an AI interviewer that adapts questions based on their actual resume.

## Requirements

### Validated

(None yet — ship to validate)

### Active

- [ ] Users can upload PDF resumes and have text extracted
- [ ] Real-time WebSocket audio streaming between browser and Azure OpenAI
- [ ] AI interviewer asks questions strictly based on resume content
- [ ] Cross-questioning: AI picks specific terms from answers and drills deeper
- [ ] Interview limited to exactly 7-8 conversational turns with graceful verbal exit
- [ ] Audio analysis for speaking clarity, fumbling, stuttering, and confidence
- [ ] Post-interview tool calling to submit structured review data
- [ ] Frontend transitions: Upload → Interview (with pulsing mic) → Scorecard
- [ ] Audio playback completes before showing results

### Out of Scope

- Multi-language support — English only for v1
- Persistent user accounts or history — session-based only
- Alternative audio formats — PCM 16kHz mono only
- Real-time transcription display — audio-only interaction
- Multiple interview types — technical only, no behavioral
- Resume editing capabilities — parse-only

## Context

**Technical Environment:**
- Azure OpenAI GPT-4o Realtime API via WebRTC/WebSocket
- FastAPI backend with async WebSocket handling
- Browser Web Audio API for capture (getUserMedia)
- PDF parsing with PyPDF2/pdfplumber

**Key Technical Constraints:**
- Azure OpenAI Realtime API has specific event types and session management
- Audio must be PCM 16kHz mono for compatibility
- Tool calling must happen after verbal farewell
- Connection lifecycle must handle graceful shutdown after final audio plays

**Interview Mechanics:**
- 7-8 turn limit is strict to keep interviews focused
- Cross-questioning requires the model to track conversation state
- Audio quality assessment relies on the native audio model's capabilities

## Constraints

- **Tech Stack**: Python FastAPI, Vanilla JS frontend, Azure OpenAI Realtime API
- **Audio Format**: PCM 16kHz mono, base64-encoded
- **Deployment**: Requires Azure OpenAI credentials (endpoint, key, deployment)
- **Browser Support**: Modern browsers with Web Audio API support
- **Interview Duration**: Fixed 7-8 conversational turns

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Use Azure OpenAI Realtime API | Native voice-to-voice without STT/TTS pipeline | — Pending |
| WebSocket proxy architecture | Browser cannot connect directly to Azure (auth exposure) | — Pending |
| Session-based (no auth) | Simpler v1, no user management overhead | — Pending |
| Vanilla JS frontend | No build step, faster iteration | — Pending |
| PCM 16kHz mono audio | Standard format for OpenAI Realtime API | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `/gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2025-04-22 after initialization*
