import wave
from pathlib import Path

import pytest

from reel_transcribe.errors import TranscriptionError
from reel_transcribe.transcriber import NO_SPEECH_TEXT, LocalWhisperTranscriber


def write_wav(path: Path, *, rate: int = 16000, channels: int = 1) -> Path:
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(channels)
        audio.setsampwidth(2)
        audio.setframerate(rate)
        audio.writeframes(b"\x00\x10" * rate)
    return path


def test_transcribes_with_segments_as_paragraphs(tmp_path: Path):
    captured = {}

    def fake_transcribe(samples, **kwargs):
        captured["samples"] = samples
        captured.update(kwargs)
        return {
            "language": "pt",
            "text": "ignorado",
            "segments": [
                {"start": 0.0, "end": 2.0, "text": " Vestido chocolate, acessorios dourados."},
                {"start": 2.2, "end": 4.0, "text": " Vestido marsala, acessorios nude."},
                {"start": 6.0, "end": 8.0, "text": " E ai, gostou?"},
            ],
        }

    result = LocalWhisperTranscriber(transcribe_function=fake_transcribe).transcribe(
        write_wav(tmp_path / "reel-audio.wav"), "modelo-local"
    )

    assert result.detected_language == "pt"
    assert result.is_portuguese
    assert result.first_sentence == "Vestido chocolate, acessorios dourados."
    assert result.text == (
        "Vestido chocolate, acessorios dourados. Vestido marsala, acessorios nude."
        "\n\nE ai, gostou?"
    )
    assert captured["path_or_hf_repo"] == "modelo-local"
    assert captured["language"] is None
    assert captured["condition_on_previous_text"] is False
    assert len(captured["samples"]) == 16000
    assert captured["samples"].dtype.name == "float32"


def test_forced_language_is_passed_and_foreign_language_reported(tmp_path: Path):
    captured = {}

    def fake_transcribe(samples, **kwargs):
        captured.update(kwargs)
        return {"language": "en", "text": " Hello there. How are you?", "segments": []}

    result = LocalWhisperTranscriber(
        language="en", transcribe_function=fake_transcribe
    ).transcribe(write_wav(tmp_path / "a.wav"), "m")

    assert captured["language"] == "en"
    assert not result.is_portuguese
    assert result.text == "Hello there. How are you?"
    assert result.first_sentence == "Hello there."


def test_no_speech_returns_placeholder(tmp_path: Path):
    result = LocalWhisperTranscriber(
        transcribe_function=lambda samples, **_: {"language": "pt", "text": " ", "segments": []}
    ).transcribe(write_wav(tmp_path / "a.wav"), "m")

    assert result.first_sentence == ""
    assert result.text == NO_SPEECH_TEXT


def test_engine_failure_becomes_transcription_error(tmp_path: Path):
    def broken(samples, **_):
        raise RuntimeError("Metal indisponivel")

    with pytest.raises(TranscriptionError, match="Metal indisponivel"):
        LocalWhisperTranscriber(transcribe_function=broken).transcribe(
            write_wav(tmp_path / "a.wav"), "m"
        )


def test_rejects_unexpected_audio_format(tmp_path: Path):
    with pytest.raises(TranscriptionError, match="16 kHz"):
        LocalWhisperTranscriber(transcribe_function=lambda *a, **k: {}).transcribe(
            write_wav(tmp_path / "a.wav", rate=44100), "m"
        )
