"""
Service for persisting conversation transcripts as JSON files.
"""
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional

from app.config import settings

logger = logging.getLogger(__name__)


class TranscriptStorage:
    """Saves and retrieves conversation transcripts as JSON files."""

    def __init__(self):
        self._dir = settings.transcripts_dir

    def save(
        self,
        session_id: str,
        conversation: List[Dict[str, Any]],
        stats: Dict[str, Any],
    ) -> Optional[Path]:
        """Save a conversation transcript to a JSON file.

        Returns the file path on success, None on failure.
        """
        if not conversation:
            logger.info(f"No conversation data to save for session {session_id}")
            return None

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"{session_id}_{timestamp}.json"
        filepath = self._dir / filename

        data = {
            "session_id": session_id,
            "saved_at": datetime.utcnow().isoformat(),
            "stats": stats,
            "conversation": conversation,
        }

        try:
            filepath.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            logger.info(f"Transcript saved: {filepath}")
            return filepath
        except Exception as e:
            logger.error(f"Failed to save transcript for {session_id}: {e}")
            return None

    def list_transcripts(self) -> List[Dict[str, Any]]:
        """List all saved transcripts (metadata only)."""
        transcripts = []
        for f in sorted(self._dir.glob("*.json"), reverse=True):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                transcripts.append({
                    "filename": f.name,
                    "session_id": data.get("session_id"),
                    "saved_at": data.get("saved_at"),
                    "stats": data.get("stats", {}),
                    "turns_count": len(data.get("conversation", [])),
                })
            except Exception:
                continue
        return transcripts

    def get_transcript(self, filename: str) -> Optional[Dict[str, Any]]:
        """Load a specific transcript by filename."""
        filepath = self._dir / filename
        if not filepath.exists() or not filepath.suffix == ".json":
            return None
        try:
            return json.loads(filepath.read_text(encoding="utf-8"))
        except Exception:
            return None


transcript_storage = TranscriptStorage()
