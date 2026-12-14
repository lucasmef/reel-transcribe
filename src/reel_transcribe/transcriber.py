from __future__ import annotations

import re
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from .errors import TranscriptionError

Progress = Callable[[str], None]
TranscribeFunction = Callable[..., dict[str, Any]]

DEFAULT_MODEL = "mlx-community/whisper-large-v3-turbo"
NO_SPEECH_TEXT = "[Nenhuma fala reconhecivel.]"
PARAGRAPH_PAUSE_SECONDS = 1.5
SAMPLE_RATE = 16000

_SENTENCE_END = re.compile(r"(?<=[.!?…])\s")


@dataclass(frozen=True)
class Transcription:
    detected_language: str
    first_sentence: str
    text: str

    @property
    def is_portuguese(self) -> bool:
        return self.detected_language.lower() in {"pt", "portuguese", "portugues"}


class LocalWhisperTranscriber:
    """Transcreve no proprio Mac com Whisper via MLX, sem enviar o audio."""

    def __init__(
        self,
        *,
        language: str | None = None,
        transcribe_function: TranscribeFunction | None = None,
    ) -> None:
        self._language = language or None
        self._transcribe_function = transcribe_function

    def transcribe(
        self,
        audio_path: Path,
        model: str,
        progress: Progress | None = None,
    ) -> Transcription:
        samples = _load_wav(audio_path)
        if progress:
            progress(f"Transcrevendo localmente com {model}...")

        transcribe = self._transcribe_function or _mlx_transcribe()
        try:
            result = transcribe(
                samples,
                path_or_hf_repo=model,
                language=self._language,
                condition_on_previous_text=False,
                verbose=None,
            )
        except TranscriptionError:
            raise
        except Exception as exc:
            raise TranscriptionError(f"A transcricao local falhou: {exc}") from exc

        text = _paragraphs(result.get("segments") or [], result.get("text", ""))
        language = str(result.get("language") or self._language or "")
        if not text:
            return Transcription(language, "", NO_SPEECH_TEXT)
        return Transcription(language, _first_sentence(text), text)


def _mlx_transcribe() -> TranscribeFunction:
    try:
        import mlx_whisper
    except ImportError as exc:
        raise TranscriptionError(
            "A transcricao local precisa do pacote mlx-whisper, disponivel apenas "
            "em Macs com Apple Silicon. Reinstale com: pip install -e ."
        ) from exc
    return mlx_whisper.transcribe


def _load_wav(audio_path: Path):
    import numpy as np

    try:
        with wave.open(str(audio_path), "rb") as audio:
            if (
                audio.getnchannels() != 1
                or audio.getsampwidth() != 2
                or audio.getframerate() != SAMPLE_RATE
            ):
                raise TranscriptionError(
                    "O audio extraido precisa ser WAV mono de 16 kHz e 16 bits."
                )
            frames = audio.readframes(audio.getnframes())
    except (wave.Error, EOFError, OSError) as exc:
        raise TranscriptionError(f"Nao foi possivel ler o audio extraido: {exc}") from exc
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def _paragraphs(segments: list[dict[str, Any]], fallback: str) -> str:
    paragraphs: list[list[str]] = []
    previous_end: float | None = None
    for segment in segments:
        text = str(segment.get("text", "")).strip()
        if not text:
            continue
        start = float(segment.get("start", 0.0))
        if (
            not paragraphs
            or previous_end is None
            or start - previous_end >= PARAGRAPH_PAUSE_SECONDS
        ):
            paragraphs.append([])
        paragraphs[-1].append(text)
        previous_end = float(segment.get("end", start))
    if not paragraphs:
        return fallback.strip()
    return "\n\n".join(" ".join(parts) for parts in paragraphs)


def _first_sentence(text: str) -> str:
    first_paragraph = text.split("\n\n", 1)[0]
    return _SENTENCE_END.split(first_paragraph, 1)[0].strip()
