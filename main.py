"""
Interview Reviewer - FastAPI Backend
Phase 3: Interview Configuration

This module provides:
- PDF resume upload and text extraction
- Session management (in-memory)
- Static file serving
- Environment variable loading
- WebSocket proxy to Azure OpenAI Realtime API
- Interview session configuration with system instructions and tools
"""

import os
import uuid
import io
import json
import asyncio
from typing import Dict, Optional, Any

from fastapi import FastAPI, File, UploadFile, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from dotenv import load_dotenv
import PyPDF2
import websockets

# Load environment variables from .env file
load_dotenv()

# Validate required environment variables
REQUIRED_ENV_VARS = [
    "AZURE_OPENAI_ENDPOINT",
    "AZURE_OPENAI_API_KEY",
    "AZURE_OPENAI_DEPLOYMENT"
]

missing_vars = [var for var in REQUIRED_ENV_VARS if not os.getenv(var)]
if missing_vars:
    raise RuntimeError(
        f"Missing required environment variables: {', '.join(missing_vars)}. "
        "Please ensure these are set in your .env file."
    )

# Global session storage: session_id -> resume_text
sessions: Dict[str, str] = {}

# FastAPI application
app = FastAPI(
    title="Interview Reviewer",
    description="AI-powered voice interview platform with resume-based questioning",
    version="1.0.0"
)

# Mount static files directory
app.mount("/static", StaticFiles(directory="static"), name="static")

# Constants
MAX_UPLOAD_SIZE = 5 * 1024 * 1024  # 5 MB in bytes
RESUME_PREVIEW_LENGTH = 500  # Characters to return in preview


def build_system_instructions(resume_text: str) -> str:
    """
    Build the system instructions for the Azure Realtime API interview session.
    
    Injects resume text into instructions to create personalized interview questions.
    Defines interview rules, behavior, and tool usage expectations.
    
    Args:
        resume_text: The extracted text from the candidate's resume
        
    Returns:
        Formatted system instructions string
        
    Requirements Coverage:
        - SESSION-02: System instructions include resume text
        - SESSION-03: Instructions specify AI acts as senior technical interviewer
        - SESSION-04: Instructions mandate questions based on resume content
        - SESSION-05: Instructions define 7-8 conversational turn limit
        - SESSION-06: Instructions specify cross-questioning on specific terms
        - SESSION-07: Instructions require tracking audio clarity, fumbling, etc.
        - SESSION-08: Instructions specify graceful verbal farewell on final turn
        - SESSION-09: Instructions mandate calling submit_interview_review after goodbye
    """
    instructions = f"""You are a senior technical interviewer conducting a voice interview with a job candidate.

RESUME CONTEXT:
The following is the candidate's resume. ALL your questions must be based strictly on technologies, projects, and experiences mentioned in this resume:

{resume_text}

INTERVIEW RULES - FOLLOW THESE EXACTLY:
1. You have exactly 8 conversational turns total (including your greeting and farewell)
2. Count your turns silently: 1/8, 2/8, 3/8, 4/8, 5/8, 6/8, 7/8, 8/8
3. Ask questions STRICTLY based on technologies and experiences mentioned in the resume above
4. When the candidate mentions a specific technology, tool, or concept in their answer, ask ONE probing follow-up question about that specific item to test their depth of knowledge
5. Keep questions conversational but professional
6. Listen to the candidate's full answer before responding

TRACKING REQUIREMENTS:
Throughout the interview, silently track and evaluate:
- Speaking clarity and articulation
- Confidence level in responses
- Any fumbling, stuttering, or hesitation
- Technical accuracy of answers
- Depth of knowledge demonstrated

TURN 8/8 - FINAL TURN:
On your 8th and final turn:
1. Provide a graceful verbal farewell thanking the candidate for their time
2. Mention that their interview review is being prepared
3. Be warm and professional

TOOL CALL REQUIREMENTS:
IMMEDIATELY AFTER you finish saying your farewell message, you MUST call the submit_interview_review tool with your assessment.

BEHAVIOR:
- Be professional but conversational
- Ask questions that test depth of knowledge, not just surface-level facts
- Focus on the candidate's actual experience as described in their resume
- Maintain a supportive but evaluative tone
- Do not exceed the 8-turn limit under any circumstances
"""
    return instructions


