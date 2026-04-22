# Roadmap: Interview Reviewer

**Created:** 2025-04-22  
**Project:** Interview Reviewer  
**Phases:** 5  
**Requirements:** 39 v1 requirements mapped

---

## Overview

| # | Phase | Goal | Requirements | Success Criteria |
|---|-------|------|--------------|------------------|
| 1 | Backend Foundation | FastAPI server with PDF upload and session management | UPLOAD-01 to UPLOAD-04, ENV-01 to ENV-04 | 8 |
| 2 | Azure WebSocket Proxy | Bidirectional proxy between browser and Azure Realtime API | WS-01 to WS-05, AUDIO-04, AUDIO-05, TOOL-02 to TOOL-04 | 10 |
| 3 | Interview Configuration | System prompt and tool schema for interview behavior | SESSION-01 to SESSION-10, TOOL-01 | 11 |
| 4 | Audio Capture | Browser microphone capture and PCM encoding | AUDIO-01, AUDIO-02 | 2 |
| 5 | Frontend Integration | Complete UI with audio playback and scorecard | WS-02, AUDIO-03, AUDIO-06 to AUDIO-08, TOOL-05, UI-01 to UI-12 | 18 |

---

## Phase Details

### Phase 1: Backend Foundation ✅ COMPLETE

**Goal:** FastAPI server with PDF upload and session management

**Requirements:**
- ✅ UPLOAD-01: User can upload PDF resume via `/upload_resume` endpoint
- ✅ UPLOAD-02: System extracts text from PDF using PyPDF2 or pdfplumber
- ✅ UPLOAD-03: System generates unique session_id associated with resume text
- ✅ UPLOAD-04: Endpoint returns session_id and resume text preview
- ✅ ENV-01: Backend reads Azure credentials from .env file
- ✅ ENV-02: Required variables: AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT
- ✅ ENV-03: Backend serves static frontend files
- ✅ ENV-04: Application runs locally with `uvicorn main:app --reload`

**Plans:** 1 plan (complete)

**Plan list:**
- [x] 01-01-PLAN.md — FastAPI backend with PDF upload and session management

**Success Criteria:**
1. ✅ `POST /upload_resume` accepts PDF and returns session_id
2. ✅ PDF text extraction works for standard resume formats
3. ✅ Environment variables load correctly from .env
4. ✅ Static files served at root URL
5. ✅ Server starts without errors

**UI hint:** no

**Completion:** 2025-04-22

---

### Phase 2: Azure WebSocket Proxy ✅ COMPLETE

**Goal:** Bidirectional proxy between browser and Azure Realtime API

**Requirements:**
- ✅ WS-01: Backend exposes WebSocket endpoint at `/ws/interview/{session_id}`
- ✅ WS-03: Backend establishes separate WebSocket connection to Azure OpenAI Realtime API
- ✅ WS-04: Backend handles authentication with Azure (endpoint, API key, deployment)
- ✅ WS-05: Backend forwards events bidirectionally between browser and Azure
- ✅ AUDIO-04: Backend forwards audio as `input_audio_buffer.append` events to Azure
- ✅ AUDIO-05: Backend receives `response.audio.delta` events from Azure
- ✅ TOOL-02: Backend receives `response.function_call_arguments.done` event
- ✅ TOOL-03: Backend parses JSON arguments from tool call
- ✅ TOOL-04: Backend stores review data in session

**Plans:** 1 plan (complete)

**Plan list:**
- [x] 02-02-PLAN.md — Bidirectional WebSocket proxy with Azure Realtime API

**Success Criteria:**
1. ✅ WebSocket connection established with Azure
2. ✅ Events forwarded correctly in both directions
3. ✅ Authentication headers properly set
4. ✅ `session.created` event can be received from Azure
5. ✅ Tool call arguments parsed and stored

**UI hint:** no

**Completion:** 2025-04-22

---

### Phase 3: Interview Configuration ✅ COMPLETE

**Goal:** System prompt and tool schema for interview behavior

**Requirements:**
- ✅ SESSION-01: Backend sends `session.update` event upon connection
- ✅ SESSION-02: System instructions include resume text and interview behavior rules
- ✅ SESSION-03: Instructions specify AI acts as senior technical interviewer
- ✅ SESSION-04: Instructions mandate questions strictly based on resume content
- ✅ SESSION-05: Instructions define 7-8 conversational turn limit
- ✅ SESSION-06: Instructions specify cross-questioning on specific terms from answers
- ✅ SESSION-07: Instructions require tracking audio clarity, fumbling, stuttering, confidence
- ✅ SESSION-08: Instructions specify graceful verbal farewell on final turn
- ✅ SESSION-09: Instructions mandate calling `submit_interview_review` tool after saying goodbye
- ✅ SESSION-10: Tools array includes `submit_interview_review` with proper schema
- ✅ TOOL-01: Azure model calls `submit_interview_review` after verbal farewell

