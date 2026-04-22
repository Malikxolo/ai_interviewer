---
phase: 2
plan: 02
name: Azure WebSocket Proxy
type: autonomous
autonomous: true
wave: 2
depends_on: []
requirements:
  - WS-01
  - WS-03
  - WS-04
  - WS-05
  - AUDIO-04
  - AUDIO-05
  - TOOL-02
  - TOOL-03
  - TOOL-04
description: |
  Create bidirectional WebSocket proxy between browser and Azure OpenAI Realtime API.
  Each browser session gets a dedicated Azure WebSocket connection.
  Handles session validation, bidirectional event forwarding, and tool call capture.
---

# Phase 2: Azure WebSocket Proxy

**Objective:** Create a bidirectional WebSocket proxy that connects browser clients to Azure OpenAI GPT-4o Realtime API.

**Context:** `.planning/phases/02-azure-websocket-proxy/02-CONTEXT.md`

---

## Requirements Satisfied

- **WS-01**: Backend exposes WebSocket endpoint at `/ws/interview/{session_id}`
- **WS-03**: Backend establishes separate WebSocket connection to Azure OpenAI Realtime API
- **WS-04**: Backend handles authentication with Azure (endpoint, API key, deployment)
- **WS-05**: Backend forwards events bidirectionally between browser and Azure
- **AUDIO-04**: Backend forwards audio as `input_audio_buffer.append` events to Azure
- **AUDIO-05**: Backend receives `response.audio.delta` events from Azure
- **TOOL-02**: Backend receives `response.function_call_arguments.done` event
- **TOOL-03**: Backend parses JSON arguments from tool call
- **TOOL-04**: Backend stores review data in session

---

## Tasks

### Task 1: Add websockets dependency

**Type:** auto
**Description:** Add websockets library to requirements.txt

**Action:**
Append `websockets>=12.0` to `requirements.txt`

**Done When:**
- websockets dependency added to requirements.txt

---

### Task 2: Create WebSocket endpoint

**Type:** auto
**Description:** Add WebSocket endpoint to main.py at `/ws/interview/{session_id}`

**Implementation:**
```python
@app.websocket("/ws/interview/{session_id}")
async def interview_websocket(websocket: WebSocket, session_id: str):
    # Validate session exists
    # Accept connection
    # Connect to Azure
    # Start bidirectional forwarding
```

**Requirements:**
- Validate session_id exists in sessions dict
- Close with error 4000 if session invalid
- Use WebSocket from fastapi import

**Done When:**
- WebSocket endpoint defined and accepts connections
- Session validation working

---

### Task 3: Implement Azure connection

**Type:** auto
**Description:** Create Azure Realtime API WebSocket connection

**Implementation:**
```python
azure_ws = await websockets.connect(
    f"{endpoint}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}",
    additional_headers={
        "api-key": api_key,
        "openai-beta": "realtime=v1"
    }
)
```

**Requirements:**
- Use environment variables for endpoint, API key, deployment
- Proper error handling for connection failures
- Close browser WS with error if Azure connection fails

**Done When:**
- Azure connection established for valid sessions
- Connection errors handled gracefully

---

### Task 4: Implement bidirectional forwarding

**Type:** auto
**Description:** Create asyncio tasks to forward messages between browser and Azure

**Implementation:**
Two async tasks:
1. `browser_to_azure()` - Read from browser, forward to Azure
2. `azure_to_browser()` - Read from Azure, forward to browser

Use `asyncio.gather()` with `return_exceptions=True` for proper cleanup.

**Requirements:**
- Transparent message passthrough (no transformation)
- Handle disconnects gracefully - close both connections
- Proper cleanup on any disconnect

**Done When:**
- Messages flow bidirectionally
- Disconnects handled cleanly

---

### Task 5: Handle tool call events

**Type:** auto
**Description:** Capture and store interview review from `response.function_call_arguments.done`

**Implementation:**
In azure_to_browser():
- Detect event type `response.function_call_arguments.done`
- Parse JSON from `arguments` field
- Store in sessions: `sessions[f"{session_id}_review"] = parsed_data`
- Forward event to browser as-is

**Tool Schema:**
```json
{
  "name": "submit_interview_review",
  "arguments": {
    "technical_score": number (1-100),
    "communication_score": number (1-100),
    "fumbled_or_stuttered": boolean,
    "areas_of_improvement": string,
    "detailed_review": string
  }
}
```

**Done When:**
- Tool call events parsed and stored
- Data accessible via session key `{session_id}_review`

---

### Task 6: Update requirements and imports

**Type:** auto
**Description:** Add necessary imports and dependencies

**Imports to add:**
```python
from fastapi import WebSocket, WebSocketDisconnect
import websockets
import asyncio
import json
```

**Done When:**
- All imports added
- No import errors

---

## Verification

### Success Criteria

1. Backend accepts WebSocket connections at `/ws/interview/{session_id}`
2. Invalid session_id returns error and closes connection
3. Valid session establishes Azure connection
4. Messages forwarded bidirectionally (test with simple ping)
5. Tool call events captured and stored

### Test Commands

```bash
# Start server
uvicorn main:app --reload

# In another terminal - test with websocat
# (Install: cargo install websocat)
websocat ws://localhost:8000/ws/interview/test-session-id
```

Or use Python test script:
```python
import websockets
import asyncio

async def test():
    # First upload a resume to get valid session_id
    # Then connect to WebSocket
    async with websockets.connect("ws://localhost:8000/ws/interview/{session_id}") as ws:
        await ws.send('{"type": "test"}')
        response = await ws.recv()
        print(response)

asyncio.run(test())
```

---

## Output

**Files Created/Modified:**
- `requirements.txt` - Add websockets dependency
- `main.py` - Add WebSocket endpoint and proxy logic

**State Updates:**
- STATE.md - Update current phase and completed requirements
- ROADMAP.md - Mark Phase 2 requirements complete

---

*Plan created for Phase 2: Azure WebSocket Proxy*