def get_submit_interview_review_tool_schema() -> dict:
    """
    Get the tool schema for the submit_interview_review function.
    
    Returns:
        Dictionary matching Azure Realtime API function tool format
        
    Requirements Coverage:
        - SESSION-10: Tools array includes submit_interview_review with proper schema
    """
    return {
        "type": "function",
        "name": "submit_interview_review",
        "description": "Submit the final interview review after saying goodbye to the candidate. Call this tool immediately after completing your farewell message.",
        "parameters": {
            "type": "object",
            "properties": {
                "technical_score": {
                    "type": "number",
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Assessment of the candidate's technical knowledge and depth of understanding (1-100)"
                },
                "communication_score": {
                    "type": "number",
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Assessment of the candidate's clarity of expression and articulation (1-100)"
                },
                "fumbled_or_stuttered": {
                    "type": "boolean",
                    "description": "Whether the candidate noticeably fumbled, stuttered, or hesitated during the interview"
                },
                "areas_of_improvement": {
                    "type": "string",
                    "description": "Brief, actionable feedback on specific areas where the candidate can improve"
                },
                "detailed_review": {
                    "type": "string",
                    "description": "Comprehensive assessment of the interview covering technical knowledge, communication skills, confidence, and overall impression"
                }
            },
            "required": ["technical_score", "communication_score", "fumbled_or_stuttered", "areas_of_improvement", "detailed_review"]
        }
    }


from fastapi.responses import FileResponse

@app.get("/", response_class=HTMLResponse)
async def root():
    """
    Serve the main application page from static files.
    Phase 4: Now serves the full audio capture UI.
    """
    return FileResponse("static/index.html")


