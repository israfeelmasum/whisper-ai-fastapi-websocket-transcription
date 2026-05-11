"""
WebSocket endpoint for live audio transcription with conversation support.
"""
import asyncio
import json
import logging
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime

from fastapi import WebSocket, WebSocketDisconnect
from pydantic import BaseModel, ValidationError

from app.config import settings, WHISPER_MODELS
from app.services.transcription import StreamingTranscriber, SpeakerSide
from app.services.model_manager import model_manager
from app.services.transcript_storage import transcript_storage

logger = logging.getLogger(__name__)


class InitMessage(BaseModel):
    """Initial WebSocket message for session setup."""
    type: str  # Must be "init"
    session_id: str
    secret_key: str
    model: Optional[str] = None
    language: Optional[str] = None
    enable_conversation_detection: bool = True

    # Chunking / buffer settings
    min_chunk_duration: float = 3.0       # seconds – min audio before transcribing
    max_buffer_duration: float = 30.0     # seconds – force transcribe at this length

    # Silence / turn-detection settings
    silence_threshold: float = 0.01       # RMS energy below this = silence
    min_silence_duration: float = 1.5     # seconds of silence to end a turn
    min_speech_duration: float = 0.3      # seconds – ignore speech shorter than this

    # VAD (Voice Activity Detection) settings
    vad_threshold: float = 0.3            # sensitivity (lower = more sensitive)
    vad_min_silence_ms: int = 500         # ms of silence for VAD to split
    vad_speech_pad_ms: int = 300          # ms padding around detected speech
    vad_min_speech_ms: int = 100          # ms – ignore speech segments shorter than this

    # Noise settings
    echo_cancellation: bool = True
    noise_suppression: bool = True


@dataclass
class WebSocketSession:
    """Active WebSocket session state."""
    session_id: str
    model: str
    language: Optional[str]
    transcriber: StreamingTranscriber
    websocket: WebSocket
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    last_activity: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "session_id": self.session_id,
            "model": self.model,
            "language": self.language,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "last_activity": self.last_activity.isoformat(),
            "stats": self.transcriber.get_session_stats(),
        }


