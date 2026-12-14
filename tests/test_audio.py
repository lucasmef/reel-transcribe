from pathlib import Path
from types import SimpleNamespace
import subprocess

import pytest

from reel_transcribe.audio import FfmpegAudioExtractor
from reel_transcribe.errors import AudioExtractionError


def test_extracts_mono_16khz_wav(monkeypatch, tmp_path: Path):
    video_path = tmp_path / "reel.mp4"
    video_path.write_bytes(b"video")
    captured = {}

    monkeypatch.setattr("reel_transcribe.audio.find_ffmpeg", lambda: "C:/ffmpeg.exe")

    def fake_run(command, **kwargs):
        captured["command"] = command
        captured["kwargs"] = kwargs
        Path(command[-1]).write_bytes(b"audio")
        return SimpleNamespace(returncode=0, stderr="")

    monkeypatch.setattr("reel_transcribe.audio.subprocess.run", fake_run)

    result = FfmpegAudioExtractor().extract(video_path, tmp_path)

    assert result == tmp_path / "reel-audio.wav"
    assert captured["command"] == [
        "C:/ffmpeg.exe",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-protocol_whitelist",
        "file,pipe",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        "-f",
        "wav",
        str(result),
    ]
    assert captured["kwargs"]["capture_output"] is True
    assert captured["kwargs"]["timeout"] == 600


def test_reports_ffmpeg_timeout(monkeypatch, tmp_path):
    monkeypatch.setattr("reel_transcribe.audio.find_ffmpeg", lambda: "/usr/bin/ffmpeg")
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], 600)
    monkeypatch.setattr("reel_transcribe.audio.subprocess.run", timeout)
    with pytest.raises(AudioExtractionError, match="tempo limite"):
        FfmpegAudioExtractor().extract(tmp_path / "reel.mp4", tmp_path)


def test_requires_ffmpeg(monkeypatch, tmp_path: Path):
    monkeypatch.setattr("reel_transcribe.audio.find_ffmpeg", lambda: None)

    with pytest.raises(AudioExtractionError, match="ffmpeg"):
        FfmpegAudioExtractor().extract(tmp_path / "reel.mp4", tmp_path)


def test_reports_ffmpeg_failure(monkeypatch, tmp_path: Path):
    monkeypatch.setattr("reel_transcribe.audio.find_ffmpeg", lambda: "C:/ffmpeg.exe")
    monkeypatch.setattr(
        "reel_transcribe.audio.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=1,
            stderr="arquivo sem faixa de audio",
        ),
    )

    with pytest.raises(AudioExtractionError, match="sem faixa de audio"):
        FfmpegAudioExtractor().extract(tmp_path / "reel.mp4", tmp_path)


def test_find_ffmpeg_prefers_path(monkeypatch):
    from reel_transcribe import audio

    monkeypatch.setattr(audio.shutil, "which", lambda _: "/usr/bin/ffmpeg")
    assert audio.find_ffmpeg() == "/usr/bin/ffmpeg"


def test_find_ffmpeg_falls_back_to_bundled_binary(monkeypatch):
    import sys
    from types import SimpleNamespace as NS

    from reel_transcribe import audio

    monkeypatch.setattr(audio.shutil, "which", lambda _: None)
    monkeypatch.setitem(sys.modules, "imageio_ffmpeg", NS(get_ffmpeg_exe=lambda: "/bundled/ffmpeg"))
    assert audio.find_ffmpeg() == "/bundled/ffmpeg"


def test_explains_video_without_audio(monkeypatch, tmp_path: Path):
    monkeypatch.setattr("reel_transcribe.audio.find_ffmpeg", lambda: "/usr/bin/ffmpeg")
    monkeypatch.setattr(
        "reel_transcribe.audio.subprocess.run",
        lambda *args, **kwargs: SimpleNamespace(
            returncode=1,
            stderr="[out#0/wav] Output file does not contain any stream",
        ),
    )

    with pytest.raises(AudioExtractionError, match="cookies-from-browser"):
        FfmpegAudioExtractor().extract(tmp_path / "reel.mp4", tmp_path)
