---
phase: 2
plan: 02
name: Azure WebSocket Proxy
subsystem: Backend
one-liner: "Bidirectional WebSocket proxy between browser and Azure OpenAI Realtime API"
tags: [websocket, azure, proxy, fastapi, realtime-api]
dependency_graph:
  requires: [Phase 1 - Backend Foundation]
  provides: [Phase 3 - Interview Configuration]
  affects: []
tech-stack:
  added:
    - websockets>=12.0 (Azure Realtime API client)
  patterns:
    - Per-session WebSocket pairs
    - Transparent message passthrough
    - Async bidirectional forwarding
key-files:
  created:
    - test_websocket.py (verification script)
  modified:
    - main.py (WebSocket endpoint + Azure proxy)
    - requirements.txt (websockets dependency)
    - .planning/phases/02-azure-websocket-proxy/02-PLAN.md
decisions:
  - "WebSocket Library: websockets (async) - native async/await support"
  - "Connection Management: Per-session pairs for clean isolation"
  - "Message Format: Transparent passthrough without transformation"
  - "Azure Protocol: Beta v1 with proper authentication headers"
  - "Tool Call Storage: sessions[f'{session_id}_review'] key pattern"
metrics:
  duration: "30 minutes"
  completed_date: "2025-04-22"
  tasks_completed: 6
  files_changed: 3
  lines_added: ~180
  requirements_satisfied: 9
---

# Phase 2 Plan 02: Azure WebSocket Proxy Summary

**Bidirectional WebSocket proxy between browser and Azure OpenAI Realtime API.**

This plan implements the WebSocket proxy layer that connects browser clients to Azure's GPT-4o Realtime API, enabling real-time voice interviews with bidirectional audio streaming.

---

## What Was Built

### 1. WebSocket Endpoint
- **Path:** `/ws/interview/{session_id}`
- **Function:** `interview_websocket()`
- **Features:**
  - Session validation (closes with code 4000 for invalid sessions)
  - Per-session Azure connection isolation
  - Graceful error handling and cleanup

### 2. Azure Realtime API Connection
- **Library:** `websockets>=12.0`
- **URL Format:** `wss://{endpoint}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}`
- **Authentication Headers:**
  - `api-key: {AZURE_OPENAI_API_KEY}`
  - `openai-beta: realtime=v1`

### 3. Bidirectional Forwarding
Two concurrent asyncio tasks:
- **browser_to_azure()**: Forwards browser messages → Azure
- **azure_to_browser()**: Forwards Azure messages → browser (with tool call capture)

### 4. Tool Call Handling
Captures `response.function_call_arguments.done` events:
- Detects `submit_interview_review` function calls
- Parses JSON arguments (technical_score, communication_score, etc.)
- Stores in `sessions[f"{session_id}_review"]`
- Forwards event to browser unchanged

### 5. Error Handling
- Invalid session_id → Close with code 4000
- Azure connection failure → Close with code 4001
- General errors → Close with code 4002
- Proper cleanup in `finally` block

---

## Requirements Satisfied

| Requirement | Description | Status |
|-------------|-------------|--------|
| WS-01 | Backend exposes WebSocket endpoint at `/ws/interview/{session_id}` | ✅ Complete |
| WS-03 | Backend establishes separate WebSocket connection to Azure OpenAI Realtime API | ✅ Complete |
| WS-04 | Backend handles authentication with Azure (endpoint, API key, deployment) | ✅ Complete |
| WS-05 | Backend forwards events bidirectionally between browser and Azure | ✅ Complete |
| AUDIO-04 | Backend forwards audio as `input_audio_buffer.append` events to Azure | ✅ Complete |
| AUDIO-05 | Backend receives `response.audio.delta` events from Azure | ✅ Complete |
| TOOL-02 | Backend receives `response.function_call_arguments.done` event | ✅ Complete |
| TOOL-03 | Backend parses JSON arguments from tool call | ✅ Complete |
| TOOL-04 | Backend stores review data in session | ✅ Complete |

---

## Key Technical Decisions

