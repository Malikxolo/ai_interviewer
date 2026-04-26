/**
 * AudioWorklet Processor for Interview Reviewer
 * Phase 4: Audio Capture
 * 
 * Updated to send raw PCM data to main thread because btoa is not available in Worklet scope.
 */

class AudioProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    
    // Configuration
    this.targetSampleRate = 24000;  // Azure requires 24kHz for pcm16
    this.chunkDurationMs = 100;     // 100ms chunks
    this.bufferSize = Math.floor(this.targetSampleRate * this.chunkDurationMs / 1000); // 2400 samples
    
    // Buffer for accumulating samples
    this.buffer = new Float32Array(this.bufferSize);
    this.bufferIndex = 0;
    
    // Track sample rate conversion
    this.inputSampleRate = sampleRate; 
    this.resampleRatio = this.targetSampleRate / this.inputSampleRate;
    
    // Resampling accumulator
    this.resampleAccumulator = 0;
    
    console.log(`[AudioWorklet] Initialized: input=${this.inputSampleRate}Hz, target=${this.targetSampleRate}Hz, chunk=${this.bufferSize} samples`);
  }

  process(inputs, outputs, parameters) {
    const input = inputs[0];
    if (input.length === 0) return true;

    const channel = input[0];
    
    for (let i = 0; i < channel.length; i++) {
      this.resampleAccumulator += this.resampleRatio;
      
      if (this.resampleAccumulator >= 1) {
        const sample = channel[i];
        
        if (this.bufferIndex < this.bufferSize) {
          this.buffer[this.bufferIndex] = sample;
          this.bufferIndex++;
        }
        
        this.resampleAccumulator -= 1;
        
        if (this.bufferIndex >= this.bufferSize) {
          this.sendChunk();
          this.bufferIndex = 0;
        }
      }
    }

    return true;
  }

  sendChunk() {
    // Convert Float32 to Int16 PCM
    const int16Array = new Int16Array(this.bufferSize);
    for (let i = 0; i < this.bufferSize; i++) {
      const sample = Math.max(-1, Math.min(1, this.buffer[i]));
      int16Array[i] = Math.floor(sample * 32767);
    }
    
    // Send raw buffer to main thread (extremely efficient)
    // We send the buffer of the Int16Array
    this.port.postMessage({
      type: 'audio-chunk',
      buffer: int16Array.buffer,
      samples: this.bufferSize,
      timestamp: Date.now()
    }, [int16Array.buffer]); // Transfer the buffer to avoid copying
  }
}

registerProcessor('audio-processor', AudioProcessor);
