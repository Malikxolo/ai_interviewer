/**
 * AudioWorklet Processor for Interview Reviewer
 * Phase 4: Audio Capture
 * 
 * This processor receives audio from the microphone, accumulates it into
 * 100ms chunks (1600 samples at 16kHz), converts to Int16 PCM, and
 * posts base64-encoded chunks to the main thread.
 * 
 * Requirements Coverage:
 *   - AUDIO-01: Frontend captures microphone audio using getUserMedia
 *   - AUDIO-02: Audio is encoded to PCM 16kHz mono format
 */

class AudioProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    
    // Configuration
    this.targetSampleRate = 16000;  // Azure requires 16kHz
    this.chunkDurationMs = 100;     // 100ms chunks
    this.bufferSize = Math.floor(this.targetSampleRate * this.chunkDurationMs / 1000); // 1600 samples
    
    // Buffer for accumulating samples
    this.buffer = new Float32Array(this.bufferSize);
    this.bufferIndex = 0;
    
    // Track sample rate conversion if needed
    this.inputSampleRate = sampleRate; // Web Audio provides this globally
    this.resampleRatio = this.targetSampleRate / this.inputSampleRate;
    
    // Resampling accumulator
    this.resampleAccumulator = 0;
    
    console.log(`[AudioWorklet] Initialized: input=${this.inputSampleRate}Hz, target=${this.targetSampleRate}Hz, chunk=${this.bufferSize} samples`);
  }

  /**
   * Process audio from input channels
   * @param {Float32Array[][]} inputs - Array of input channels
   * @param {Float32Array[][]} outputs - Array of output channels (not used)
   * @param {Object} parameters - Audio parameters
   * @returns {boolean} - Keep processor alive
   */
  process(inputs, outputs, parameters) {
    const input = inputs[0];
    
    // No input available
    if (input.length === 0) {
      return true;
    }

    // Get first channel (mono)
    const channel = input[0];
    
    // Process each input sample with resampling
    for (let i = 0; i < channel.length; i++) {
      this.resampleAccumulator += this.resampleRatio;
      
      // When accumulator reaches 1, we've accumulated enough input samples
      // to produce one output sample at the target rate
      if (this.resampleAccumulator >= 1) {
        // Simple nearest-neighbor resampling (good enough for speech)
        // For production, could use linear interpolation or higher quality
        const sample = channel[i];
        
        // Add to buffer
        if (this.bufferIndex < this.bufferSize) {
          this.buffer[this.bufferIndex] = sample;
          this.bufferIndex++;
        }
        
        this.resampleAccumulator -= 1;
        
        // Buffer is full - send to main thread
        if (this.bufferIndex >= this.bufferSize) {
          this.sendChunk();
          this.bufferIndex = 0;
        }
      }
    }

    // Keep processor alive
    return true;
  }

  /**
   * Send the current buffer as a base64-encoded PCM chunk
   */
  sendChunk() {
    // Convert Float32 (-1.0 to 1.0) to Int16 (-32768 to 32767)
    const int16Array = new Int16Array(this.bufferSize);
    
    for (let i = 0; i < this.bufferSize; i++) {
      // Clamp and convert to Int16
      const sample = Math.max(-1, Math.min(1, this.buffer[i]));
      int16Array[i] = Math.floor(sample * 32767);
    }
    
    // Convert Int16Array to base64 string
    // Int16Array -> Uint8Array -> binary string -> base64
    const uint8Array = new Uint8Array(int16Array.buffer);
    let binaryString = '';
    
    // Process in chunks to avoid stack overflow with large arrays
    const chunkSize = 0x8000; // 32KB chunks
    for (let i = 0; i < uint8Array.length; i += chunkSize) {
      const chunk = uint8Array.subarray(i, i + chunkSize);
      binaryString += String.fromCharCode.apply(null, chunk);
    }
    
    const base64String = btoa(binaryString);
    
    // Post to main thread
    this.port.postMessage({
      type: 'audio-chunk',
      data: base64String,
      samples: this.bufferSize,
      timestamp: Date.now()
    });
  }
}

// Register the processor
registerProcessor('audio-processor', AudioProcessor);