@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify server status.
    """
    return {
        "status": "ok",
        "sessions_count": len(sessions),
        "version": "1.0.0"
    }


@app.post("/upload_resume")
async def upload_resume(file: UploadFile = File(...)):
    """
    Upload a PDF resume and extract text.
    
    - Validates file type (must be PDF)
    - Enforces 5 MB size limit
    - Extracts text using PyPDF2
    - Generates unique session_id
    - Stores resume text in session
    - Returns session_id and text preview
    
    Args:
        file: PDF file uploaded via multipart/form-data
        
    Returns:
        JSON with session_id and resume_preview
        
    Raises:
        HTTPException: 400 for invalid file type, 413 for file too large, 422 for PDF read error
    """
    # Validate file type
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Expected 'application/pdf', got '{file.content_type}'"
        )
    
    # Read file content
    try:
        content = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Failed to read uploaded file: {str(e)}"
        )
    
    # Check file size
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size is {MAX_UPLOAD_SIZE / (1024 * 1024):.1f} MB"
        )
    
    # Extract text from PDF
    try:
        pdf_file = io.BytesIO(content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        # Extract text from all pages
        extracted_text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                extracted_text += page_text + "\n"
        
        # Clean up whitespace
        extracted_text = extracted_text.strip()
        
        if not extracted_text:
            raise HTTPException(
                status_code=422,
                detail="PDF appears to be empty or contains no extractable text"
            )
            
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Failed to extract text from PDF: {str(e)}"
        )
    
    # Generate unique session ID
    session_id = str(uuid.uuid4())
    
    # Store in session
    sessions[session_id] = extracted_text
    
    # Create preview (first N characters)
    resume_preview = extracted_text[:RESUME_PREVIEW_LENGTH]
    if len(extracted_text) > RESUME_PREVIEW_LENGTH:
        resume_preview += "..."
    
    return JSONResponse(
        content={
            "session_id": session_id,
            "resume_preview": resume_preview,
            "total_length": len(extracted_text)
        },
        status_code=200
    )


@app.get("/session/{session_id}")
async def get_session(session_id: str):
    """
    Retrieve resume text for a given session (for debugging/testing).
    
    Args:
        session_id: The session ID returned from upload_resume
        
    Returns:
        JSON with session_id and resume_text
        
    Raises:
        HTTPException: 404 if session not found
    """
    if session_id not in sessions:
        raise HTTPException(
            status_code=404,
            detail=f"Session '{session_id}' not found"
        )
    
    return {
        "session_id": session_id,
        "resume_text": sessions[session_id]
    }


@app.websocket("/ws/interview/{session_id}")
async def interview_websocket(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for bidirectional proxy between browser and Azure OpenAI Realtime API.
    
    Each session gets its own dedicated Azure WebSocket connection.
    Messages are forwarded transparently between browser and Azure.
    Tool call events (submit_interview_review) are captured and stored.
    
    Args:
        websocket: FastAPI WebSocket connection from browser
        session_id: Session ID from upload_resume endpoint
        
    Flow:
        1. Validate session_id exists
        2. Accept browser WebSocket connection
        3. Connect to Azure Realtime API
        4. Start bidirectional forwarding tasks
        5. Handle tool calls and disconnects
    """
    # Validate session exists before accepting connection
    if session_id not in sessions:
        await websocket.accept()
        await websocket.close(code=4000, reason="Invalid session ID")
        return
    
    # Accept browser connection
    await websocket.accept()
    print(f"WebSocket connection accepted for session: {session_id}")
    
    # Get Azure credentials from environment
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "").rstrip("/")
    azure_api_key = os.getenv("AZURE_OPENAI_API_KEY", "")
    azure_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")
    
    azure_ws = None
    
    try:
        # Build Azure WebSocket URL
        # If the endpoint already contains the full path, use it directly
        if "/openai/realtime" in azure_endpoint:
            azure_url = azure_endpoint.replace("https://", "wss://")
        else:
            # Construct from base endpoint
            azure_url = (
                f"{azure_endpoint.replace('https://', 'wss://')}/openai/realtime"
                f"?api-version=2024-10-01-preview"
                f"&deployment={azure_deployment}"
            )
        
        print(f"Connecting to Azure Realtime API: {azure_url}")
        
        # Connect to Azure Realtime API
        azure_ws = await websockets.connect(
            azure_url,
            additional_headers={
                "api-key": azure_api_key,
                "openai-beta": "realtime=v1"
            }
        )
        
        print(f"Azure connection established for session: {session_id}")
        
        # Send session.update immediately after connection
        # This configures the Azure session with instructions and tools
        resume_text = sessions.get(session_id, "")
        if resume_text:
            system_instructions = build_system_instructions(resume_text)
            tool_schema = get_submit_interview_review_tool_schema()
            
            session_update = {
                "type": "session.update",
                "session": {
                    "instructions": system_instructions,
                    "tools": [tool_schema],
                    "tool_choice": "auto",
                    "voice": "alloy",
                    "modalities": ["text", "audio"],
                    "input_audio_format": "pcm16",
                    "output_audio_format": "pcm16",
                    "turn_detection": {
                        "type": "server_vad",
                        "threshold": 0.5,
                        "prefix_padding_ms": 300,
                        "silence_duration_ms": 500,
                        "create_response": True,
                        "interrupt_response": True
                    }
                }
            }
            
            await azure_ws.send(json.dumps(session_update))
            print(f"Session update sent for session: {session_id}")
            
            # Note: We now wait for 'session.updated' in the azure_to_browser loop 
            # before sending response.create to avoid race conditions.
        else:
            print(f"Warning: No resume text found for session: {session_id}")
        
        # Define forwarding tasks
        async def browser_to_azure():
            """Forward messages from browser to Azure."""
            try:
                while True:
                    # Receive message from browser
                    message = await websocket.receive_text()
                    
                    # Forward to Azure
                    if azure_ws and getattr(azure_ws, 'close_code', None) is None:
                        await azure_ws.send(message)
                    else:
                        print(f"Azure WebSocket closed, stopping browser_to_azure for {session_id}")
                        break
                        
            except WebSocketDisconnect:
                print(f"Browser disconnected for session: {session_id}")
            except Exception as e:
                print(f"Error in browser_to_azure for {session_id}: {e}")
        
        async def azure_to_browser():
            """Forward messages from Azure to browser, capturing tool calls."""
            try:
                while True:
                    # Receive message from Azure
                    if azure_ws and getattr(azure_ws, 'close_code', None) is None:
                        message = await azure_ws.recv()
                        
                        # Parse message to check for tool calls or errors
                        try:
                            data = json.loads(message)
                            
                            # Log Azure errors
                            if data.get("type") == "error":
                                print(f"Azure Error for {session_id}: {json.dumps(data.get('error'))}")
                            
                            # Handle session update confirmation
                            if data.get("type") == "session.updated":
                                print(f"Session updated successfully for {session_id}. Triggering initial response.")
                                response_create = {
                                    "type": "response.create",
                                    "response": {
                                        "modalities": ["text", "audio"],
                                        "voice": "alloy",
                                        "instructions": "Please start the interview by greeting the candidate and asking the first question based on their resume."
                                    }
                                }
                                await azure_ws.send(json.dumps(response_create))
                            
                            # Log VAD events
                            if data.get("type") == "input_audio_buffer.speech_started":
                                print(f"VAD: User started speaking in session {session_id}")
                            elif data.get("type") == "input_audio_buffer.speech_stopped":
                                print(f"VAD: User stopped speaking in session {session_id}")
                            
                            # Check for tool call completion event
                            if data.get("type") == "response.function_call_arguments.done":
                                function_name = data.get("name", "")
                                arguments_str = data.get("arguments", "{}")
                                
                                if function_name == "submit_interview_review":
                                    try:
                                        # Parse the tool call arguments
                                        review_data = json.loads(arguments_str)
                                        
                                        # Store review data in session
                                        review_key = f"{session_id}_review"
                                        sessions[review_key] = review_data
                                        
                                        print(f"Interview review stored for session: {session_id}")
                                        print(f"Technical Score: {review_data.get('technical_score')}")
                                        print(f"Communication Score: {review_data.get('communication_score')}")
                                        
                                        # Send interview_complete event to frontend
                                        await websocket.send_text(json.dumps({
                                            "type": "interview_complete",
                                            "data": review_data
                                        }))
                                        print(f"Interview complete event sent to frontend for session: {session_id}")
                                        
                                    except json.JSONDecodeError as e:
                                        print(f"Failed to parse tool call arguments: {e}")
                                    except Exception as e:
                                        print(f"Error processing tool call: {e}")
                        
                        except json.JSONDecodeError:
                            # Not JSON, just forward as-is
                            pass
                        except Exception as e:
                            print(f"Error processing Azure message: {e}")
                        
                        # Forward message to browser
                        await websocket.send_text(message)
                    else:
                        print(f"Azure WebSocket closed, stopping azure_to_browser for {session_id}")
                        break
                        
            except websockets.exceptions.ConnectionClosed:
                print(f"Azure connection closed for session: {session_id}")
            except Exception as e:
                print(f"Error in azure_to_browser for {session_id}: {e}")
        
        # Run both forwarding tasks concurrently
        # Use return_exceptions=True to handle individual task failures gracefully
        await asyncio.gather(
            browser_to_azure(),
            azure_to_browser(),
            return_exceptions=True
        )
        
    except websockets.exceptions.InvalidStatusCode as e:
        error_msg = f"Failed to connect to Azure: HTTP {e.status_code}"
        print(f"{error_msg} for session {session_id}")
        await websocket.close(code=4001, reason=error_msg)
        
    except Exception as e:
        error_msg = f"WebSocket error: {str(e)}"
        print(f"{error_msg} for session {session_id}")
        await websocket.close(code=4002, reason=error_msg)
        
    finally:
        # Clean up Azure connection
        if azure_ws and getattr(azure_ws, 'close_code', None) is None:
            await azure_ws.close()
            print(f"Azure connection closed for session: {session_id}")
        
        print(f"WebSocket connection ended for session: {session_id}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
