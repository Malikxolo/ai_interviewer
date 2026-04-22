---
phase: 4
plan: 04
name: Audio Capture
type: implementation
autonomous: true
wave: 1
depends_on: [03-03]
requirements:
  - AUDIO-01
  - AUDIO-02
tags: [audio, frontend, webaudio, pcm]
---

# Phase 4 Plan: Audio Capture

## Objective
Implement browser-side audio capture using the Web Audio API. Capture microphone input, process it into PCM 16kHz mono format, and prepare it for transmission to the backend WebSocket.

## Context
- @04-CONTEXT.md
- @../../../PROJECT.md
- @../../../REQUIREMENTS.md

## Current State
Phase 1-3 are complete. The backend has:
- FastAPI with WebSocket proxy to Azure
- PDF upload and text extraction
- Interview configuration with system instructions and tools
- Static file serving at `/static` endpoint

The `static/` directory needs to be created with the audio capture implementation.

## Implementation Decisions

From @04-CONTEXT.md:
1. **AudioWorklet**: Modern approach for audio processing on separate thread
2. **Chunk Size**: 100ms chunks (~3200 bytes at 16kHz)
3. **Permission Handling**: UI modal with retry option
4. **Resampling**: Web Audio API's built-in resampling to 16kHz
5. **Format**: PCM 16-bit signed integers, base64-encoded

## Success Criteria
- [ ] Microphone access requested via getUserMedia
- [ ] Permission denial handled gracefully with UI message
- [ ] Audio captured and processed in real-time
- [ ] Audio encoded to PCM 16kHz mono format
- [ ] Audio chunks are base64-encoded and ready for WebSocket transmission
- [ ] Code is modular and ready for Phase 5 WebSocket integration

## Tasks

### Task 1: Create AudioWorklet Processor (audio-processor.js)
**Type:** auto
**File:** `static/audio-processor.js`

Create an AudioWorklet processor that:
- Receives audio from microphone at browser's default sample rate
- Accumulates samples into 100ms buffers (1600 samples at 16kHz target)
- Resamples using Web Audio API's native resampling (via offline context)
- Converts Float32 samples to Int16 PCM
- Posts base64-encoded chunks to main thread

**Done When:**
- AudioWorklet processor class is defined and registered
- Processes audio in 100ms chunks
- Converts to Int16 PCM format
- Base64 encodes and posts to main thread

---

### Task 2: Create Audio Capture Module (index.html - AudioCapture class)
**Type:** auto
**File:** `static/index.html`

Create the main AudioCapture class in index.html that:
- Manages microphone permission requests
- Creates AudioContext at 16kHz sample rate
- Loads and connects the AudioWorklet processor
- Handles audio chunks from worklet
- Provides start/stop methods
- Integrates with Phase 5 WebSocket (placeholder for now)

**Done When:**
- AudioCapture class is defined with initialize(), start(), stop() methods
- getUserMedia permission handling implemented
- AudioContext and AudioWorklet properly connected
- Audio chunks received and base64-encoded

---

### Task 3: Implement Permission Denial UI
**Type:** auto
**File:** `static/index.html`

Create UI elements for handling microphone permission:
- Modal overlay for permission denial message
- Clear instructions on how to enable microphone
- "Try Again" button to re-request permission
- "Cancel" button to return to upload screen

**Done When:**
- Permission denial modal HTML/CSS created
- JavaScript handlers for Try Again and Cancel buttons
- Modal shown when NotAllowedError occurs

---

### Task 4: Test Audio Flow
**Type:** auto
**File:** `static/index.html`, `static/audio-processor.js`

Test the complete audio capture flow:
- Permission request works
- Audio capture starts without errors
- Audio chunks are generated at expected rate (10 chunks/second)
- Data is properly base64-encoded
- No audio glitches or processing errors

**Done When:**
- Audio capture initializes successfully
- Chunks are produced at ~10 chunks/second
- Base64 data is valid and decodable
- No console errors during capture

## Output Files

| File | Type | Description |
|------|------|-------------|
| `static/audio-processor.js` | Create | AudioWorklet processor for PCM encoding |
| `static/index.html` | Create | Main HTML with AudioCapture class and UI |

## Verification

After completing all tasks:
1. Start the backend: `uvicorn main:app --reload`
2. Open browser to `http://localhost:8000`
3. Click "Start Interview" button
4. Grant microphone permission
5. Open browser console and verify:
   - "Audio capture started" message
   - Regular "Audio chunk: XXX bytes" messages (~10 per second)
   - Base64 strings are valid (should decode to ~3200 bytes)
6. Test permission denial:
   - Block microphone in browser
   - Refresh and click Start Interview
   - Verify modal appears with instructions
   - Click "Try Again" and grant permission
   - Verify capture starts successfully

## Notes

- The audio chunks are prepared for Phase 5 WebSocket integration
- Azure Realtime API expects `input_audio_buffer.append` events with base64 PCM data
- Audio format must be PCM 16-bit, 16kHz sample rate, mono channel
- Web Audio API's native resampling will handle converting from browser's default rate (44.1kHz or 48kHz) to 16kHz
