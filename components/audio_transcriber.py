from __future__ import annotations
from pathlib import Path
import shutil
import subprocess

from faster_whisper import WhisperModel

from utils.helpers import clean_text


def extract_audio(video_path: Path, output_dir: Path) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)
    audio_path = output_dir / f"{video_path.stem}_audio.wav"
    command = [
        "ffmpeg", "-y", "-i", str(video_path),
        "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le",
        str(audio_path),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        message = result.stderr[-800:].strip() or "FFmpeg could not extract audio."
        raise RuntimeError(message)
    if not audio_path.exists() or audio_path.stat().st_size < 44:
        raise RuntimeError("No usable audio track was found in the video.")
    return str(audio_path)


class WhisperTranscriber:
    def __init__(self, model_size: str = "base", device: str = "cpu", compute_type: str = "int8"):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self._model = None

    def transcribe(self, audio_path: str) -> list[dict]:
        if shutil.which("ffmpeg") is None:
            raise RuntimeError("FFmpeg is required but was not found in PATH.")
        if self._model is None:
            self._model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)
        segments, info = self._model.transcribe(audio_path, beam_size=5, vad_filter=True)
        output = []
        for segment in segments:
            text = clean_text(segment.text)
            if text:
                output.append({
                    "start": float(segment.start),
                    "end": float(segment.end),
                    "text": text,
                    "language": getattr(info, "language", None),
                })
        if not output:
            raise RuntimeError("Whisper did not detect any speech in the audio.")
        return output
