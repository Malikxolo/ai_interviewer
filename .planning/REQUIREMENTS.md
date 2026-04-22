# Requirements: Interview Reviewer

**Defined:** 2025-04-22  
**Core Value:** Users receive realistic, personalized technical interview practice with detailed feedback on their technical knowledge, communication skills, and speaking clarity

---

## v1 Requirements

### Resume Upload

- [x] **UPLOAD-01**: User can upload PDF resume via `/upload_resume` endpoint
- [x] **UPLOAD-02**: System extracts text from PDF using PyPDF2 or pdfplumber
- [x] **UPLOAD-03**: System generates unique session_id associated with resume text
- [x] **UPLOAD-04**: Endpoint returns session_id and resume text preview

### WebSocket Connection

- [x] **WS-01**: Backend exposes WebSocket endpoint at `/ws/interview/{session_id}`
- [ ] **WS-02**: Frontend connects to WebSocket when interview starts
- [x] **WS-03**: Backend establishes separate WebSocket connection to Azure OpenAI Realtime API
- [x] **WS-04**: Backend handles authentication with Azure (endpoint, API key, deployment)
- [x] **WS-05**: Backend forwards events bidirectionally between browser and Azure

### Session Configuration

- [x] **SESSION-01**: Backend sends `session.update` event upon connection
- [x] **SESSION-02**: System instructions include resume text and interview behavior rules
- [x] **SESSION-03**: Instructions specify AI acts as senior technical interviewer
- [x] **SESSION-04**: Instructions mandate questions strictly based on resume content
- [x] **SESSION-05**: Instructions define 7-8 conversational turn limit
- [x] **SESSION-06**: Instructions specify cross-questioning on specific terms from answers
- [x] **SESSION-07**: Instructions require tracking audio clarity, fumbling, stuttering, confidence
- [x] **SESSION-08**: Instructions specify graceful verbal farewell on final turn
- [x] **SESSION-09**: Instructions mandate calling `submit_interview_review` tool after saying goodbye
- [x] **SESSION-10**: Tools array includes `submit_interview_review` with proper schema

### Audio Streaming

- [ ] **AUDIO-01**: Frontend captures microphone audio using getUserMedia
- [ ] **AUDIO-02**: Audio is encoded to PCM 16kHz mono format
- [ ] **AUDIO-03**: Frontend sends base64-encoded audio chunks to backend
- [x] **AUDIO-04**: Backend forwards audio as `input_audio_buffer.append` events to Azure
- [x] **AUDIO-05**: Backend receives `response.audio.delta` events from Azure
- [ ] **AUDIO-06**: Backend forwards audio deltas to frontend
- [ ] **AUDIO-07**: Frontend decodes base64 and plays audio through Web Audio API
- [ ] **AUDIO-08**: Frontend maintains audio playback queue

### Tool Calling

- [x] **TOOL-01**: Azure model calls `submit_interview_review` after verbal farewell
- [x] **TOOL-02**: Backend receives `response.function_call_arguments.done` event
- [x] **TOOL-03**: Backend parses JSON arguments from tool call
- [x] **TOOL-04**: Backend stores review data in session (technical_score, communication_score, fumbled_or_stuttered, areas_of_improvement, detailed_review)
- [ ] **TOOL-05**: Backend sends `{"type": "interview_complete", "data": <review_json>}` to frontend

### Frontend UI

- [ ] **UI-01**: Screen 1 — Resume upload interface with file picker
- [ ] **UI-02**: Screen 1 — Visual feedback during upload/processing
- [ ] **UI-03**: Screen 2 — Interview interface with pulsing microphone animation
- [ ] **UI-04**: Screen 2 — Visual indicator when AI is speaking vs listening
- [ ] **UI-05**: Screen 2 — Graceful handling of interview in progress
- [ ] **UI-06**: Frontend waits for audio playback queue to empty after receiving `interview_complete`
- [ ] **UI-07**: Screen 3 — Scorecard display with all review fields
- [ ] **UI-08**: Screen 3 — Technical score displayed (1-100)
- [ ] **UI-09**: Screen 3 — Communication score displayed (1-100)
- [ ] **UI-10**: Screen 3 — Fumbling/stuttering indicator displayed
- [ ] **UI-11**: Screen 3 — Areas of improvement text displayed
- [ ] **UI-12**: Screen 3 — Detailed review text displayed

