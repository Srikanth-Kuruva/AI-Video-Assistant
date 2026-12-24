# Local Video AI

A privacy-focused Streamlit assistant that answers questions and summarizes YouTube or local videos using timestamped transcripts, Ollama embeddings and generation, and ChromaDB.

## Requirements

- Windows or Linux
- Python 3.10+
- FFmpeg in `PATH`
- Ollama running locally
- Internet access for YouTube transcript/metadata retrieval

## Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Start the app:

```powershell
streamlit run app.py
```

Open the URL printed by Streamlit, normally `http://localhost:8501`.

## Processing behavior

- YouTube URLs are checked for accessible transcripts first.
- If no transcript is available, the app attempts permitted audio download and faster-whisper transcription.
- Local MP4, MOV, and MKV files are extracted with FFmpeg and transcribed with faster-whisper.
- Each processed video receives an isolated persistent ChromaDB collection.
- Video transcripts are reused when processed again.

## Configuration

The default models are `llama3.2:3b` and `nomic-embed-text`. Change `CHAT_MODEL` and `EMBED_MODEL` near the top of `app.py` if needed.
