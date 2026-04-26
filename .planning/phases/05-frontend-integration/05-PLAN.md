---
phase: 5
plan: 05
name: Frontend Integration
type: implementation
autonomous: true
wave: 1
depends_on: [04-04]
requirements:
  - FRONTEND-01
  - FRONTEND-02
  - FRONTEND-03
  - FRONTEND-04
  - FRONTEND-05
  - FRONTEND-06
  - FRONTEND-07
  - FRONTEND-08
  - FRONTEND-09
  - FRONTEND-10
  - FRONTEND-11
  - FRONTEND-12
  - FRONTEND-13
  - FRONTEND-14
  - FRONTEND-15
  - FRONTEND-16
  - FRONTEND-17
  - FRONTEND-18
---

# Phase 5: Frontend Integration Plan

## Objective
Integrate all components into a complete three-screen web application with bidirectional audio streaming, AI response playback, and interview scorecard display.

## Context
- Phases 1-4 complete with working backend, WebSocket proxy, interview configuration, and audio capture
- static/index.html has AudioCapture class ready for WebSocket integration
- main.py captures tool calls but doesn't forward to frontend
- Need AudioPlayer for AI audio, InterviewApp for coordination, and three-screen UI flow

## Tasks

### Task 1: Update main.py - Forward interview_complete events
**Type:** auto
**Depends:** None

Add `interview_complete` event forwarding to WebSocket handler:
- When `response.function_call_arguments.done` received with `submit_interview_review`
- Send `{"type": "interview_complete", "data": <review_json>}` to frontend via WebSocket
- Forward after storing in sessions (existing behavior)

**Done Criteria:**
- [ ] Backend sends interview_complete message to frontend when tool call received
- [ ] Review data properly JSON-encoded in message
- [ ] Existing behavior (storing review) preserved

---

### Task 2: Create AudioPlayer class
**Type:** auto
**Depends:** None

Add AudioPlayer class to static/index.html:
- Queue-based PCM audio playback
- 500ms buffer (5 chunks at 100ms each) before starting playback
- Decode base64 PCM16 to Float32 array
- Use Web Audio API (AudioContext at 16kHz)
- Play chunks sequentially, waiting for each to complete

**Done Criteria:**
- [ ] AudioPlayer class defined with initialize(), addChunk(), playQueue()
- [ ] Base64 decoding converts PCM16 to Float32 correctly
- [ ] Playback starts after 5 chunks accumulated
- [ ] Queue drains completely before isPlaying resets

---

### Task 3: Create InterviewApp class
**Type:** auto
**Depends:** [Task 1, Task 2]

Add InterviewApp class to coordinate all components:
- WebSocket connection management
- Message routing (response.audio.delta → AudioPlayer, interview_complete → scorecard)
- State management (connecting, speaking, listening, completed)
- Audio capture integration (send chunks via input_audio_buffer.append)
- Screen transitions

**Done Criteria:**
- [ ] InterviewApp connects WebSocket when Start Interview clicked
- [ ] Audio chunks sent via WebSocket as input_audio_buffer.append events
- [ ] Incoming audio queued for playback
- [ ] State transitions: connecting → speaking → listening → completed
- [ ] interview_complete triggers scorecard after audio queue + 2s delay

---

### Task 4: Implement Three-Screen UI
**Type:** auto
**Depends:** [Task 3]

Update HTML/CSS for three-screen flow:

**Screen 1 - Upload (existing, verify working):**
- File picker for PDF
- Upload progress indicator
- Resume text preview
- "Start Interview" button

**Screen 2 - Interview (new):**
- Pulsing mic animation
- Status text ("Connecting..." → "AI Speaking..." → "Listening...")
- "End Interview" button
- Connection status indicator

**Screen 3 - Scorecard (new):**
- Technical score display (1-100)
- Communication score display (1-100)
- Fumbled/stuttered badge (Yes/No)
- Areas of improvement section
- Detailed review text
- "Start New Interview" button

**Done Criteria:**
- [ ] All three screens defined with proper visibility toggling
- [ ] Screen transitions work correctly
- [ ] Scorecard displays all review fields
- [ ] Start New Interview button resets to Screen 1

---

### Task 5: Add CSS animations and styling
**Type:** auto
**Depends:** [Task 4]

Add CSS for:
- Pulsing mic animation during AI speech
- Screen transitions (fade/slide effects)
- Scorecard layout and score visualization
- Status text styling
- Responsive design for scorecard

**Done Criteria:**
- [ ] Pulsing animation keyframes defined
- [ ] Screen transition animations smooth
- [ ] Scorecard has visual score indicators (progress bars or similar)
- [ ] Mobile-responsive scorecard layout

---

## Verification

1. **Integration Test:** Upload PDF → Start Interview → Complete 8-turn interview → Verify scorecard displays
2. **Audio Flow Test:** Verify audio flows bidirectionally (user speech captured, AI speech played)
3. **State Test:** Verify status text updates correctly through interview lifecycle
4. **Completion Test:** Verify scorecard appears after audio queue drains + 2s delay

## Success Criteria
- [ ] Three-screen UI works end-to-end
- [ ] Bidirectional audio streaming functional
- [ ] AI responses played through speakers
- [ ] Interview scorecard displays all fields
- [ ] Application can complete full interview cycle

## Output
- Updated main.py with interview_complete forwarding
- Updated static/index.html with AudioPlayer, InterviewApp, three-screen UI
- 05-SUMMARY.md
