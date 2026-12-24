from __future__ import annotations
from typing import Callable
import yt_dlp

from youtube_transcript_api import YouTubeTranscriptApi

from components.audio_transcriber import WhisperTranscriber
from utils.helpers import clean_text


def get_youtube_metadata(video_id: str) -> dict:
    url = f"https://www.youtube.com/watch?v={video_id}"
    options = {"quiet": True, "no_warnings": True, "skip_download": True}
    with yt_dlp.YoutubeDL(options) as downloader:
        info = downloader.extract_info(url, download=False)
    return {
        "title": info.get("title") or f"YouTube Video {video_id}",
        "thumbnail": info.get("thumbnail") or f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg",
        "duration": info.get("duration"),
    }


def get_youtube_transcript(video_id: str) -> list[dict] | None:
    try:
        api = YouTubeTranscriptApi()
        transcript = api.fetch(video_id)
        segments = [
            {
                "start": float(item.start),
                "end": float(item.start + item.duration),
                "text": clean_text(item.text),
                "language": getattr(item, "language_code", None),
            }
            for item in transcript
            if clean_text(item.text)
        ]
        return segments or None
    except Exception:
        return None


def download_youtube_audio(video_id: str, output_dir) -> str:
    output_template = str(output_dir / f"{video_id}.%(ext)s")
    options = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "wav",
            "preferredquality": "192",
        }],
    }
    with yt_dlp.YoutubeDL(options) as downloader:
        downloader.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=True)
    wav_path = output_dir / f"{video_id}.wav"
    if not wav_path.exists():
        raise RuntimeError("YouTube audio could not be extracted.")
    return str(wav_path)


def process_youtube(video_id: str, output_dir, progress: Callable[[str], None] | None = None) -> dict:
    if progress:
        progress("Checking for an accessible YouTube transcript...")
    segments = get_youtube_transcript(video_id)
    source = "youtube"
    transcript_note = "Transcript retrieved directly from YouTube"
    if segments is None:
        transcript_note = "No accessible transcript found; attempting permitted audio extraction"
        if progress:
            progress(transcript_note)
        audio_path = download_youtube_audio(video_id, output_dir)
        transcriber = WhisperTranscriber()
        segments = transcriber.transcribe(audio_path)
        source = "whisper_youtube"
    return {
        "video_id": video_id,
        "segments": segments,
        "source": source,
        "note": transcript_note,
    }
