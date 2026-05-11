"""
Transcription service for processing audio with faster-whisper.
Supports speaker diarization and conversation detection.
"""
import logging
import numpy as np
from typing import Optional, Iterator, List, Dict, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time

from faster_whisper import WhisperModel

from app.config import settings
from app.services.model_manager import model_manager

logger = logging.getLogger(__name__)


class SpeakerSide(str, Enum):
    """Speaker side in a conversation."""
    LOCAL = "local"      # The user/microphone side
    REMOTE = "remote"    # The other party (if system audio)
    UNKNOWN = "unknown"  # Cannot determine


@dataclass
class TranscriptSegment:
    """A single transcription segment with metadata."""
    id: str
    text: str
    start_time: float
    end_time: float
    speaker: SpeakerSide
    confidence: float
    is_final: bool
    timestamp: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "text": self.text,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "speaker": self.speaker.value,
            "confidence": self.confidence,
            "is_final": self.is_final,
            "timestamp": self.timestamp.isoformat(),
        }


@dataclass
class ConversationTurn:
    """A conversation turn (one speaker's utterance)."""
    id: str
    speaker: SpeakerSide
    segments: List[TranscriptSegment] = field(default_factory=list)
    start_time: float = 0.0
    end_time: float = 0.0
    is_complete: bool = False

    @property
    def text(self) -> str:
        return " ".join(seg.text for seg in self.segments if seg.text)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "speaker": self.speaker.value,
            "text": self.text,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "is_complete": self.is_complete,
            "segments": [seg.to_dict() for seg in self.segments],
        }


@dataclass
class TranscriptionResult:
    """Result of a transcription operation."""
    text: str
    segments: List[Dict[str, Any]]
    language: Optional[str] = None
    language_probability: float = 0.0
    is_final: bool = False
    speaker: SpeakerSide = SpeakerSide.UNKNOWN
    turn_id: Optional[str] = None


class ConversationDetector:
    """
    Detects conversation turns based on audio characteristics and timing.
    Uses silence detection and energy levels to identify speaker changes.
    """

    def __init__(
        self,
        silence_threshold: float = 0.01,
        min_silence_duration: float = 1.5,
        min_speech_duration: float = 0.3,
    ):
        self.silence_threshold = silence_threshold
        self.min_silence_duration = min_silence_duration
        self.min_speech_duration = min_speech_duration

        self._last_speech_time: float = 0.0
        self._silence_start_time: Optional[float] = None
        self._current_speaker: SpeakerSide = SpeakerSide.LOCAL
        self._speech_energy_history: List[float] = []
        self._is_speaking: bool = False

    def process_audio(
        self,
        audio_data: np.ndarray,
        sample_rate: int,
        current_time: float,
    ) -> tuple[bool, bool]:
        """
        Process audio to detect speech/silence and potential turn changes.

        Returns:
            Tuple of (is_speech, turn_ended)
        """
        # Calculate RMS energy
        energy = np.sqrt(np.mean(audio_data ** 2))
        self._speech_energy_history.append(energy)

        # Keep last 100 energy readings for adaptive threshold
        if len(self._speech_energy_history) > 100:
            self._speech_energy_history.pop(0)

        # Adaptive threshold based on recent energy
        if len(self._speech_energy_history) > 10:
            avg_energy = np.mean(self._speech_energy_history)
            threshold = max(self.silence_threshold, avg_energy * 0.3)
        else:
            threshold = self.silence_threshold

        is_speech = energy > threshold
        turn_ended = False

        if is_speech:
            self._is_speaking = True
            self._last_speech_time = current_time
            self._silence_start_time = None
        else:
            if self._is_speaking:
                if self._silence_start_time is None:
                    self._silence_start_time = current_time
                else:
                    silence_duration = current_time - self._silence_start_time
                    if silence_duration >= self.min_silence_duration:
                        # Turn ended due to silence
                        turn_ended = True
                        self._is_speaking = False
                        self._silence_start_time = None

        return is_speech, turn_ended

    def set_speaker(self, speaker: SpeakerSide) -> None:
        """Manually set the current speaker."""
        self._current_speaker = speaker

    def get_current_speaker(self) -> SpeakerSide:
        """Get the current speaker."""
        return self._current_speaker

    def reset(self) -> None:
        """Reset detector state."""
        self._last_speech_time = 0.0
        self._silence_start_time = None
        self._is_speaking = False
        self._speech_energy_history = []


