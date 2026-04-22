---
phase: "3"
plan: "03"
name: "Interview Configuration"
type: auto
autonomous: true
wave: 3
depends_on: ["02-02"]
requirements:
  - SESSION-01
  - SESSION-02
  - SESSION-03
  - SESSION-04
  - SESSION-05
  - SESSION-06
  - SESSION-07
  - SESSION-08
  - SESSION-09
  - SESSION-10
  - TOOL-01
---

# Phase 3 Plan: Interview Configuration

## Objective

Configure the Azure Realtime API session with system instructions and tool schema to create a realistic senior technical interviewer persona. This transforms the raw WebSocket proxy into an intelligent interview conductor with structured behavior.

**Requirements Coverage:** 11 v1 requirements (SESSION-01 through SESSION-10, plus TOOL-01)

## Context

See: `.planning/phases/03-interview-configuration/03-CONTEXT.md`

**Input:** WebSocket connection established (Phase 2), resume text available in session
**Output:** Configured Azure session with system instructions and `submit_interview_review` tool

## Key Constraints

- Must send `session.update` immediately upon Azure connection (SESSION-01)
- Interview limited to exactly 7-8 conversational turns (SESSION-05)
- Questions must be strictly based on resume content (SESSION-04)
- Must cross-question on specific technical terms mentioned in answers (SESSION-06)
- Must track speaking clarity, fumbling, stuttering, confidence (SESSION-07)
- Must call `submit_interview_review` tool AFTER verbal farewell (SESSION-09, TOOL-01)
- Audio format: PCM 16kHz mono, base64-encoded

## Tasks

### Task 1: Create System Prompt Builder Function

**Type:** auto
**Description:** Create a function that builds the system instructions by injecting resume text
**Behavior:** The function should return a formatted string with resume context and interview rules
**Implementation:** 
- Create `build_system_instructions(resume_text: str) -> str` function
- Include role definition (senior technical interviewer)
- Include interview rules section (turns, cross-questioning, tracking)
- Include tool usage instructions
**Done When:** Function returns properly formatted instructions with injected resume

### Task 2: Define submit_interview_review Tool Schema

**Type:** auto
**Description:** Define the complete tool schema for the interview review submission
**Behavior:** Schema must match Azure Realtime API function tool format
**Implementation:**
- Define as Python dict matching the JSON structure
- Include all 5 required parameters with proper types and descriptions
- technical_score: number, 1-100
- communication_score: number, 1-100
- fumbled_or_stuttered: boolean
- areas_of_improvement: string
- detailed_review: string
**Done When:** Tool schema is defined and ready for session.update

### Task 3: Modify WebSocket Endpoint for session.update

**Type:** auto
**Description:** Modify interview_websocket() to send session.update immediately after Azure connection
**Behavior:** After Azure WebSocket connects, send session.update before starting message forwarding
**Implementation:**
- After `azure_ws = await websockets.connect(...)`, send session.update event
- Include instructions from build_system_instructions()
- Include tools array with submit_interview_review schema
- Set voice="alloy", input_audio_format="pcm16", output_audio_format="pcm16"
- Set tool_choice="auto"
**Done When:** session.update is sent before bidirectional forwarding begins

### Task 4: Update Documentation

**Type:** auto
**Description:** Update documentation files to reflect Phase 3 completion
**Implementation:**
- Update AGENTS.md with Phase 3 context
- Update main.py docstring to mention Phase 3
- Update static/index.html (if exists) or root endpoint HTML to show Phase 3 status
**Done When:** Documentation accurately reflects Phase 3 capabilities

## Verification

### Success Criteria

1. **SESSION-01**: Backend sends `session.update` event upon Azure connection
2. **SESSION-02**: System instructions include resume text and interview behavior rules
3. **SESSION-03**: Instructions specify AI acts as senior technical interviewer
4. **SESSION-04**: Instructions mandate questions strictly based on resume content
5. **SESSION-05**: Instructions define 7-8 conversational turn limit
6. **SESSION-06**: Instructions specify cross-questioning on specific terms from answers
7. **SESSION-07**: Instructions require tracking audio clarity, fumbling, stuttering, confidence
8. **SESSION-08**: Instructions specify graceful verbal farewell on final turn
9. **SESSION-09**: Instructions mandate calling `submit_interview_review` tool after saying goodbye
10. **SESSION-10**: Tools array includes `submit_interview_review` with proper schema
11. **TOOL-01**: Azure model will be able to call `submit_interview_review` after verbal farewell

### Test Plan

1. Start backend server
2. Upload a PDF resume to get session_id
3. Connect to WebSocket endpoint
4. Verify session.update event is logged/sent
5. Verify Azure receives proper instructions and tool schema

## Output

- Modified `main.py` with session.update configuration
- Updated documentation
- Plan summary in `03-PLAN.md`
- Execution summary in `03-03-SUMMARY.md`

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Azure rejects session.update format | Low | High | Follow Azure Realtime API spec exactly |
| Instructions too long for token limit | Low | Medium | Monitor instruction length, truncate resume if needed |
| Tool schema validation fails | Low | High | Match schema exactly to Azure requirements |
