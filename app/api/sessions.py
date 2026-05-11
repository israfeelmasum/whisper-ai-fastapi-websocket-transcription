"""
REST API endpoints for session management.
"""
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Header

from app.config import settings
from app.ws.transcribe import ws_handler

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/sessions", tags=["sessions"])


def verify_session_secret(x_session_secret: Optional[str] = Header(None)) -> None:
    """Verify the session secret key."""
    if x_session_secret != settings.session_secret_key:
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing session secret key"
        )


@router.get("")
async def list_sessions(x_session_secret: Optional[str] = Header(None)):
    """
    List all active transcription sessions.
    Requires session secret key.
    """
    verify_session_secret(x_session_secret)

    sessions = ws_handler.get_all_sessions()
    return {
        "sessions": sessions,
        "count": len(sessions),
    }


@router.get("/{session_id}")
async def get_session(
    session_id: str,
    x_session_secret: Optional[str] = Header(None),
):
    """
    Get details of a specific session.
    Requires session secret key.
    """
    verify_session_secret(x_session_secret)

    session = ws_handler.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")

    return session.to_dict()


@router.get("/{session_id}/conversation")
async def get_session_conversation(
    session_id: str,
    x_session_secret: Optional[str] = Header(None),
):
    """
    Get the conversation transcript from a session.
    Requires session secret key.
    """
    verify_session_secret(x_session_secret)

    session = ws_handler.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")

    return {
        "session_id": session_id,
        "conversation": session.transcriber.get_conversation(),
        "full_transcript": session.transcriber.get_full_transcript(),
        "stats": session.transcriber.get_session_stats(),
    }


@router.get("/{session_id}/stats")
async def get_session_stats(
    session_id: str,
    x_session_secret: Optional[str] = Header(None),
):
    """
    Get statistics for a session.
    Requires session secret key.
    """
    verify_session_secret(x_session_secret)

    session = ws_handler.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")

    return {
        "session_id": session_id,
        **session.transcriber.get_session_stats(),
    }
