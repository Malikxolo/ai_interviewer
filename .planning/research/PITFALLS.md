# Pitfalls Research: Interview Reviewer

## Critical Pitfalls

### 1. WebSocket Connection Lifecycle

**Problem**: Azure Realtime API has specific connection requirements. Improper handling causes dropped connections or authentication errors.

**Prevention**:
- Use `wss://` (secure WebSocket) for Azure connection
- Include proper headers: `api-key`, `openai-beta: realtime=v1`
- Handle `session.created` event before sending any other events
- Implement reconnection logic for resilience

**Detection**: Connection drops immediately or `error` events from Azure.

**Phase to address**: Phase 2 (WebSocket proxy)

### 2. Audio Format Mismatch

**Problem**: Azure expects PCM 16kHz mono. Browser Web Audio API defaults to different formats. Mismatch causes garbled audio or silence.

**Prevention**:
- Explicitly configure AudioContext: `sampleRate: 16000`
- Use `createScriptProcessor` or `AudioWorklet` for format conversion
- Validate audio buffer length is multiple of sample rate

**Detection**: Audio plays as noise, or Azure returns `error` events.

**Phase to address**: Phase 4 (Audio capture)

### 3. Tool Call Timing

**Problem**: The `submit_interview_review` tool call must happen AFTER the verbal farewell. If triggered too early, the interview ends abruptly.

**Prevention**:
- Explicit system instruction: "After saying goodbye, THEN call the tool"
- Monitor `response.function_call_arguments.done` event timing
- Verify `response.done` indicates audio completed before processing tool call

**Detection**: Tool call arrives before final audio finishes.

**Phase to address**: Phase 3 (System prompt engineering)

### 4. Audio Playback Synchronization

**Problem**: Frontend must wait for all audio to play before showing results. Closing connection too early cuts off the goodbye message.

**Prevention**:
- Maintain audio playback queue
- Track `response.audio.done` events
- Only transition to scorecard when queue is empty AND `interview_complete` message received

**Detection**: Results appear while AI is still speaking.

**Phase to address**: Phase 5 (Audio playback)

### 5. Turn Counting Logic

**Problem**: Counting "conversational turns" is ambiguous. Must distinguish user turns from AI turns.

**Prevention**:
- Define clear turn semantics in system prompt
- Track `conversation.item.created` events
- Count only user message items
- Hard stop at 8 user turns

**Detection**: Interview runs too short or too long.

**Phase to address**: Phase 3 (System prompt)

### 6. Resume Text Injection

**Problem**: Resume text can be long. System prompts have token limits. Truncation loses important details.

**Prevention**:
- Estimate token count (1 token ≈ 4 chars)
- Prioritize key sections: skills, experience, projects
- Include truncation warning in prompt: "[Resume truncated due to length]"

**Detection**: AI asks about skills not mentioned in resume.

**Phase to address**: Phase 2 (Session setup)

### 7. Browser Permissions

**Problem**: Microphone access requires user permission. Denied permission breaks the interview flow.

**Prevention**:
- Request permission early (on interview start click)
- Show clear UI explaining why mic is needed
- Handle `NotAllowedError` gracefully with retry option

**Detection**: Silent failures, no audio capture.

**Phase to address**: Phase 4 (Frontend audio)

### 8. Cross-Questioning Implementation

**Problem**: Cross-questioning requires the model to remember specific terms from previous answers and drill deeper.

**Prevention**:
- Include explicit instruction: "Listen for technical terms in answers, pick one, ask deeper question"
- Use conversation history (automatic in Realtime API)
- Example in system prompt showing cross-questioning pattern

**Detection**: AI asks generic questions unrelated to previous answer.

**Phase to address**: Phase 3 (System prompt)

## Warning Signs

| Symptom | Likely Cause |
|---------|--------------|
| Connection drops immediately | Auth headers or endpoint URL wrong |
| No audio output | Audio format mismatch or WebSocket not forwarding |
| Interview too short/long | Turn counting logic incorrect |
| Tool call never arrives | Schema misconfiguration or prompt unclear |
| Results show before audio ends | Playback queue not tracked |
| AI asks irrelevant questions | Resume text not injected properly |
