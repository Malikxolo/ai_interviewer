# Phase 3: Interview Configuration - Context

**Gathered:** 2025-04-22
**Status:** Ready for planning
**Mode:** Interactive discuss

<domain>
## Phase Boundary

Configure the Azure Realtime API session with system instructions and tool schema to create a realistic senior technical interviewer persona. This phase transforms the raw WebSocket proxy into an intelligent interview conductor with structured behavior.

**Input:** WebSocket connection established (Phase 2), resume text available in session
**Output:** Configured Azure session with system instructions and `submit_interview_review` tool

**Key Constraints:**
- Must send `session.update` immediately upon Azure connection
- Interview limited to exactly 7-8 conversational turns
- Questions must be strictly based on resume content
- Must cross-question on specific technical terms mentioned in answers
- Must track speaking clarity, fumbling, stuttering, confidence
- Must call `submit_interview_review` tool AFTER verbal farewell
- Audio format: PCM 16kHz mono, base64-encoded

</domain>

<decisions>
## Implementation Decisions

### Turn Counting: Explicit Counter in System Prompt
**Decision:** Include an explicit turn counter in the system instructions
**Rationale:** The AI will track turns internally and know when to initiate goodbye. Simplest approach without complex backend state management.
**Implementation:** Instructions will say "You have 8 turns total. Count: 1/8, 2/8, etc."

### Tool Call Timing: Prompt Engineering Only
**Decision:** Rely on strong prompt instructions to ensure tool is called after farewell
**Rationale:** Azure Realtime API follows prompt sequence naturally. Backend should not delay or interfere - this maintains real-time flow.
**Implementation:** Instructions: "After you say your final goodbye message, you MUST call the submit_interview_review tool."

### Cross-Questioning Depth: One Follow-Up Per Answer
**Decision:** Allow one natural follow-up question per candidate answer
**Rationale:** Keeps conversation flowing while staying within 7-8 turn limit. Deep multi-level dives could exceed the limit.
**Implementation:** Instructions: "When candidate mentions a specific technology, ask ONE probing follow-up question about that technology."

### System Prompt Structure
**Decision:** Multi-section prompt with clear role, rules, and behavior
**Sections:**
1. Role definition (senior technical interviewer)
2. Resume context (injected dynamically)
3. Interview rules (turns, cross-questioning, tracking)
4. Tool usage instructions (timing, parameters)

### Tool Schema: submit_interview_review
**Parameters:**
- `technical_score` (number 1-100): Assessment of technical knowledge
- `communication_score` (number 1-100): Clarity of expression
- `fumbled_or_stuttered` (boolean): Did candidate fumble/stutter noticeably
- `areas_of_improvement` (string): Brief actionable feedback
- `detailed_review` (string): Comprehensive assessment

</decisions>

<code_context>
## Existing Code Context

**From Phase 2:**
- WebSocket endpoint at `/ws/interview/{session_id}`
- Azure connection established with proper headers
- Bidirectional forwarding with tool call detection
- Tool calls stored at `sessions[f"{session_id}_review"]`
- Resume text available in `sessions[session_id]`

**Integration Points:**
- Modify WebSocket endpoint to send `session.update` after Azure connection
- Inject resume text into system instructions dynamically
- Tool schema defined in session.update tools array
- Azure will automatically call tool when instructed

</code_context>

<specifics>
## Specific Implementation Details

### Session Update Event Structure
```json
{
  "type": "session.update",
  "session": {
    "instructions": "...system prompt with injected resume...",
    "tools": [
      {
        "type": "function",
        "name": "submit_interview_review",
        "description": "Submit final interview review after saying goodbye",
        "parameters": {
          "type": "object",
          "properties": {
            "technical_score": {"type": "number", "minimum": 1, "maximum": 100},
            "communication_score": {"type": "number", "minimum": 1, "maximum": 100},
            "fumbled_or_stuttered": {"type": "boolean"},
            "areas_of_improvement": {"type": "string"},
            "detailed_review": {"type": "string"}
          },
          "required": ["technical_score", "communication_score", "fumbled_or_stuttered", "areas_of_improvement", "detailed_review"]
        }
      }
    ],
    "tool_choice": "auto",
    "voice": "alloy",
    "input_audio_format": "pcm16",
    "output_audio_format": "pcm16"
  }
}
```

### System Prompt Template
```
You are a senior technical interviewer conducting a voice interview. 

RESUME CONTEXT:
{resume_text}

INTERVIEW RULES:
1. You have exactly 8 conversational turns total (including greetings and farewell)
2. Ask questions STRICTLY based on technologies and experiences mentioned in the resume
3. When candidate mentions a specific technology in their answer, ask ONE probing follow-up about that technology
4. Track throughout: speaking clarity, confidence, fumbling/stuttering
5. On turn 8/8, give a graceful verbal farewell thanking the candidate
6. AFTER saying goodbye, you MUST call the submit_interview_review tool

BEHAVIOR:
- Professional but conversational tone
- Listen to candidate's full answer before responding
- Questions should test depth of knowledge on resume items
- Count turns silently: 1/8, 2/8, etc.
```

### Implementation Steps
1. Create system prompt builder function that injects resume text
2. Modify WebSocket endpoint to send `session.update` immediately after Azure connection
3. Include tool schema in session.update
4. Set audio format to pcm16 (16kHz mono)
5. Azure will handle the rest based on instructions

### Audio Configuration
- Input: PCM 16-bit, 16kHz, mono (from browser)
- Output: PCM 16-bit, 16kHz, mono (to browser)
- Base64 encoded in JSON messages

</specifics>

<deferred>
## Deferred Ideas

- Dynamic turn counting with backend intervention
- Multiple voice options (not just "alloy")
- Configurable interview length (not fixed 8 turns)
- Custom tool schemas for different interview types
- Real-time transcript logging
- Sentiment analysis during interview

</deferred>

---
*Context gathered via interactive discuss - Phase 3*