### Per-Session Connection Pairs
Each browser WebSocket gets its own dedicated Azure WebSocket connection. This provides:
- Clean isolation between sessions
- Simpler error handling (one failure doesn't affect others)
- Easier debugging and logging
- Appropriate for v1 scale (no connection pooling needed)

### Transparent Message Passthrough
Messages are forwarded as-is without transformation:
- Reduces proxy complexity
- Frontend and Azure speak the same protocol
- Lower latency (no parsing overhead)
- Can add logging without modifying payload

### Async Bidirectional Architecture
Using `asyncio.gather()` with two coroutines:
- Concurrent read/write without blocking
- `return_exceptions=True` for graceful failure handling
- Either side disconnecting triggers cleanup

---

## Files Created/Modified

### Created
- **test_websocket.py** - Verification script for WebSocket functionality

### Modified
- **main.py** - Added WebSocket endpoint and Azure proxy logic (+180 lines)
  - New imports: `json`, `asyncio`, `WebSocket`, `WebSocketDisconnect`, `websockets`
  - New endpoint: `@app.websocket("/ws/interview/{session_id}")`
  - Two forwarding coroutines with tool call detection
- **requirements.txt** - Added `websockets>=12.0`
- **.planning/phases/02-azure-websocket-proxy/02-PLAN.md** - Execution plan

---

## Code Structure

```python
@app.websocket("/ws/interview/{session_id}")
async def interview_websocket(websocket: WebSocket, session_id: str):
    # 1. Validate session
    # 2. Accept browser connection
    # 3. Connect to Azure Realtime API
    # 4. Start bidirectional forwarding
    try:
        azure_ws = await websockets.connect(azure_url, headers={...})
        await asyncio.gather(
            browser_to_azure(),
            azure_to_browser(),
            return_exceptions=True
        )
    finally:
        # Cleanup connections
```

---

## Testing

### Automated Tests (test_websocket.py)
1. Invalid session_id returns code 4000
2. Valid session accepts connection
3. Bidirectional forwarding structure verified
4. Tool call handling verified

### Manual Testing Required
```bash
# Start server
uvicorn main:app --reload

# Upload PDF to get session_id
curl -X POST -F "file=@resume.pdf" http://localhost:8000/upload_resume

# Connect WebSocket (requires valid session_id)
python -c "
import asyncio
import websockets

async def test():
    uri = 'ws://localhost:8000/ws/interview/YOUR_SESSION_ID'
    async with websockets.connect(uri) as ws:
        await ws.send('{\"type\": \"test\"}')
        response = await ws.recv()
        print(response)

asyncio.run(test())
"
```

---

## Integration Points

### Input (From Phase 1)
- `sessions` dict with session_id → resume_text
- Environment variables loaded
- FastAPI app initialized

### Output (To Phase 3)
- WebSocket endpoint ready for session configuration
- Azure proxy forwarding messages
- Tool call storage available at `sessions[f"{session_id}_review"]`

### Phase 3 Will Add
- `session.update` event to configure system instructions
- Tool schema definition
- Session timeout handling

---

## Deviations from Plan

**None.** Plan executed exactly as written.

All 6 tasks completed as specified:
1. ✅ Added websockets dependency
2. ✅ Created WebSocket endpoint
3. ✅ Implemented Azure connection
4. ✅ Implemented bidirectional forwarding
5. ✅ Handled tool call events
6. ✅ Updated imports

---

## Known Limitations

1. **No Connection Retry**: Azure connection failures close the WebSocket (retry logic deferred to Phase 5)
2. **No Message Logging**: Payloads forwarded transparently without logging (debugging tools deferred)
3. **No Rate Limiting**: No per-session rate limits (deferred)
4. **No Heartbeat**: No explicit ping/pong monitoring (rely on TCP keepalive)

These limitations are intentional for v1 and documented in `02-CONTEXT.md` under "Deferred Ideas".

---

## Performance Considerations

- **Memory**: Each session maintains 2 WebSocket connections (browser + Azure)
- **CPU**: Transparent passthrough minimizes processing overhead
- **Latency**: Direct forwarding without parsing reduces latency
- **Scalability**: Per-session isolation appropriate for small-to-medium scale

---

## Security Notes

- Azure API key never exposed to browser
- Session validation prevents unauthorized access
- Invalid sessions closed immediately with error code
- Connection cleanup prevents resource leaks

---

## Commits

| Hash | Message | Files |
|------|---------|-------|
| d83ce18 | feat(02-02): implement Azure WebSocket proxy | requirements.txt, main.py, 02-PLAN.md, test_websocket.py |

---

## Next Steps

**Phase 3: Interview Configuration**
- Define system prompt and tool schema
- Configure Azure session with instructions
- Implement turn limit (7-8 turns)
- Add session timeout handling

The WebSocket proxy is now ready to forward configured session messages.

---

*Summary created: 2025-04-22*
