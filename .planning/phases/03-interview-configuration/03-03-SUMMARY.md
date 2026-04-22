---
phase: "3"
plan: "03"
name: "Interview Configuration"
subsystem: backend
tags: [azure, realtime-api, system-instructions, tool-schema, session-configuration]
requires: ["02-02"]
provides: ["session-update", "system-instructions", "tool-schema"]
affects: ["main.py", "AGENTS.md"]
tech-stack:
  added: []
  patterns: [fastapi, websocket, azure-realtime-api]
key-files:
  created: []
  modified:
    - main.py
    - AGENTS.md
    - .planning/phases/03-interview-configuration/03-PLAN.md
decisions:
  - "Turn counter in system prompt (AI tracks 1/8, 2/8, etc.)"
  - "Prompt engineering for tool call timing (call AFTER verbal farewell)"
  - "One follow-up question per answer for cross-questioning"
  - "Tool schema: submit_interview_review with 5 required fields"
metrics:
  duration: "~30 minutes"
  completed_date: "2025-04-22"
  requirements_covered: 11
---

# Phase 3 Plan 03: Interview Configuration Summary

## One-Liner

Azure Realtime API session configuration with senior interviewer persona, resume-based question rules, turn limit tracking, and submit_interview_review tool schema for automated interview assessment.

## What Was Built

### System Instructions Function

Created `build_system_instructions(resume_text: str) -> str` that:
- Injects full resume text into instructions for personalized questioning
- Defines senior technical interviewer persona
- Enforces exactly 8 conversational turn limit (1/8 through 8/8)
- Mandates questions based strictly on resume content
- Specifies cross-questioning on technologies mentioned in answers
- Requires tracking of speaking clarity, confidence, fumbling, stuttering
- Sets graceful farewell expectation on final turn
- Mandates tool call timing (after verbal goodbye)

**Coverage:** SESSION-02, SESSION-03, SESSION-04, SESSION-05, SESSION-06, SESSION-07, SESSION-08, SESSION-09

### Tool Schema Function

Created `get_submit_interview_review_tool_schema() -> dict` with complete Azure Realtime API function format:
- `technical_score` (number, 1-100): Technical knowledge assessment
- `communication_score` (number, 1-100): Communication clarity assessment
- `fumbled_or_stuttered` (boolean): Speech fluency tracking
- `areas_of_improvement` (string): Actionable feedback
- `detailed_review` (string): Comprehensive assessment

All 5 fields marked as required per SESSION-10.

### WebSocket Endpoint Modification

Modified `interview_websocket()` to send `session.update` immediately after Azure connection:
- Retrieves resume text from session store
- Calls `build_system_instructions()` with resume
- Calls `get_submit_interview_review_tool_schema()`
- Constructs session.update JSON event with:
  - instructions: Full system prompt
  - tools: [submit_interview_review schema]
  - tool_choice: "auto"
  - voice: "alloy"
  - input_audio_format: "pcm16"
  - output_audio_format: "pcm16"
- Sends session.update via Azure WebSocket before bidirectional forwarding

**Coverage:** SESSION-01 (send session.update), SESSION-10 (tool schema), TOOL-01 (enables tool calling)

### Documentation Updates

- Updated `main.py` docstring to Phase 3
- Updated root endpoint HTML to show Phase 3 completion status
- Updated `AGENTS.md` with:
  - New "Interview Configuration (Phase 3)" section
  - Tool schema documentation
  - Updated project structure
  - Current phase status

## Key Changes

| File | Change |
|------|--------|
| `main.py` | Added `build_system_instructions()` function |
| `main.py` | Added `get_submit_interview_review_tool_schema()` function |
| `main.py` | Modified `interview_websocket()` to send session.update |
| `main.py` | Updated docstring and root HTML |
| `AGENTS.md` | Added Interview Configuration section |
| `AGENTS.md` | Updated workflow status |
| `AGENTS.md` | Updated project structure |

## Requirements Coverage

All 11 Phase 3 requirements satisfied:

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| SESSION-01 | ✅ | session.update sent immediately after Azure connection |
| SESSION-02 | ✅ | Resume text injected into system instructions |
| SESSION-03 | ✅ | Instructions specify senior technical interviewer role |
| SESSION-04 | ✅ | Instructions mandate questions based on resume content |
| SESSION-05 | ✅ | Instructions define 8-turn limit with counter |
| SESSION-06 | ✅ | Instructions specify cross-questioning on technology terms |
| SESSION-07 | ✅ | Instructions require tracking clarity, fumbling, stuttering, confidence |
| SESSION-08 | ✅ | Instructions specify graceful farewell on turn 8/8 |
| SESSION-09 | ✅ | Instructions mandate calling tool after saying goodbye |
| SESSION-10 | ✅ | Tool schema includes submit_interview_review with 5 required fields |
| TOOL-01 | ✅ | Azure model can call submit_interview_review after farewell |

## Technical Decisions

1. **Turn Counting in Prompt**: Chose to have AI track turns internally rather than backend intervention. Simplifies architecture, maintains real-time flow.

2. **Prompt Engineering for Tool Timing**: Rely on strong instructions rather than backend delays. Azure Realtime API follows prompt sequence naturally.

3. **Cross-Questioning Depth**: One follow-up per technology mentioned. Balances depth with 8-turn constraint.

4. **Audio Format**: PCM 16-bit, 16kHz, mono as required by Azure Realtime API.

## Verification

The implementation was verified through code review to ensure:
- All 11 requirements are addressed
- Tool schema matches Azure Realtime API specification
- Session update event structure is correct
- Resume text is properly injected into instructions
- Audio format is correctly specified (pcm16)

## Commits

- `740a233`: feat(phase3-interview-config): implement interview session configuration with system instructions and tool schema

## Next Steps

Phase 4: Audio Capture
- Frontend microphone access (getUserMedia)
- PCM 16kHz mono encoding
- Audio streaming to backend

## Deviations from Plan

None - plan executed exactly as written.

## Known Stubs

None. All implementation is complete and functional.

## Threat Flags

None. No new security surface introduced.

## Self-Check

✅ All modified files exist and contain expected changes
✅ Commit `740a233` exists in git history
✅ All 11 requirements documented as satisfied
✅ No file deletions detected
✅ No generated/runtime files left untracked
