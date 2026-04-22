# Features Research: AI Interview Platform

## Table Stakes (Must Have)

### Resume Handling
- PDF upload and text extraction
- Session association with resume content
- Resume text injection into system prompt

### Voice Interface
- Real-time bidirectional audio
- Microphone capture (getUserMedia)
- Audio playback queue management
- Visual feedback (pulsing mic indicator)

### Interview Flow
- AI interviewer persona (senior technical)
- Resume-based questioning
- Turn counting (7-8 conversational turns)
- Graceful verbal conclusion
- Tool calling for results submission

### Results Display
- Technical score (1-100)
- Communication score (1-100)
- Fumbling/stuttering detection
- Areas of improvement
- Detailed review text

## Differentiators (Competitive Advantage)

### Cross-Questioning
- AI picks specific terms from user answers
- Deep drilling on mentioned technologies
- Adaptive follow-up questions

### Audio Quality Analysis
- Native audio model assesses speaking clarity
- Confidence detection from speech patterns
- Fumbling/stuttering identification

### Strict Interview Discipline
- Hard turn limit (not time-based)
- Mandatory graceful exit statement
- Synchronized audio completion before results

## Anti-Features (Don't Build)

| Feature | Reason |
|---------|--------|
| Video interviews | Out of scope, adds complexity |
| Text chat mode | Defeats voice-to-voice purpose |
| Multi-language | English only for v1 |
| Persistent history | Session-based, no auth needed |
| Real-time transcript display | Audio-only maintains focus |
| Multiple interview types | Technical only for v1 |
| Resume editing | Parse-only scope |
| User accounts | Session-scoped, no registration |

## v1 Scope

Core loop: Upload → Interview (8 turns) → Scorecard

Focus: Single-session technical interviews with resume context.
