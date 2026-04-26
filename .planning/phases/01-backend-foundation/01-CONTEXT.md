# Phase 1: Backend Foundation - Context

**Gathered:** 2025-04-22
**Status:** Ready for planning
**Mode:** Interactive discuss

<domain>
## Phase Boundary

Build a FastAPI backend that serves as the foundation for the Interview Reviewer application. This phase establishes the HTTP server, PDF upload handling, text extraction, session management, and static file serving capabilities.

**Input:** User uploads a PDF resume via HTTP POST request
**Output:** Session ID associated with extracted resume text, served via API endpoint

**Key Constraints:**
- Must use PyPDF2 for PDF text extraction
- Session storage is in-memory (dictionary) for v1
- Maximum upload size: 5 MB
- Must serve static frontend files from root URL
- Must read Azure credentials from .env file

</domain>

<decisions>
## Implementation Decisions

### PDF Library: PyPDF2
**Decision:** Use PyPDF2 for PDF text extraction
**Rationale:** Lighter weight dependency, simpler API, sufficient for standard resume text extraction. Chosen over pdfplumber to minimize dependencies for v1.

### Session Storage: In-Memory Dictionary
**Decision:** Store session data (session_id → resume_text mapping) in a Python dictionary
**Rationale:** Simplest approach for v1. No persistence required per project specs. Sessions lost on server restart is acceptable for MVP.
**Implementation:** Global `sessions: dict[str, str]` in main.py

### Upload Size Limit: 5 MB
**Decision:** Cap PDF uploads at 5 MB
**Rationale:** Reasonable limit for text-based resumes, prevents abuse while allowing complex resumes with some graphics.

### Framework: FastAPI
**Decision:** Use FastAPI with uvicorn
**Rationale:** Modern, async-capable, automatic API documentation, good WebSocket support (needed for Phase 2).

</decisions>

<code_context>
## Existing Code Insights

This is a greenfield phase. No existing code to consider.

**Project Structure to Create:**
```
interview_reviewer/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── static/                 # Frontend static files
│   └── (empty for now - Phase 5 will populate)
└── .env                    # Environment variables (user-created, gitignored)
```

</code_context>

<specifics>
## Specific Implementation Details

### Endpoints Required
1. `POST /upload_resume` - Accept multipart/form-data with PDF file
   - Validate file type (application/pdf)
   - Enforce 5 MB size limit
   - Extract text using PyPDF2
   - Generate UUID for session_id
   - Store in sessions dict
   - Return JSON: `{session_id, resume_preview}`

2. `GET /` - Serve static index.html (for Phase 5, placeholder now)

### Environment Variables
Required in .env:
```
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_DEPLOYMENT=gpt-4o-realtime-preview
```

Load using `python-dotenv` at startup.

### Dependencies
```
fastapi
uvicorn
python-multipart
PyPDF2
python-dotenv
```

### Error Handling
- Invalid file type → 400 Bad Request
- File too large → 413 Payload Too Large
- PDF read error → 422 Unprocessable Entity with error message
- Missing .env → Fail fast with clear error on startup

</specifics>

<deferred>
## Deferred Ideas

- Persistent session storage (Redis/database) - for v2
- PDF preview/thumbnail generation - not needed for v1
- Resume parsing into structured fields - out of scope
- Authentication/authorization - future enhancement

</deferred>

---
*Context gathered via interactive discuss - Phase 1*
