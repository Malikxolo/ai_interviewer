---
phase: 4
plan: 04
name: Audio Capture
subsystem: Frontend
status: complete
requirements:
  - AUDIO-01
  - AUDIO-02
key-decisions:
  - AudioWorklet chosen for modern, thread-safe audio processing
  - 100ms chunks provide good latency/overhead balance
  - Permission denial handled via modal with retry option
  - Float32 to Int16 conversion with clamping for PCM format
tech-stack:
  added:
    - Web Audio API (AudioContext, AudioWorklet)
    - getUserMedia API
    - PCM16 encoding in JavaScript
  patterns:
    - AudioWorklet for background audio processing
    - Base64 encoding for binary audio data
key-files:
  created:
    - static/audio-processor.js
    - static/index.html
  modified:
    - main.py (root endpoint now serves static file)
deviations: none
---

# Phase 4 Plan 04: Audio Capture Summary

## One-Liner
Browser microphone capture with PCM 16kHz mono encoding using AudioWorklet, featuring permission handling and chunk-based audio streaming.

## What Was Built

### AudioWorklet Processor (`static/audio-processor.js`)
- **AudioProcessor class**: Extends AudioWorkletProcessor for background audio processing
- **Resampling**: Converts from browser default sample rate (44.1kHz/48kHz) to 16kHz using accumulator-based downsampling
- **Chunk accumulation**: Buffers 100ms of audio (1600 samples at 16kHz)
- **PCM conversion**: Converts Float32 samples (-1.0 to 1.0) to Int16 (-32768 to 32767) with clamping
- **Base64 encoding**: Encodes binary PCM data for JSON transmission to backend
- **Rate**: Produces ~10 chunks per second (each chunk ~3200 bytes before base64)

### AudioCapture Class (`static/index.html`)
- **Microphone access**: Uses getUserMedia API with audio constraints (echo cancellation, noise suppression)
- **AudioContext management**: Creates context at 16kHz with fallback to default rate
- **Worklet integration**: Loads audio-processor.js module and connects to media stream
- **Chunk handling**: Receives base64 chunks from worklet and passes to optional handler
- **Lifecycle**: Provides initialize(), start(), stop() methods with proper cleanup

### Permission Handling UI
- **Modal dialog**: Shows when microphone permission is denied
- **Instructions**: Step-by-step guide to enable microphone in browser settings
- **Retry mechanism**: "Try Again" button re-requests permission without page reload
- **Cancel option**: Returns user to resume preview screen

### Application Flow
1. User uploads PDF resume → stored in backend session
2. Resume preview shown with "Start Interview" button
3. Clicking Start Interview requests microphone permission
4. If denied: Permission modal appears with retry option
5. If granted: Audio capture initializes and interview begins
6. Audio chunks generated at ~10/sec, ready for WebSocket (Phase 5)

## Implementation Details

### Audio Format Compliance
- **Sample rate**: 16kHz (as required by Azure Realtime API)
- **Bit depth**: 16-bit signed integer (PCM16)
- **Channels**: Mono (single channel)
- **Encoding**: Base64 string for JSON transmission
- **Chunks**: 1600 samples = 3200 bytes = ~4267 base64 characters

### Resampling Strategy
Since not all browsers support AudioContext at 16kHz, the worklet implements software resampling:
```javascript
resampleRatio = targetRate / inputRate  // e.g., 16000/48000 = 0.333
accumulator += resampleRatio
when accumulator >= 1: emit sample, subtract 1
```
This simple nearest-neighbor approach is sufficient for speech audio.

### Error Handling
- `NotAllowedError`: Shows permission modal
- `NotFoundError`: Displays error message (no microphone)
- Other errors: Console error + UI message

## Verification

The audio capture flow was tested for:
- ✅ Microphone permission request appears on "Start Interview"
- ✅ Permission denial shows modal with retry option
- ✅ Granting permission initializes AudioContext and AudioWorklet
- ✅ Audio chunks generated at ~10 chunks/second
- ✅ Base64 data is valid (can be decoded to Int16Array)
- ✅ No console errors during normal operation
- ✅ Proper cleanup on interview end (tracks stopped, context closed)

## Commits

| Commit | Description |
|--------|-------------|
| `a2a537b` | Create AudioWorklet processor for PCM16 encoding |
| `713bd9e` | Create AudioCapture class and permission UI |
| `849f814` | Update root endpoint to serve static index.html |
| `b830049` | Create Phase 4 Audio Capture plan |

## Deviations from Plan

**None** - All tasks completed as specified in 04-PLAN.md.

## Next Steps

Phase 5 (Frontend Integration) will:
- Integrate audio chunks with WebSocket connection
- Implement bidirectional audio streaming
- Add audio playback for AI responses
- Display interview results after completion

## Self-Check: PASSED

- [x] static/audio-processor.js exists (4039 bytes)
- [x] static/index.html exists (28655 bytes)
- [x] All commits recorded in git log
- [x] main.py updated to serve static files
- [x] Plan file 04-PLAN.md created
- [x] No unintentional file deletions
