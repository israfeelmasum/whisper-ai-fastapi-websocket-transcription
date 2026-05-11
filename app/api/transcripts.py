"""
REST API endpoints for retrieving saved transcripts.
"""
from typing import Optional

from fastapi import APIRouter, HTTPException, Header

from app.config import settings
from app.services.transcript_storage import transcript_storage

router = APIRouter(prefix="/transcripts", tags=["transcripts"])


def verify_session_secret(x_session_secret: Optional[str] = Header(None)) -> None:
    """Verify the session secret key."""
    if x_session_secret != settings.session_secret_key:
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing session secret key"
        )


@router.get("")
async def list_transcripts(x_session_secret: Optional[str] = Header(None)):
    """List all saved transcripts."""
    verify_session_secret(x_session_secret)
    transcripts = transcript_storage.list_transcripts()
    return {"transcripts": transcripts, "count": len(transcripts)}


@router.get("/{filename}")
async def get_transcript(
    filename: str,
    x_session_secret: Optional[str] = Header(None),
):
    """Get a specific saved transcript by filename."""
    verify_session_secret(x_session_secret)
    transcript = transcript_storage.get_transcript(filename)
    if transcript is None:
        raise HTTPException(status_code=404, detail="Transcript not found")
    return transcript