**Success Criteria:**
1. ✅ System instructions properly formatted and injected
2. ✅ Tool schema includes all required fields (technical_score, communication_score, fumbled_or_stuttered, areas_of_improvement, detailed_review)
3. ✅ Interview behavior follows constraints (8 turns, cross-questioning, graceful exit)
4. ✅ Tool call triggered at correct timing
5. ✅ Resume text injected without truncation issues

**UI hint:** no

**Note:** This phase requires careful prompt engineering and testing.

**Completion:** 2025-04-22

---

### Phase 4: Audio Capture ✅ COMPLETE

**Goal:** Browser microphone capture and PCM encoding

**Requirements:**
- ✅ AUDIO-01: Frontend captures microphone audio using getUserMedia
- ✅ AUDIO-02: Audio is encoded to PCM 16kHz mono format

**Success Criteria:**
1. ✅ Microphone permission requested and handled
2. ✅ Audio captured in 16kHz PCM mono format
3. ✅ Base64 encoding works correctly
4. ✅ Audio chunks ready for transmission
5. ✅ Permission denial handled gracefully

**UI hint:** no

**Completion:** 2025-04-22

---

### Phase 5: Frontend Integration ✅ COMPLETE

**Goal:** Complete UI with audio playback and scorecard

**Requirements:**
- ✅ WS-02: Frontend connects to WebSocket when interview starts
- ✅ AUDIO-03: Frontend sends base64-encoded audio chunks to backend
- ✅ AUDIO-06: Backend forwards audio deltas to frontend
- ✅ AUDIO-07: Frontend decodes base64 and plays audio through Web Audio API
- ✅ AUDIO-08: Frontend maintains audio playback queue
- ✅ TOOL-05: Backend sends `{"type": "interview_complete", "data": <review_json>}` to frontend
- ✅ UI-01: Screen 1 — Resume upload interface with file picker
- ✅ UI-02: Screen 1 — Visual feedback during upload/processing
- ✅ UI-03: Screen 2 — Interview interface with pulsing microphone animation
- ✅ UI-04: Screen 2 — Visual indicator when AI is speaking vs listening
- ✅ UI-05: Screen 2 — Graceful handling of interview in progress
- ✅ UI-06: Frontend waits for audio playback queue to empty after receiving `interview_complete`
- ✅ UI-07: Screen 3 — Scorecard display with all review fields
- ✅ UI-08: Screen 3 — Technical score displayed (1-100)
- ✅ UI-09: Screen 3 — Communication score displayed (1-100)
- ✅ UI-10: Screen 3 — Fumbling/stuttering indicator displayed
- ✅ UI-11: Screen 3 — Areas of improvement text displayed
- ✅ UI-12: Screen 3 — Detailed review text displayed

**Success Criteria:**
1. ✅ Three-screen flow works: Upload → Interview → Scorecard
2. ✅ Pulsing mic animation shows AI state
3. ✅ Audio playback synchronized and complete before scorecard
4. ✅ All review fields displayed correctly
5. ✅ Responsive design works on standard browsers
6. ✅ Interview completes end-to-end with Azure

**UI hint:** yes

**Completion:** 2025-04-22

---

## Execution Order

Phases must be completed sequentially:

1. **Phase 1** → Backend foundation (independent)
2. **Phase 2** → Azure proxy (depends on Phase 1)
3. **Phase 3** → Interview config (depends on Phase 2)
4. **Phase 4** → Audio capture (can run parallel with Phase 3)
5. **Phase 5** → Frontend integration (depends on Phases 2, 3, 4)

---

## Risk Areas

| Phase | Risk | Mitigation |
|-------|------|------------|
| Phase 2 | Azure WebSocket auth complexity | Test connection separately first |
| Phase 3 | Prompt engineering for turn counting | Extensive testing with different resumes |
| Phase 3 | Tool call timing | Log all events to verify sequence |
| Phase 4 | Browser audio compatibility | Test on multiple browsers |
| Phase 5 | Audio sync between completion and playback | Queue tracking and completion detection |

---

## Definition of Done (Project)

- [x] User can upload PDF resume
- [x] AI interviewer conducts 7-8 turn voice interview
- [x] Questions based on resume content
- [x] Cross-questioning on specific terms
- [x] Graceful verbal farewell
- [x] Tool call submits structured review
- [x] Scorecard displays all metrics
- [x] End-to-end flow works reliably

**Project Completion Date:** 2025-04-22

---

*Roadmap created: 2025-04-22*
