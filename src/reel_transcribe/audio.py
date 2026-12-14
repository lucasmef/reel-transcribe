from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from .errors import AudioExtractionError


def find_ffmpeg() -> str | None:
    """Usa o ffmpeg do PATH ou, na falta dele, o binario do imageio-ffmpeg."""
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


class FfmpegAudioExtractor:
    def extract(self, video_path: Path, work_dir: Path) -> Path:
        ffmpeg = find_ffmpeg()
        if ffmpeg is None:
            raise AudioExtractionError(
                "O ffmpeg e necessario para extrair o audio antes da transcricao."
            )

        audio_path = work_dir / "reel-audio.wav"
        command = [
            ffmpeg,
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
            str(audio_path),
        ]

        try:
            completed = subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=False,
                timeout=600,
            )
        except subprocess.TimeoutExpired as exc:
            raise AudioExtractionError("O ffmpeg excedeu o tempo limite de 10 minutos.") from exc
        except OSError as exc:
            raise AudioExtractionError(f"Falha ao executar o ffmpeg: {exc}") from exc

        if completed.returncode != 0 or not audio_path.is_file():
            detail = completed.stderr.strip()
            if _has_no_audio_stream(detail):
                raise AudioExtractionError(
                    "O video baixado nao tem faixa de audio. Sem login, o Instagram "
                    "as vezes entrega o video sem som; tente de novo com "
                    "--cookies-from-browser."
                )
            message = "O ffmpeg nao conseguiu extrair o audio do Reel."
            if detail:
                message = f"{message} {detail}"
            raise AudioExtractionError(message)

        if audio_path.stat().st_size == 0:
            raise AudioExtractionError("O ffmpeg produziu um arquivo de audio vazio.")

        return audio_path


def _has_no_audio_stream(detail: str) -> bool:
    lowered = detail.lower()
    return (
        "does not contain any stream" in lowered
        or "matches no streams" in lowered
        or "output file is empty" in lowered
    )
