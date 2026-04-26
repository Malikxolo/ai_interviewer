# Phase 5: Frontend Integration - Context

**Gathered:** 2025-04-22
**Status:** Ready for planning
**Mode:** Interactive discuss

<domain>
## Phase Boundary

Integrate all components into a complete three-screen web application. Connect the audio capture (Phase 4) to the WebSocket proxy (Phase 2) with proper audio playback, state management, and the final scorecard display.

**Input:** Working audio capture, configured Azure session, established WebSocket connection
**Output:** Complete end-to-end voice interview application with scorecard

**Key Constraints:**
- Three-screen flow: Upload → Interview → Scorecard
- Must wait for audio playback queue to drain before showing scorecard
- Must handle WebSocket connection lifecycle
- Must decode base64 PCM audio and play via Web Audio API
- Must display all review fields (technical_score, communication_score, fumbled_or_stuttered, areas_of_improvement, detailed_review)

</domain>

<decisions>
## Implementation Decisions

### Audio Playback: Queue-Based with 500ms Buffer
**Decision:** Queue audio chunks and start playback after 500ms buffer accumulated
**Rationale:** Prevents gaps between chunks, ensures smooth AI speech. 500ms provides enough buffer without adding too much latency.
**Implementation:**
- Queue array for incoming audio chunks
- When queue reaches 500ms worth of audio (5 chunks at 100ms each), start playback
- Continue playing queued chunks as they arrive

### AI State UI: Pulsing Animation with Status Text
**Decision:** Show pulsing mic icon when AI is speaking, "Listening..." text when waiting
**Rationale:** Clear visual feedback for user to know when to speak vs listen. Pulsing animation draws attention without being distracting.
**Implementation:**
- CSS keyframe animation for pulsing effect
- State tracking: 'idle' | 'speaking' | 'listening' | 'completed'
- Update UI based on message types from Azure

### Completion Flow: Wait for Audio Queue + 2s Delay
**Decision:** After receiving `interview_complete` event, wait for audio queue to drain plus 2 second delay
**Rationale:** Ensures user hears final AI farewell completely. 2s buffer allows natural pause.
**Implementation:**
- Detect `interview_complete` message from backend
- Monitor audio queue length
- When queue empty, wait 2s then transition to scorecard screen

### Screen Flow
1. **Screen 1 - Upload:**
   - File picker for PDF
   - Upload progress indicator
   - Resume text preview
   - "Start Interview" button

2. **Screen 2 - Interview:**
   - Pulsing mic visualization
   - Status text ("AI is speaking...", "Listening...")
   - "End Interview" button (optional early exit)
   - Connection status indicator

3. **Screen 3 - Scorecard:**
   - Technical score (1-100) with visual indicator
   - Communication score (1-100) with visual indicator
   - Fumbled/stuttered badge (Yes/No)
   - Areas of improvement section
   - Detailed review text
   - "Start New Interview" button

### WebSocket Message Handling
**From Backend:**
- `response.audio.delta` → Decode base64, queue for playback
- `interview_complete` → Store review data, prepare for transition
- `session.created` → Connection confirmed, show interview UI

**To Backend:**
- `input_audio_buffer.append` → Send audio chunks from capture
- `input_audio_buffer.commit` → Signal end of user speech

</decisions>

<code_context>
## Existing Code Context

**From Phase 4:**
- `static/index.html` with AudioCapture class
- `static/audio-processor.js` AudioWorklet for encoding
- Microphone permission handling
- Audio capture ready to produce PCM16 base64 chunks

**From Phase 2:**
- WebSocket endpoint at `/ws/interview/{session_id}`
- Bidirectional event forwarding
- Tool call handling (stores review at `sessions[session_id + "_review"]`)

**Integration Points:**
- AudioCapture needs to send chunks via WebSocket
- Need AudioPlayer class for receiving and playing AI audio
- Need InterviewApp class to coordinate capture, WebSocket, and UI
- Three-screen UI flow with visibility toggling

**Current State of static/index.html:**
- Has AudioCapture implementation
- Has permission modal
- Has basic UI structure from Phase 4
- Needs: WebSocket integration, audio playback, three-screen flow, scorecard

</code_context>

<specifics>
## Specific Implementation Details

