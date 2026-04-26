# Phase 4: Audio Capture - Context

**Gathered:** 2025-04-22
**Status:** Ready for planning
**Mode:** Interactive discuss

<domain>
## Phase Boundary

Implement browser-side audio capture using the Web Audio API. Capture microphone input, process it into the required PCM 16kHz mono format, and prepare it for transmission to the backend WebSocket.

**Input:** User grants microphone permission via browser
**Output:** Base64-encoded PCM 16kHz mono audio chunks ready for WebSocket transmission

**Key Constraints:**
- Must use getUserMedia API for microphone access
- Audio format: PCM 16-bit, 16kHz sample rate, mono channel
- Must be base64-encoded for JSON transmission
- Azure Realtime API expects `input_audio_buffer.append` events
- Must handle permission denial gracefully
- Must work alongside Phase 5's WebSocket connection

</domain>

<decisions>
## Implementation Decisions

### Audio Processing: AudioWorklet
**Decision:** Use AudioWorklet for audio processing
**Rationale:** Modern approach that runs on a separate thread, better performance, avoids main thread glitches. Recommended for production use despite slightly more setup.
**Implementation:** 
- Create `audio-processor.js` worklet that processes 100ms chunks
- Resample to 16kHz using Web Audio API resampling
- Convert to PCM 16-bit Int16Array
- PostMessage chunks to main thread

### Chunk Size: 100ms (~3200 samples)
**Decision:** Capture audio in 100ms chunks
**Rationale:** Good balance between low latency and reasonable overhead. At 16kHz, 100ms = 1600 samples per channel × 2 bytes = 3200 bytes per chunk before base64.
**Calculation:** 16000 samples/sec × 0.1 sec = 1600 samples × 16-bit = 3200 bytes

### Permission Handling: UI Message with Retry
**Decision:** Show clear UI message when permission is denied with option to retry
**Rationale:** Users need feedback on why the interview can't start. Retry option allows them to fix browser settings and try again.
**Implementation:**
- Request permission on "Start Interview" button click
- If denied: Show modal with instructions to enable microphone
- Provide "Try Again" button that re-requests permission

### Resampling Strategy
**Decision:** Use Web Audio API's built-in resampling
**Rationale:** Browsers resample automatically when creating AudioBuffer with different sample rate. Create offline context at 16kHz to get correct output.
**Flow:**
1. getUserMedia at default sample rate (usually 44.1kHz or 48kHz)
2. AudioWorklet processes input
3. Resample to 16kHz target
4. Convert Float32 → Int16 PCM
5. Base64 encode for transmission

</decisions>

<code_context>
## Existing Code Context

**From Phase 3:**
- main.py configured with session.update including audio format settings
- Azure expects `input_audio_buffer.append` events with base64 PCM data
- WebSocket connection at `/ws/interview/{session_id}`
- Audio format configured: pcm16 (16-bit PCM)

**Integration Points:**
- Frontend will be in `static/index.html` and `static/audio-processor.js`
- Audio capture module needs to work with WebSocket module (Phase 5)
- Capture starts when user clicks "Start Interview"
- Chunks are queued and sent via WebSocket

**File Structure:**
```
static/
├── index.html          # Main frontend (Phase 4 adds audio capture, Phase 5 adds WebSocket)
├── audio-processor.js  # AudioWorklet for processing
└── app.js             # (Phase 5) Main application logic
```

</code_context>

<specifics>
## Specific Implementation Details

### AudioWorklet Processor (audio-processor.js)
```javascript
class AudioProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this.bufferSize = 1600; // 100ms at 16kHz
    this.buffer = new Float32Array(this.bufferSize);
    this.bufferIndex = 0;
  }

  process(inputs, outputs, parameters) {
    const input = inputs[0];
    if (input.length === 0) return true;
    
    const channel = input[0];
    // Accumulate samples, send when buffer full
    // Convert to Int16 and postMessage to main thread
  }
}
```

### Main Thread Integration (index.html script)
```javascript
class AudioCapture {
  constructor() {
    this.stream = null;
    this.audioContext = null;
    this.worklet = null;
  }

  async initialize() {
    // 1. Request microphone permission
    this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    
    // 2. Create audio context at 16kHz
    this.audioContext = new AudioContext({ sampleRate: 16000 });
    
    // 3. Add AudioWorklet module
    await this.audioContext.audioWorklet.addModule('audio-processor.js');
    
    // 4. Create worklet node
    this.worklet = new AudioWorkletNode(this.audioContext, 'audio-processor');
    
    // 5. Connect microphone → worklet
    const source = this.audioContext.createMediaStreamSource(this.stream);
    source.connect(this.worklet);
  }

  onAudioChunk(chunk) {
    // Convert Float32 to Int16
    const int16Array = new Int16Array(chunk.length);
    for (let i = 0; i < chunk.length; i++) {
      int16Array[i] = Math.max(-32768, Math.min(32767, chunk[i] * 32768));
    }
    
    // Base64 encode
    const base64 = btoa(String.fromCharCode(...new Uint8Array(int16Array.buffer)));
    
    // Send via WebSocket (Phase 5 will integrate)
    return base64;
  }
}
```

### Permission Denial Handling
```javascript
async function requestMicrophone() {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    return { success: true, stream };
  } catch (err) {
    if (err.name === 'NotAllowedError') {
      showPermissionModal();
      return { success: false, error: 'permission_denied' };
    }
    return { success: false, error: err.message };
  }
}
```

### UI for Permission Denial
- Modal overlay with clear message
- Instructions to enable microphone in browser settings
- "Try Again" button
- "Cancel" button to return to upload screen

### Files to Create/Modify
1. **static/audio-processor.js** - AudioWorklet processor (new)
2. **static/index.html** - Add audio capture module and permission UI (modify/extend)

### Dependencies
- Modern browser with Web Audio API support
- getUserMedia API support
- AudioWorklet support (all modern browsers)

</specifics>

<deferred>
## Deferred Ideas

- Echo cancellation / noise suppression tuning
- Visual audio level indicator (VU meter)
- Multiple microphone selection
- Audio quality fallback options
- Recording for playback/review
- Volume normalization

</deferred>

---
*Context gathered via interactive discuss - Phase 4*
