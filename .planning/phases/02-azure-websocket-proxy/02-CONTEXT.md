# Phase 2: Azure WebSocket Proxy - Context

**Gathered:** 2025-04-22
**Status:** Ready for planning
**Mode:** Interactive discuss

<domain>
## Phase Boundary

Extend the FastAPI backend from Phase 1 to act as a WebSocket proxy between the browser and Azure OpenAI GPT-4o Realtime API. This enables real-time bidirectional audio streaming for voice interviews.

**Input:** Browser WebSocket connection at `/ws/interview/{session_id}`
**Output:** Bidirectional event forwarding to/from Azure Realtime API

**Key Constraints:**
- Browser cannot connect directly to Azure (CORS + auth exposure)
- Must use Azure Realtime API beta protocol (`openai-beta: realtime=v1`)
- Audio format: PCM 16kHz mono, base64-encoded
- Must handle `session.update`, `input_audio_buffer.append`, `response.audio.delta`, and tool call events

**Azure Realtime API Endpoint:**
```
wss://{endpoint}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}
```

**Authentication Headers:**
- `api-key: {AZURE_OPENAI_API_KEY}`
- `openai-beta: realtime=v1`

</domain>

<decisions>
## Implementation Decisions

### WebSocket Library: websockets (async)
**Decision:** Use the `websockets` library for the Azure client connection
**Rationale:** Native async/await support integrates cleanly with FastAPI's async architecture. Modern, actively maintained, clean API.

### Connection Management: Per-Session Pairs
**Decision:** Each browser WebSocket connection gets its own dedicated Azure WebSocket connection
**Rationale:** Clean isolation matching the session_id approach from Phase 1. Simpler than connection pooling and appropriate for v1 scale.
**Implementation:** When client connects to `/ws/interview/{session_id}`, establish new Azure WebSocket using stored session credentials.

### Message Format: Transparent Passthrough
**Decision:** Forward messages between browser and Azure as-is without transformation
**Rationale:** Keeps the proxy simple and less error-prone. Frontend and Azure speak the same protocol. Can add logging without modifying payload.

### Azure Protocol Events to Handle
**From Browser → Azure:**
- `session.update` - Configure system instructions, tools (Phase 3 will add this)
- `input_audio_buffer.append` - Audio chunks from microphone
- `input_audio_buffer.commit` - Signal end of user speech

**From Azure → Browser:**
- `session.created` - Connection established confirmation
- `response.audio.delta` - Audio chunks for playback
- `response.audio.done` - Audio stream complete
- `response.function_call_arguments.done` - Tool call ready (submit_interview_review)

</decisions>

<code_context>
## Existing Code Context

**From Phase 1:**
- `main.py` has FastAPI app with upload endpoint
- `sessions` dict stores session_id → resume_text
- Environment variables loaded (AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_API_KEY, AZURE_OPENAI_DEPLOYMENT)
- Static files mounted at root

**Integration Points:**
- Add WebSocket endpoint `/ws/interview/{session_id}` to main.py
- Validate session_id exists in sessions dict before connecting
- Use environment variables for Azure connection
- Store interview review data back to session when tool call received

</code_context>

<specifics>
## Specific Implementation Details

### New Dependencies
```
websockets>=12.0
```

### WebSocket Endpoint
```python
@app.websocket("/ws/interview/{session_id}")
async def interview_websocket(websocket: WebSocket, session_id: str):
    # 1. Accept browser connection
    # 2. Validate session_id exists
    # 3. Connect to Azure Realtime API
    # 4. Start bidirectional forwarding tasks
```

### Azure Connection Setup
```python
azure_ws = await websockets.connect(
    f"{endpoint}/openai/realtime?api-version=2024-10-01-preview&deployment={deployment}",
    additional_headers={
        "api-key": api_key,
        "openai-beta": "realtime=v1"
    }
)
```

### Bidirectional Forwarding
Create two asyncio tasks:
1. `browser_to_azure()` - Read from browser, forward to Azure
2. `azure_to_browser()` - Read from Azure, forward to browser

Handle disconnects gracefully - close both connections if either side disconnects.

### Tool Call Handling
When `response.function_call_arguments.done` received:
1. Parse JSON arguments
2. Store in session: `sessions[session_id + "_review"] = parsed_data`
3. Forward to browser (Phase 5 will use this)

### Error Handling
- Invalid session_id → Close WebSocket with 4000 error code
- Azure connection failure → Close browser WebSocket with error message
- Unexpected disconnect → Clean up both connections

</specifics>

<deferred>
## Deferred Ideas

- Connection retry logic with exponential backoff
- Message logging/transformation for debugging
- Rate limiting per session
- Connection pooling for high-scale scenarios
- Heartbeat/ping monitoring

</deferred>

---
*Context gathered via interactive discuss - Phase 2*