### AudioPlayer Class
```javascript
class AudioPlayer {
  constructor() {
    this.audioContext = null;
    this.queue = [];
    this.isPlaying = false;
    this.bufferDuration = 0.5; // 500ms
    this.targetBufferSize = 5; // 5 chunks at 100ms each
  }

  async initialize() {
    this.audioContext = new AudioContext({ sampleRate: 16000 });
  }

  addChunk(base64Data) {
    const arrayBuffer = Uint8Array.from(atob(base64Data), c => c.charCodeAt(0)).buffer;
    const int16Array = new Int16Array(arrayBuffer);
    const float32Array = new Float32Array(int16Array.length);
    
    // Convert Int16 to Float32
    for (let i = 0; i < int16Array.length; i++) {
      float32Array[i] = int16Array[i] / 32768;
    }
    
    this.queue.push(float32Array);
    
    // Start playing when buffer reaches target
    if (!this.isPlaying && this.queue.length >= this.targetBufferSize) {
      this.playQueue();
    }
  }

  async playQueue() {
    this.isPlaying = true;
    
    while (this.queue.length > 0) {
      const chunk = this.queue.shift();
      const buffer = this.audioContext.createBuffer(1, chunk.length, 16000);
      buffer.getChannelData(0).set(chunk);
      
      const source = this.audioContext.createBufferSource();
      source.buffer = buffer;
      source.connect(this.audioContext.destination);
      
      await new Promise(resolve => {
        source.onended = resolve;
        source.start();
      });
    }
    
    this.isPlaying = false;
  }

  getQueueDuration() {
    return this.queue.length * 0.1; // 100ms per chunk
  }
}
```

### InterviewApp Class (Integration)
```javascript
class InterviewApp {
  constructor() {
    this.ws = null;
    this.audioCapture = new AudioCapture();
    this.audioPlayer = new AudioPlayer();
    this.sessionId = null;
    this.reviewData = null;
  }

  async startInterview(sessionId) {
    this.sessionId = sessionId;
    
    // 1. Initialize audio capture
    await this.audioCapture.initialize();
    
    // 2. Initialize audio player
    await this.audioPlayer.initialize();
    
    // 3. Connect WebSocket
    this.ws = new WebSocket(`ws://localhost:8000/ws/interview/${sessionId}`);
    
    this.ws.onopen = () => {
      this.showScreen('interview');
    };
    
    this.ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      this.handleMessage(message);
    };
    
    // 4. Start sending audio chunks
    this.audioCapture.onChunk = (base64) => {
      this.ws.send(JSON.stringify({
        type: 'input_audio_buffer.append',
        audio: base64
      }));
    };
  }

  handleMessage(message) {
    switch (message.type) {
      case 'response.audio.delta':
        this.audioPlayer.addChunk(message.delta);
        this.setState('speaking');
        break;
      case 'response.done':
        this.setState('listening');
        break;
      case 'interview_complete':
        this.reviewData = message.data;
        this.waitForAudioAndShowScorecard();
        break;
    }
  }

  async waitForAudioAndShowScorecard() {
    // Wait for audio queue to drain
    while (this.audioPlayer.getQueueDuration() > 0) {
      await new Promise(r => setTimeout(r, 100));
    }
    
    // Additional 2s delay
    await new Promise(r => setTimeout(r, 2000));
    
    this.showScorecard(this.reviewData);
  }
}
```

### Three-Screen UI Structure
```html
<!-- Screen 1: Upload -->
<div id="screen-upload" class="screen active">
  <h1>Upload Your Resume</h1>
  <input type="file" id="resume-file" accept=".pdf">
  <div id="upload-preview"></div>
  <button id="start-btn" disabled>Start Interview</button>
</div>

<!-- Screen 2: Interview -->
<div id="screen-interview" class="screen">
  <div id="ai-status">
    <div id="mic-icon" class="pulse"></div>
    <span id="status-text">Connecting...</span>
  </div>
</div>

<!-- Screen 3: Scorecard -->
<div id="screen-scorecard" class="screen">
  <h1>Interview Complete</h1>
  <div class="scores">
    <div>Technical: <span id="tech-score"></span>/100</div>
    <div>Communication: <span id="comm-score"></span>/100</div>
    <div id="fumbled-badge"></div>
  </div>
  <div id="areas-improvement"></div>
  <div id="detailed-review"></div>
  <button id="new-interview-btn">Start New Interview</button>
</div>
```

### CSS Pulsing Animation
```css
@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.8; }
}

.pulse {
  animation: pulse 1.5s ease-in-out infinite;
}

.screen { display: none; }
.screen.active { display: block; }
```

### Backend Update for Interview Complete
Modify WebSocket endpoint to send `interview_complete` event to frontend when tool call received:
```python
# When tool call detected
if message.get("type") == "response.function_call_arguments.done":
    review_data = json.loads(message.get("arguments", "{}"))
    sessions[f"{session_id}_review"] = review_data
    
    # Send to frontend
    await websocket.send_text(json.dumps({
        "type": "interview_complete",
        "data": review_data
    }))
```

</specifics>

<deferred>
## Deferred Ideas

- Visual audio waveform display
- Real-time transcription display
- Interview timer/progress bar
- Multiple voice options (not just "alloy")
- Interview recording/download
- Resume comparison across multiple interviews
- Dark mode theme
- Mobile-responsive optimizations beyond basic

</deferred>

---
*Context gathered via interactive discuss - Phase 5*