class TranscriptionWebSocketHandler:
    """
    Handles WebSocket connections for live transcription with conversation support.

    Protocol:
    1. Client sends JSON init message with session credentials
    2. Server validates and responds with status
    3. Client streams raw PCM16 audio bytes (16kHz mono)
    4. Server sends JSON transcription results with conversation turns

    Message Types from Server:
    - init_success: Session initialized
    - status: Status update
    - transcript: New transcription with text and segments
    - turn_completed: A conversation turn was completed
    - conversation: Full conversation history
    - stats: Session statistics
    - error: Error message
    - pong: Keepalive response

    Control Messages from Client:
    - stop: Stop transcription and finalize
    - reset: Reset transcription state
    - ping: Keepalive
    - set_speaker: Change current speaker (local/remote)
    - get_conversation: Request full conversation
    - get_stats: Request session stats
    """

    def __init__(self):
        self.active_sessions: Dict[str, WebSocketSession] = {}

    def get_session(self, session_id: str) -> Optional[WebSocketSession]:
        """Get an active session by ID."""
        return self.active_sessions.get(session_id)

    def get_all_sessions(self) -> Dict[str, Dict[str, Any]]:
        """Get all active sessions."""
        return {
            sid: session.to_dict()
            for sid, session in self.active_sessions.items()
        }

    async def handle_connection(self, websocket: WebSocket) -> None:
        """Main WebSocket connection handler."""
        await websocket.accept()
        session: Optional[WebSocketSession] = None

        try:
            # Wait for init message
            session = await self._handle_init(websocket)
            if session is None:
                return

            # Send ready status
            await self._send_status(websocket, "ready", "Transcription session ready")

            # Main message loop
            await self._handle_audio_stream(websocket, session)

        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected: {session.session_id if session else 'unknown'}")

        except Exception as e:
            logger.error(f"WebSocket error: {e}", exc_info=True)
            await self._send_error(websocket, str(e))

        finally:
            if session:
                await self._cleanup_session(session)

    async def _handle_init(self, websocket: WebSocket) -> Optional[WebSocketSession]:
        """Handle the initial handshake message."""
        try:
            # Wait for init message with timeout
            raw_message = await asyncio.wait_for(
                websocket.receive_text(),
                timeout=30.0
            )

            data = json.loads(raw_message)
            init_msg = InitMessage(**data)

            # Validate message type
            if init_msg.type != "init":
                await self._send_error(websocket, "First message must be init type")
                await websocket.close(code=4001)
                return None

            # Validate session secret
            if init_msg.secret_key != settings.session_secret_key:
                await self._send_error(websocket, "Invalid session secret key")
                await websocket.close(code=4003)
                return None

            # Validate model
            model_name = init_msg.model or model_manager.get_default_model()
            if model_name not in WHISPER_MODELS:
                await self._send_error(websocket, f"Unknown model: {model_name}")
                await websocket.close(code=4004)
                return None

            # Check if model is downloaded
            if not model_manager.is_model_downloaded(model_name):
                await self._send_error(
                    websocket,
                    f"Model {model_name} is not downloaded. Please download it first."
                )
                await websocket.close(code=4005)
                return None

            # Create transcriber with all session settings
            transcriber = StreamingTranscriber(
                model_name=model_name,
                language=init_msg.language,
                enable_conversation_detection=init_msg.enable_conversation_detection,
                min_chunk_duration=init_msg.min_chunk_duration,
                max_buffer_duration=init_msg.max_buffer_duration,
                silence_threshold=init_msg.silence_threshold,
                min_silence_duration=init_msg.min_silence_duration,
                min_speech_duration=init_msg.min_speech_duration,
                vad_threshold=init_msg.vad_threshold,
                vad_min_silence_ms=init_msg.vad_min_silence_ms,
                vad_speech_pad_ms=init_msg.vad_speech_pad_ms,
                vad_min_speech_ms=init_msg.vad_min_speech_ms,
            )

            session = WebSocketSession(
                session_id=init_msg.session_id,
                model=model_name,
                language=init_msg.language,
                transcriber=transcriber,
                websocket=websocket,
            )

            self.active_sessions[init_msg.session_id] = session
            logger.info(
                f"Session initialized: {init_msg.session_id}, "
                f"model={model_name}, language={init_msg.language}, "
                f"conversation_detection={init_msg.enable_conversation_detection}"
            )

            # Send init success with all active settings
            await websocket.send_json({
                "type": "init_success",
                "session_id": init_msg.session_id,
                "model": model_name,
                "language": init_msg.language,
                "enable_conversation_detection": init_msg.enable_conversation_detection,
                "settings": {
                    "min_chunk_duration": init_msg.min_chunk_duration,
                    "max_buffer_duration": init_msg.max_buffer_duration,
                    "silence_threshold": init_msg.silence_threshold,
                    "min_silence_duration": init_msg.min_silence_duration,
                    "min_speech_duration": init_msg.min_speech_duration,
                    "vad_threshold": init_msg.vad_threshold,
                    "vad_min_silence_ms": init_msg.vad_min_silence_ms,
                    "vad_speech_pad_ms": init_msg.vad_speech_pad_ms,
                    "vad_min_speech_ms": init_msg.vad_min_speech_ms,
                    "echo_cancellation": init_msg.echo_cancellation,
                    "noise_suppression": init_msg.noise_suppression,
                },
            })

            return session

        except asyncio.TimeoutError:
            await self._send_error(websocket, "Init timeout - no init message received")
            await websocket.close(code=4002)
            return None

        except ValidationError as e:
            await self._send_error(websocket, f"Invalid init message: {e}")
            await websocket.close(code=4001)
            return None

        except json.JSONDecodeError:
            await self._send_error(websocket, "Invalid JSON in init message")
            await websocket.close(code=4001)
            return None

    async def _handle_audio_stream(
        self,
        websocket: WebSocket,
        session: WebSocketSession
    ) -> None:
        """Handle incoming audio stream with conversation tracking."""
        while session.is_active:
            try:
                message = await websocket.receive()

                if message["type"] == "websocket.disconnect":
                    break

                session.last_activity = datetime.utcnow()

                if "bytes" in message:
                    # Process audio bytes
                    audio_bytes = message["bytes"]
                    result = await asyncio.get_event_loop().run_in_executor(
                        None,
                        session.transcriber.add_audio,
                        audio_bytes
                    )

                    # Send transcript if we got one
                    if result.get("transcript"):
                        await websocket.send_json({
                            "type": "transcript",
                            **result["transcript"],
                        })

                    # Send turn completed notification
                    if result.get("turn_completed"):
                        await websocket.send_json({
                            "type": "turn_completed",
                            "turn": result["turn_completed"],
                        })

                elif "text" in message:
                    # Handle control messages
                    await self._handle_control_message(
                        websocket,
                        session,
                        message["text"]
                    )

            except WebSocketDisconnect:
                raise

            except Exception as e:
                logger.error(f"Error processing message: {e}")
                await self._send_error(websocket, f"Processing error: {e}")

    async def _handle_control_message(
        self,
        websocket: WebSocket,
        session: WebSocketSession,
        message: str
    ) -> None:
        """Handle text control messages."""
        try:
            data = json.loads(message)
            msg_type = data.get("type")

            if msg_type == "stop":
                # Finalize transcription
                result = await asyncio.get_event_loop().run_in_executor(
                    None,
                    session.transcriber.finalize
                )

                # Send final transcript
                if result.get("transcript"):
                    await websocket.send_json({
                        "type": "transcript",
                        **result["transcript"],
                    })

                # Send completed turn
                if result.get("turn_completed"):
                    await websocket.send_json({
                        "type": "turn_completed",
                        "turn": result["turn_completed"],
                    })

                # Send full conversation
                await websocket.send_json({
                    "type": "conversation",
                    "turns": result["conversation"],
                    "stats": result["stats"],
                })

                await self._send_status(websocket, "stopped", "Transcription stopped")
                session.is_active = False

            elif msg_type == "reset":
                # Reset transcriber
                session.transcriber.reset()
                await self._send_status(websocket, "reset", "Transcription reset")

            elif msg_type == "ping":
                await websocket.send_json({"type": "pong"})

            elif msg_type == "set_speaker":
                # Change current speaker
                speaker_str = data.get("speaker", "local")
                try:
                    speaker = SpeakerSide(speaker_str)
                    completed_turn = session.transcriber.set_speaker(speaker)

                    if completed_turn:
                        await websocket.send_json({
                            "type": "turn_completed",
                            "turn": completed_turn.to_dict(),
                        })

                    await self._send_status(
                        websocket,
                        "speaker_changed",
                        f"Speaker changed to {speaker.value}"
                    )
                except ValueError:
                    await self._send_error(websocket, f"Invalid speaker: {speaker_str}")

            elif msg_type == "get_conversation":
                # Return full conversation
                conversation = session.transcriber.get_conversation()
                await websocket.send_json({
                    "type": "conversation",
                    "turns": conversation,
                })

            elif msg_type == "get_stats":
                # Return session stats
                stats = session.transcriber.get_session_stats()
                await websocket.send_json({
                    "type": "stats",
                    **stats,
                })

            elif msg_type == "get_current_turn":
                # Return current incomplete turn
                current_turn = session.transcriber.get_current_turn()
                await websocket.send_json({
                    "type": "current_turn",
                    "turn": current_turn,
                })

        except json.JSONDecodeError:
            logger.warning(f"Invalid control message: {message}")

    async def _send_status(
        self,
        websocket: WebSocket,
        status: str,
        message: str
    ) -> None:
        """Send a status message."""
        await websocket.send_json({
            "type": "status",
            "status": status,
            "message": message,
        })

    async def _send_error(self, websocket: WebSocket, error: str) -> None:
        """Send an error message."""
        try:
            await websocket.send_json({
                "type": "error",
                "error": error,
            })
        except Exception:
            pass  # Connection might be closed

    async def _cleanup_session(self, session: WebSocketSession) -> None:
        """Clean up a session, saving the transcript before removal."""
        session.is_active = False

        # Save transcript before removing session data
        try:
            conversation = session.transcriber.get_conversation()
            stats = session.transcriber.get_session_stats()
            transcript_storage.save(session.session_id, conversation, stats)
        except Exception as e:
            logger.error(f"Failed to save transcript for {session.session_id}: {e}")

        if session.session_id in self.active_sessions:
            del self.active_sessions[session.session_id]
        logger.info(f"Session cleaned up: {session.session_id}")


# Global handler instance
ws_handler = TranscriptionWebSocketHandler()
