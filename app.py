from __future__ import annotations
from pathlib import Path
import uuid
import os
import streamlit as st

from components.youtube_processor import get_youtube_metadata, process_youtube
from components.video_processor import process_local_video
from components.transcript_processor import normalize_transcript, chunk_transcript
from rag.embeddings import OllamaEmbeddings
from rag.vector_store import VideoVectorStore
from rag.qa_chain import OllamaQA
from services.summary_service import SummaryService
from utils.helpers import (
    UPLOAD_DIR, TRANSCRIPT_DIR, VECTOR_DIR,
    save_json, load_json, format_timestamp,
)
from utils.validators import extract_youtube_id, validate_video_file


st.set_page_config(page_title="Local Video AI", page_icon="🎬", layout="wide")

CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2:3b")
EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")


@st.cache_resource
def get_vector_store():
    return VideoVectorStore(VECTOR_DIR, EMBED_MODEL)


@st.cache_resource
def get_qa():
    return OllamaQA(CHAT_MODEL)


def timestamp_reference(source: str, video_id: str, start: float, end: float) -> str:
    label = f"{format_timestamp(start)}-{format_timestamp(end)}"
    if source == "youtube" or source == "whisper_youtube":
        return f"[{label}](https://www.youtube.com/watch?v={video_id}&t={int(start)}s)"
    return f"`{label}`"


def process_and_index(video_id: str, raw_transcript: dict, metadata: dict) -> dict:
    normalized = normalize_transcript(raw_transcript)
    transcript_path = TRANSCRIPT_DIR / f"{video_id}.json"
    save_json(transcript_path, {
        **normalized,
        "metadata": metadata,
    })
    chunks = chunk_transcript(normalized)
    count = get_vector_store().index_chunks(chunks, video_id)
    return {**normalized, "metadata": metadata, "chunk_count": count}


def load_cached_video(video_id: str) -> dict | None:
    data = load_json(TRANSCRIPT_DIR / f"{video_id}.json")
    if data and get_vector_store().exists(video_id):
        data["chunk_count"] = len(data["segments"])
        return data
    return None


with st.sidebar:
    st.title("🎬 Local Video AI")
    st.caption("Ask questions about YouTube and local videos")
    if st.session_state.get("current_video"):
        current = st.session_state.current_video
        st.divider()
        st.markdown(f"**Current video**\n\n{current['metadata'].get('title', current['video_id'])}")
        if st.button("Clear conversation"):
            st.session_state.messages = []
            st.rerun()
        if st.button("Process another video"):
            st.session_state.current_video = None
            st.session_state.messages = []
            st.rerun()
        if st.button("Delete video data", type="secondary"):
            video_id = current["video_id"]
            get_vector_store().delete_video(video_id)
            transcript_path = TRANSCRIPT_DIR / f"{video_id}.json"
            if transcript_path.exists():
                transcript_path.unlink()
            for path in UPLOAD_DIR.glob(f"{video_id}*"):
                path.unlink()
            st.session_state.current_video = None
            st.session_state.messages = []
            st.success("Video data deleted.")
            st.rerun()


