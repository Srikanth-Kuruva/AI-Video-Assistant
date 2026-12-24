from pathlib import Path
from typing import Callable
from components.audio_transcriber import extract_audio, WhisperTranscriber
from utils.validators import validate_video_file


def process_local_video(video_id: str, input_path: str, output_dir: str | Path,
                        progress: Callable[[str], None] | None = None) -> dict:
    path = Path(input_path)
    valid, error = validate_video_file(path.name, path.stat().st_size)
    if not valid:
        raise ValueError(error)
    if progress:
        progress("Extracting audio with FFmpeg...")
    audio_path = extract_audio(path, Path(output_dir))
    if progress:
        progress("Transcribing locally with Whisper...")
    segments = WhisperTranscriber().transcribe(audio_path)
    return {
        "video_id": video_id,
        "segments": segments,
        "source": "whisper_local",
        "note": "Transcribed locally from the uploaded video",
    }
