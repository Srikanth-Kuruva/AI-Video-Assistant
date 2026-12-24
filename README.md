# Local Video AI

A small Streamlit app that lets you chat with YouTube videos or local video files. It builds a timestamped transcript, stores it in a local ChromaDB index, and uses Ollama to answer questions or generate summaries.

Everything runs on your machine. Transcripts and video data are saved locally under `data/`.

## Features

- Paste a YouTube URL or upload an MP4, MOV, or MKV file
- Use an existing YouTube transcript when one is available
- Fall back to Faster Whisper for videos without an accessible transcript
- Ask questions and get answers with timestamp references
- Generate a summary of the current video
- Reuse previously processed videos

## Before you start

You will need:

- Python 3.10 or newer
- [FFmpeg](https://ffmpeg.org/download.html) available on your `PATH`
- [Ollama](https://ollama.com/) running locally

The app uses `llama3.2:3b` for answers and `nomic-embed-text` for search. Download them once with:

```powershell
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

## Running it

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Streamlit will print a local URL, usually `http://localhost:8501`.

## How it works

For YouTube videos, the app first checks for a published transcript. If none is available, it downloads the audio where permitted and transcribes it locally. For uploaded videos, FFmpeg extracts the audio and Faster Whisper creates the transcript.

The transcript is split into chunks, added to a separate ChromaDB collection for the video, and used to find relevant context during chat.

You can override the default Ollama models with environment variables:

```powershell
$env:OLLAMA_CHAT_MODEL="llama3.2:3b"
$env:OLLAMA_EMBED_MODEL="nomic-embed-text"
```