if st.session_state.get("current_video") is None:
    st.title("Local Video AI")
    st.write("Transform a video into a searchable, conversational knowledge source.")

    youtube_tab, local_tab = st.tabs(["YouTube URL", "Local video"])
    with youtube_tab:
        url = st.text_input("YouTube URL", placeholder="https://www.youtube.com/watch?v=...")
        if st.button("Process YouTube video", type="primary", use_container_width=True):
            video_id = extract_youtube_id(url)
            if not video_id:
                st.error("Enter a valid YouTube URL.")
            else:
                try:
                    cached = load_cached_video(video_id)
                    if cached:
                        st.session_state.current_video = cached
                        st.session_state.messages = []
                        st.success("Loaded the previously processed video.")
                        st.rerun()
                    metadata = get_youtube_metadata(video_id)
                    status = st.status("Processing YouTube video...", expanded=True)
                    transcript = process_youtube(
                        video_id,
                        UPLOAD_DIR,
                        progress=lambda message: status.write(message),
                    )
                    status.write("Creating transcript chunks...")
                    processed = process_and_index(video_id, transcript, metadata)
                    status.update(label="Video processed successfully", state="complete")
                    st.session_state.current_video = processed
                    st.session_state.messages = []
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))

    with local_tab:
        uploaded = st.file_uploader("Choose a video", type=["mp4", "mov", "mkv"])
        if uploaded:
            valid, error = validate_video_file(uploaded.name, uploaded.size)
            if not valid:
                st.error(error)
            else:
                st.caption(f"{uploaded.name} · {uploaded.size / (1024 * 1024):.1f} MB")
                if st.button("Process local video", type="primary", use_container_width=True):
                    video_id = f"local_{uuid.uuid4().hex[:12]}"
                    input_path = UPLOAD_DIR / f"{video_id}_{uploaded.name}"
                    input_path.write_bytes(uploaded.getvalue())
                    try:
                        status = st.status("Processing local video...", expanded=True)
                        raw = process_local_video(
                            video_id, str(input_path), UPLOAD_DIR,
                            progress=lambda message: status.write(message),
                        )
                        status.write("Creating transcript chunks...")
                        metadata = {
                            "title": uploaded.name,
                            "filename": uploaded.name,
                            "thumbnail": None,
                        }
                        processed = process_and_index(video_id, raw, metadata)
                        status.update(label="Video processed successfully", state="complete")
                        st.session_state.current_video = processed
                        st.session_state.messages = []
                        st.rerun()
                    except Exception as exc:
                        st.error(str(exc))
else:
    current = st.session_state.current_video
    st.title(current["metadata"].get("title", "Video workspace"))
    col1, col2 = st.columns([3, 1])
    with col1:
        st.caption(
            f"Source: {'YouTube' if current['source'].startswith('youtube') else 'Local video'}"
            f" · {current['source']}"
        )
    with col2:
        if st.button("Generate summary", use_container_width=True):
            with st.spinner("Generating summary..."):
                try:
                    summary = SummaryService(get_qa()).summarize(current)
                    st.session_state.summary = summary
                except Exception as exc:
                    st.error(str(exc))

    if st.session_state.get("summary"):
        st.subheader("Summary")
        st.write(st.session_state.summary)

    transcript_tab, chat_tab = st.tabs(["Transcript", "Chat"])
    with transcript_tab:
        for segment in current["segments"]:
            st.markdown(
                f"**{format_timestamp(segment['start'])}**  "
                f"{segment['text']}"
            )

    with chat_tab:
        if "messages" not in st.session_state:
            st.session_state.messages = []
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        question = st.chat_input("Ask about this video...")
        if question:
            st.session_state.messages.append({"role": "user", "content": question})
            with st.chat_message("user"):
                st.markdown(question)
            with st.chat_message("assistant"):
                with st.spinner("Searching the transcript..."):
                    try:
                        retrieved = get_vector_store().retrieve(
                            current["video_id"], question, k=5
                        )
                        if not retrieved:
                            answer = "I could not find relevant information in this video."
                        else:
                            context_lines = []
                            references = []
                            for item in retrieved:
                                metadata = item["metadata"]
                                context_lines.append(
                                    f"[{format_timestamp(metadata['start'])}-{format_timestamp(metadata['end'])}] "
                                    f"{item['text']}"
                                )
                                references.append(
                                    timestamp_reference(
                                        current["source"],
                                        current["video_id"],
                                        metadata["start"],
                                        metadata["end"],
                                    )
                                )
                            history = "\n".join(
                                f"{m['role'].title()}: {m['content']}"
                                for m in st.session_state.messages[-6:-1]
                            )
                            prompt = (
                                "You answer questions strictly using the video transcript context below. "
                                "Do not invent facts or use unrelated general knowledge. "
                                "Give a concise, clear answer. If the context does not support an answer, "
                                "say that it cannot be found in the video. Include relevant timestamp ranges "
                                "in your answer.\n\n"
                                f"Conversation history:\n{history}\n\n"
                                f"Transcript context:\n{chr(10).join(context_lines)}\n\n"
                                f"Question: {question}"
                            )
                            answer = get_qa().generate(prompt)
                            answer += "\n\n**References:** " + ", ".join(dict.fromkeys(references))
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                    except Exception as exc:
                        st.error(str(exc))