### Environment & Deployment

- [x] **ENV-01**: Backend reads Azure credentials from .env file
- [x] **ENV-02**: Required variables: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT
- [x] **ENV-03**: Backend serves static frontend files
- [x] **ENV-04**: Application runs locally with `uvicorn main:app --reload`

---

## v2 Requirements

### Enhanced Features

- **HIST-01**: Persistent user accounts and interview history
- **MULTI-01**: Support for multiple interview types (behavioral, system design)
- **EXPORT-01**: Export interview results as PDF
- **SHARE-01**: Share scorecard via link

### Audio Improvements

- **NOISE-01**: Noise reduction for audio input
- **TRANSCRIPT-01**: Optional real-time transcript display

---

## Out of Scope

| Feature | Reason |
|---------|--------|
| Multi-language support | English only for v1 |
| Video interviews | Audio-only maintains focus, reduces complexity |
| Persistent user accounts | Session-based simplifies v1 |
| Real-time transcript | Audio-only experience |
| Mobile app | Web-first, mobile-responsive later |
| Resume editing capabilities | Parse-only scope |
| Alternative audio formats | PCM 16kHz mono is standard |
| OAuth login | Session-based, no auth needed |

---

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| UPLOAD-01 | Phase 1 | Complete |
| UPLOAD-02 | Phase 1 | Complete |
| UPLOAD-03 | Phase 1 | Complete |
| UPLOAD-04 | Phase 1 | Complete |
| WS-01 | Phase 2 | Complete |
| WS-02 | Phase 5 | Pending |
| WS-03 | Phase 2 | Complete |
| WS-04 | Phase 2 | Complete |
| WS-05 | Phase 2 | Complete |
| SESSION-01 | Phase 3 | Complete |
| SESSION-02 | Phase 3 | Complete |
| SESSION-03 | Phase 3 | Complete |
| SESSION-04 | Phase 3 | Complete |
| SESSION-05 | Phase 3 | Complete |
| SESSION-06 | Phase 3 | Complete |
| SESSION-07 | Phase 3 | Complete |
| SESSION-08 | Phase 3 | Complete |
| SESSION-09 | Phase 3 | Complete |
| SESSION-10 | Phase 3 | Complete |
| AUDIO-01 | Phase 4 | Pending |
| AUDIO-02 | Phase 4 | Pending |
| AUDIO-03 | Phase 5 | Pending |
| AUDIO-04 | Phase 2 | Complete |
| AUDIO-05 | Phase 2 | Complete |
| AUDIO-06 | Phase 5 | Pending |
| AUDIO-07 | Phase 5 | Pending |
| AUDIO-08 | Phase 5 | Pending |
| TOOL-01 | Phase 3 | Complete |
| TOOL-02 | Phase 2 | Complete |
| TOOL-03 | Phase 2 | Complete |
| TOOL-04 | Phase 2 | Complete |
| TOOL-05 | Phase 5 | Pending |
| UI-01 | Phase 5 | Pending |
| UI-02 | Phase 5 | Pending |
| UI-03 | Phase 5 | Pending |
| UI-04 | Phase 5 | Pending |
| UI-05 | Phase 5 | Pending |
| UI-06 | Phase 5 | Pending |
| UI-07 | Phase 5 | Pending |
| UI-08 | Phase 5 | Pending |
| UI-09 | Phase 5 | Pending |
| UI-10 | Phase 5 | Pending |
| UI-11 | Phase 5 | Pending |
| UI-12 | Phase 5 | Pending |
| ENV-01 | Phase 1 | Complete |
| ENV-02 | Phase 1 | Complete |
| ENV-03 | Phase 1 | Complete |
| ENV-04 | Phase 1 | Complete |

**Coverage:**
- v1 requirements: 39 total
- Mapped to phases: 39
- Unmapped: 0 ✓

---

*Requirements defined: 2025-04-22*  
*Last updated: 2025-04-22 after Phase 3 completion*
