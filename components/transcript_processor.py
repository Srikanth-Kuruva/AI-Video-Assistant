from langchain_text_splitters import RecursiveCharacterTextSplitter
from utils.helpers import clean_text


def normalize_transcript(transcript: dict) -> dict:
    normalized_segments = []
    for segment in transcript["segments"]:
        text = clean_text(str(segment.get("text", "")))
        if not text:
            continue
        normalized_segments.append({
            "start": float(segment.get("start", 0)),
            "end": float(segment.get("end", segment.get("start", 0))),
            "text": text,
            "source": transcript["source"],
            "language": segment.get("language"),
        })
    if not normalized_segments:
        raise ValueError("The transcript is empty.")
    return {
        "video_id": transcript["video_id"],
        "segments": normalized_segments,
        "source": transcript["source"],
    }


def chunk_transcript(transcript: dict, chunk_size: int = 1200, chunk_overlap: int = 150) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = []
    cursor = 0
    for segment in transcript["segments"]:
        segment_text = clean_text(segment["text"])
        if not segment_text:
            continue
        segment_chunks = splitter.split_text(segment_text)
        for piece in segment_chunks:
            chunks.append({
                "text": piece,
                "start": segment["start"],
                "end": segment["end"],
                "video_id": transcript["video_id"],
                "source": transcript["source"],
                "language": segment.get("language"),
            })
        cursor += 1
    return chunks