class StreamingTranscriber:
    """
    Handles streaming audio transcription with conversation detection.
    Designed for long-running WebSocket sessions.
    """

    def __init__(
        self,
        model_name: Optional[str] = None,
        language: Optional[str] = None,
        min_chunk_duration: float = 3.0,
        max_buffer_duration: float = 30.0,
        enable_conversation_detection: bool = True,
        # Silence / turn-detection settings
        silence_threshold: float = 0.01,
        min_silence_duration: float = 1.5,
        min_speech_duration: float = 0.3,
        # VAD settings
        vad_threshold: float = 0.3,
        vad_min_silence_ms: int = 500,
        vad_speech_pad_ms: int = 300,
        vad_min_speech_ms: int = 100,
    ):
        self.model_name = model_name or model_manager.get_default_model()
        self.language = language
        self.min_chunk_duration = min_chunk_duration
        self.max_buffer_duration = max_buffer_duration
        self.enable_conversation_detection = enable_conversation_detection

        # Store VAD settings for use in _transcribe_buffer
        self.vad_threshold = vad_threshold
        self.vad_min_silence_ms = vad_min_silence_ms
        self.vad_speech_pad_ms = vad_speech_pad_ms
        self.vad_min_speech_ms = vad_min_speech_ms

        self._audio_buffer: List[np.ndarray] = []
        self._buffer_duration: float = 0.0
        self._sample_rate = settings.sample_rate
        self._model: Optional[WhisperModel] = None
        self._transcribed_duration: float = 0.0
        self._segment_counter: int = 0

        # Conversation tracking
        self._conversation_detector = ConversationDetector(
            silence_threshold=silence_threshold,
            min_silence_duration=min_silence_duration,
            min_speech_duration=min_speech_duration,
        )
        self._current_turn: Optional[ConversationTurn] = None
        self._turns: List[ConversationTurn] = []
        self._current_speaker: SpeakerSide = SpeakerSide.LOCAL
        self._turn_counter: int = 0

        # Session tracking
        self._session_start: datetime = datetime.utcnow()
        self._total_audio_processed: float = 0.0

    def _get_model(self) -> Optional[WhisperModel]:
        """Get the model, loading if necessary."""
        if self._model is None:
            self._model = model_manager.get_model(self.model_name)
            if self._model:
                logger.info(f"Loaded model {self.model_name} for streaming")
        return self._model

    def _generate_segment_id(self) -> str:
        """Generate a unique segment ID."""
        self._segment_counter += 1
        return f"seg_{self._segment_counter}_{int(time.time() * 1000)}"

    def _generate_turn_id(self) -> str:
        """Generate a unique turn ID."""
        self._turn_counter += 1
        return f"turn_{self._turn_counter}_{int(time.time() * 1000)}"

    def _start_new_turn(self, start_time: float) -> ConversationTurn:
        """Start a new conversation turn."""
        turn = ConversationTurn(
            id=self._generate_turn_id(),
            speaker=self._current_speaker,
            start_time=start_time,
        )
        return turn

    def _complete_current_turn(self) -> Optional[ConversationTurn]:
        """Complete the current turn and add to history."""
        if self._current_turn and self._current_turn.segments:
            self._current_turn.is_complete = True
            self._turns.append(self._current_turn)
            completed = self._current_turn
            self._current_turn = None
            return completed
        return None

    def set_speaker(self, speaker: SpeakerSide) -> Optional[ConversationTurn]:
        """
        Set the current speaker (for dual-channel or manual switching).
        Returns completed turn if speaker changed.
        """
        completed_turn = None
        if speaker != self._current_speaker:
            # Complete current turn
            completed_turn = self._complete_current_turn()
            self._current_speaker = speaker
            self._conversation_detector.set_speaker(speaker)
        return completed_turn

    def add_audio(
        self,
        audio_bytes: bytes,
        speaker: Optional[SpeakerSide] = None,
    ) -> Dict[str, Any]:
        """
        Add audio data to the buffer and transcribe if ready.

        Args:
            audio_bytes: Raw PCM16 audio bytes (16kHz, mono)
            speaker: Optional speaker identification

        Returns:
            Dict with transcription result and turn info
        """
        # Convert bytes to numpy array (PCM16 -> float32)
        audio_array = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float32) / 32768.0

        current_time = self._transcribed_duration + self._buffer_duration

        # Update speaker if provided
        completed_turn = None
        if speaker and speaker != self._current_speaker:
            completed_turn = self.set_speaker(speaker)

        # Conversation detection
        turn_ended = False
        if self.enable_conversation_detection:
            is_speech, turn_ended = self._conversation_detector.process_audio(
                audio_array,
                self._sample_rate,
                current_time,
            )

        self._audio_buffer.append(audio_array)
        self._buffer_duration += len(audio_array) / self._sample_rate

        # Check if we should transcribe
        should_transcribe = (
            self._buffer_duration >= self.min_chunk_duration or
            self._buffer_duration >= self.max_buffer_duration or
            turn_ended
        )

        result = {
            "transcript": None,
            "turn_completed": completed_turn.to_dict() if completed_turn else None,
            "turn_ended": turn_ended,
        }

        if should_transcribe:
            transcript, completed_turn_from_buffer = self._transcribe_buffer(turn_ended)
            if transcript:
                result["transcript"] = {
                    "text": transcript.text,
                    "segments": transcript.segments,
                    "language": transcript.language,
                    "is_final": transcript.is_final,
                    "speaker": transcript.speaker.value,
                    "turn_id": transcript.turn_id,
                }
            # If a turn was completed inside _transcribe_buffer, report it
            if completed_turn_from_buffer and not result["turn_completed"]:
                result["turn_completed"] = completed_turn_from_buffer.to_dict()

        # If turn ended by silence but _transcribe_buffer didn't complete it
        # (e.g. buffer was all silence / no text), complete the turn now
        if turn_ended and not result.get("turn_completed") and self._current_turn and self._current_turn.segments:
            completed = self._complete_current_turn()
            if completed:
                result["turn_completed"] = completed.to_dict()
                # Also send the final transcript text for this turn
                if not result["transcript"]:
                    result["transcript"] = {
                        "text": completed.text,
                        "segments": [],
                        "language": None,
                        "is_final": True,
                        "speaker": completed.speaker.value,
                        "turn_id": completed.id,
                    }

        return result

    def _transcribe_buffer(self, is_turn_end: bool = False) -> tuple[Optional[TranscriptionResult], Optional[ConversationTurn]]:
        """Transcribe the current buffer.

        Returns:
            Tuple of (TranscriptionResult or None, completed ConversationTurn or None)
        """
        if not self._audio_buffer:
            return None, None

        model = self._get_model()
        if model is None:
            logger.error(f"Model {self.model_name} not available")
            return None, None

        # Concatenate all buffered audio
        audio_data = np.concatenate(self._audio_buffer)
        buffer_duration = self._buffer_duration

        # Clear buffer
        self._audio_buffer = []
        self._buffer_duration = 0.0

        try:
            transcribe_kwargs = {
                "beam_size": settings.beam_size,
                "vad_filter": settings.vad_filter,
                "vad_parameters": {
                    "min_silence_duration_ms": self.vad_min_silence_ms,
                    "speech_pad_ms": self.vad_speech_pad_ms,
                    "threshold": self.vad_threshold,
                    "min_speech_duration_ms": self.vad_min_speech_ms,
                },
            }

            if self.language:
                transcribe_kwargs["language"] = self.language

            segments, info = model.transcribe(audio_data, **transcribe_kwargs)

            segment_list = []
            full_text_parts = []

            for segment in segments:
                # Adjust timestamps
                adjusted_start = self._transcribed_duration + segment.start
                adjusted_end = self._transcribed_duration + segment.end

                text = segment.text.strip()
                if not text:
                    continue

                # Create segment object
                seg = TranscriptSegment(
                    id=self._generate_segment_id(),
                    text=text,
                    start_time=adjusted_start,
                    end_time=adjusted_end,
                    speaker=self._current_speaker,
                    confidence=info.language_probability,
                    is_final=is_turn_end,
                )

                # Add to current turn
                if self._current_turn is None:
                    self._current_turn = self._start_new_turn(adjusted_start)

                self._current_turn.segments.append(seg)
                self._current_turn.end_time = adjusted_end

                segment_list.append(seg.to_dict())
                full_text_parts.append(text)

            self._transcribed_duration += buffer_duration
            self._total_audio_processed += buffer_duration

            if not full_text_parts:
                return None, None

            # If turn ended, complete it
            completed_turn = None
            if is_turn_end:
                completed_turn = self._complete_current_turn()
                accumulated_text = completed_turn.text if completed_turn else " ".join(full_text_parts)
                turn_id = completed_turn.id if completed_turn else None
            else:
                # Send the full accumulated turn text so the client sees everything
                accumulated_text = self._current_turn.text if self._current_turn else " ".join(full_text_parts)
                turn_id = self._current_turn.id if self._current_turn else None

            return TranscriptionResult(
                text=accumulated_text,
                segments=segment_list,
                language=info.language,
                language_probability=info.language_probability,
                is_final=is_turn_end,
                speaker=self._current_speaker,
                turn_id=turn_id,
            ), completed_turn

        except Exception as e:
            logger.error(f"Buffer transcription error: {e}")
            return None, None

    def finalize(self) -> Dict[str, Any]:
        """Finalize transcription, processing any remaining buffer."""
        result = {
            "transcript": None,
            "turn_completed": None,
            "conversation": self.get_conversation(),
            "stats": self.get_session_stats(),
        }

        if self._buffer_duration > 0:
            transcript, _ = self._transcribe_buffer(is_turn_end=True)
            if transcript:
                result["transcript"] = {
                    "text": transcript.text,
                    "segments": transcript.segments,
                    "language": transcript.language,
                    "is_final": True,
                    "speaker": transcript.speaker.value,
                }

        # Complete any remaining turn
        completed = self._complete_current_turn()
        if completed:
            result["turn_completed"] = completed.to_dict()

        result["conversation"] = self.get_conversation()
        return result

    def get_conversation(self) -> List[Dict[str, Any]]:
        """Get the full conversation as a list of turns."""
        turns = [turn.to_dict() for turn in self._turns]
        if self._current_turn and self._current_turn.segments:
            turns.append(self._current_turn.to_dict())
        return turns

    def get_current_turn(self) -> Optional[Dict[str, Any]]:
        """Get the current (incomplete) turn."""
        if self._current_turn and self._current_turn.segments:
            return self._current_turn.to_dict()
        return None

    def get_full_transcript(self) -> str:
        """Get the full transcript as plain text with speaker labels."""
        parts = []
        for turn in self._turns:
            speaker_label = "You" if turn.speaker == SpeakerSide.LOCAL else "Other"
            parts.append(f"{speaker_label}: {turn.text}")

        if self._current_turn and self._current_turn.segments:
            speaker_label = "You" if self._current_turn.speaker == SpeakerSide.LOCAL else "Other"
            parts.append(f"{speaker_label}: {self._current_turn.text}")

        return "\n".join(parts)

    def get_session_stats(self) -> Dict[str, Any]:
        """Get session statistics."""
        return {
            "session_start": self._session_start.isoformat(),
            "total_duration_seconds": round(self._total_audio_processed, 2),
            "total_turns": len(self._turns) + (1 if self._current_turn else 0),
            "total_segments": self._segment_counter,
            "model": self.model_name,
            "language": self.language,
        }

    def reset(self) -> None:
        """Reset the transcriber state."""
        self._audio_buffer = []
        self._buffer_duration = 0.0
        self._transcribed_duration = 0.0
        self._segment_counter = 0
        self._turn_counter = 0
        self._current_turn = None
        self._turns = []
        self._session_start = datetime.utcnow()
        self._total_audio_processed = 0.0
        self._conversation_detector.reset()


