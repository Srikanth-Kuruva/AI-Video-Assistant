from pathlib import Path
from urllib.parse import parse_qs, urlparse
import re

SUPPORTED_EXTENSIONS = {".mp4", ".mov", ".mkv"}
MAX_UPLOAD_BYTES = 2 * 1024 * 1024 * 1024


def extract_youtube_id(url: str) -> str | None:
    if not url:
        return None
    value = url.strip()
    parsed = urlparse(value if "://" in value else "https://" + value)
    host = (parsed.hostname or "").lower().replace("www.", "")
    if host == "youtu.be":
        candidate = parsed.path.lstrip("/").split("/")[0]
    elif host in {"youtube.com", "m.youtube.com", "music.youtube.com"}:
        if parsed.path == "/watch":
            candidate = parse_qs(parsed.query).get("v", [""])[0]
        else:
            parts = parsed.path.strip("/").split("/")
            candidate = parts[1] if len(parts) >= 2 and parts[0] in {"embed", "shorts", "live"} else ""
    else:
        return None
    return candidate if re.fullmatch(r"[A-Za-z0-9_-]{11}", candidate) else None


def validate_video_file(filename: str, size: int) -> tuple[bool, str]:
    extension = Path(filename).suffix.lower()
    if extension not in SUPPORTED_EXTENSIONS:
        return False, f"Unsupported format. Choose MP4, MOV, or MKV."
    if size <= 0:
        return False, "The uploaded file is empty."
    if size > MAX_UPLOAD_BYTES:
        return False, "The file exceeds the 2 GB upload limit."
    return True, ""