class TranscriptionService:
    """Service for batch transcription of audio files."""

    def __init__(
        self,
        model_name: Optional[str] = None,
        language: Optional[str] = None,
    ):
        self.model_name = model_name or model_manager.get_default_model()
        self.language = language or settings.default_language
        self._model: Optional[WhisperModel] = None

    def _get_model(self) -> Optional[WhisperModel]:
        if self._model is None:
            self._model = model_manager.get_model(self.model_name)
        return self._model

    def transcribe_audio(
        self,
        audio_data: np.ndarray,
        **kwargs
    ) -> Optional[TranscriptionResult]:
        """Transcribe audio data."""
        model = self._get_model()
        if model is None:
            logger.error(f"Model {self.model_name} not available")
            return None

        try:
            transcribe_kwargs = {
                "beam_size": settings.beam_size,
                "vad_filter": settings.vad_filter,
            }

            if self.language:
                transcribe_kwargs["language"] = self.language

            transcribe_kwargs.update(kwargs)

            segments, info = model.transcribe(audio_data, **transcribe_kwargs)

            segment_list = []
            full_text_parts = []

            for segment in segments:
                segment_dict = {
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text.strip(),
                }
                segment_list.append(segment_dict)
                full_text_parts.append(segment.text.strip())

            return TranscriptionResult(
                text=" ".join(full_text_parts),
                segments=segment_list,
                language=info.language,
                language_probability=info.language_probability,
                is_final=True,
            )

        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return None
