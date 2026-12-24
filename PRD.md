# Product Requirements Document (PRD)
# Local Video AI – YouTube & Local Video Question Answering Assistant

**Version:** 1.0  
**Project Type:** Local AI Application  
**Primary Goal:** Build an AI-powered application that allows users to interact with YouTube videos and local video files through natural language conversations.

---

## 1. Product Overview

Local Video AI is a lightweight, locally running AI application that enables users to ask questions, generate summaries, and retrieve specific information from YouTube videos and locally stored video files.

Instead of watching an entire video to find particular information, users can provide a YouTube URL or upload a local video and interact with its content through a conversational interface.

The application extracts the video's transcript and processes it using a Retrieval-Augmented Generation (RAG) pipeline.

For YouTube videos, the application should first check whether an existing transcript is available. If one exists, it should extract and use that transcript directly without running Whisper. If a transcript is unavailable, the application can attempt audio extraction and use Whisper as a fallback where audio access is permitted.

For local video files, the application extracts audio using FFmpeg and converts it into text using Whisper.

The resulting transcript is divided into smaller chunks, converted into embeddings, and stored in ChromaDB. When users ask questions, relevant chunks are retrieved and passed to a locally running LLM through Ollama to generate context-aware answers.

The application should prioritize simplicity, privacy, local processing, and ease of use.

## 2. Product Objectives

The application should:

- Support YouTube URLs and local video uploads.
- Retrieve existing YouTube transcripts without unnecessary audio transcription.
- Use Whisper only when transcription is required.
- Extract and preserve timestamps from transcripts.
- Generate embeddings and store transcript information locally.
- Support natural-language question answering using RAG.
- Generate concise summaries of video content.
- Provide timestamp references with answers.
- Run LLM inference and embedding generation locally using Ollama.
- Provide a simple Streamlit interface.
- Avoid dependence on paid external LLM APIs.

## 3. Target Users

The application is designed for:

- Students who want to interact with educational videos and lectures.
- Developers learning from programming tutorials.
- Researchers extracting information from recorded content.
- Professionals who need to understand presentations and recorded meetings.
- Anyone who wants to search and understand long videos efficiently.

## 4. Technology Stack

| Component | Technology | Responsibility |
|---|---|---|
| Programming language | Python | Application logic |
| Frontend | Streamlit | User interface |
| LLM orchestration | LangChain | RAG pipeline |
| Local LLM runtime | Ollama | Answer generation |
| Language model | Llama 3.2 3B or suitable alternative | Question answering and summarization |
| Embedding model | nomic-embed-text | Text embeddings |
| Vector database | ChromaDB | Transcript vector storage |
| Speech recognition | Whisper / faster-whisper | Local audio transcription |
| Audio processing | FFmpeg | Audio extraction |
| YouTube transcript | youtube-transcript-api | Transcript retrieval |

All LLM inference and embedding generation must happen locally.

YouTube transcript retrieval may require access to YouTube's transcript services.

---

## 5. Functional Requirements

### 5.1 Home Page and Video Input

The home page should provide two primary methods of adding video content.

**A. YouTube Video Input**

Users should be able to:

- Paste a YouTube video URL.
- Validate the URL.
- Extract the video ID.
- Retrieve available video metadata, such as title and thumbnail.
- Start video processing using a process button.
- See the current processing status.

**B. Local Video Upload**

Users should be able to:

- Upload video files from their computer.
- Initially support MP4, MOV, and MKV formats where compatible.
- Validate file extensions and file sizes.
- Display the uploaded filename and basic information.
- Start video processing.
- See transcription and processing progress.

### 5.2 YouTube Transcript Extraction

This is an important part of the application.

The application must prioritize extracting existing YouTube transcripts instead of transcribing audio unnecessarily.

**Expected workflow:**

1. Receive the YouTube URL.
2. Extract the video ID.
3. Check whether a transcript is available.
4. Retrieve the transcript using `youtube-transcript-api`.
5. Preserve transcript text and timestamps.
6. Identify whether the transcript is manually created or automatically generated, when this information is available.
7. Pass the transcript to the common transcript-processing pipeline.

**Fallback mechanism:**

If a transcript is unavailable:

1. Inform the user that no accessible transcript was found.
2. Attempt audio extraction only if the video can be accessed through a permitted method.
3. Use Whisper or faster-whisper to transcribe the extracted audio.
4. Preserve timestamps in the generated transcript.
5. Continue with the common processing pipeline.

If audio extraction is unavailable or fails, display a clear error instead of pretending the video was processed.

The application should handle private videos, restricted videos, disabled transcripts, unavailable captions, and temporary YouTube access failures gracefully.

### 5.3 Local Video Processing

For locally uploaded videos:

1. Validate the uploaded file.
2. Extract its audio using FFmpeg.
3. Convert audio into a suitable format for Whisper.
4. Transcribe the audio using Whisper or faster-whisper.
5. Generate timestamped transcript segments.
6. Pass the transcript to the common transcript-processing pipeline.

The application should support processing longer videos in manageable audio segments when necessary.

### 5.4 Unified Transcript Format

Regardless of whether the transcript comes from YouTube or Whisper, it must be converted into a common internal format.

Each transcript segment should contain:

- Video identifier.
- Transcript text.
- Starting timestamp.
- Ending timestamp.
- Transcript source.
- Language, when available.

Example:

```json
{
  "video_id": "video_001",
  "segments": [
    {
      "start": 0.0,
      "end": 12.5,
      "text": "Welcome to this introduction to machine learning.",
      "source": "youtube"
    },
    {
      "start": 12.5,
      "end": 25.0,
      "text": "Machine learning is a subset of artificial intelligence.",
      "source": "youtube"
    }
  ]
}
```

This unified format ensures that downstream processing does not depend on the transcript source.

### 5.5 Transcript Chunking

After obtaining the transcript:

- Clean unnecessary whitespace and formatting.
- Divide the transcript into smaller chunks using LangChain text splitters.
- Preserve the relationship between chunks and their original timestamps.
- Include video identifiers and relevant metadata.
- Maintain sufficient context between consecutive chunks using overlap.

The chunking implementation should be reusable for both YouTube and local video transcripts.

### 5.6 Embedding Generation and Vector Storage

Use Ollama to generate embeddings through a local embedding model such as `nomic-embed-text`.

Requirements:

- Convert transcript chunks into embeddings.
- Store embeddings in ChromaDB.
- Store original transcript text alongside embeddings.
- Preserve timestamps and video identifiers as metadata.
- Support similarity-based retrieval.
- Persist the vector database locally.
- Avoid unnecessary duplicate embedding generation.

Each processed video should have an identifiable collection or metadata-based isolation so that questions about one video do not retrieve unrelated content from another video.

### 5.7 Retrieval-Augmented Generation (RAG)

Implement a basic RAG workflow using LangChain.

The question-answering process should:

1. Receive a question from the user.
2. Generate an embedding for the question.
3. Retrieve the most relevant transcript chunks from ChromaDB.
4. Construct a prompt containing the retrieved context and user question.
5. Pass the prompt to the locally running LLM through Ollama.
6. Generate a context-aware answer.
7. Return relevant source timestamps with the answer.

**LLM response guidelines:**

The model should:

- Answer using the retrieved transcript context.
- Avoid inventing facts not supported by the transcript.
- Clearly state when the answer cannot be found in the video.
- Give understandable and concise explanations.
- Use relevant timestamps as references.
- Avoid presenting unrelated general knowledge as information from the video.

### 5.8 Conversational Chat Interface

Users should be able to interact with the processed video through a conversational interface.

Required functionality:

- Display user messages and AI responses.
- Maintain conversation history during the active session.
- Support follow-up questions.
- Display loading indicators while generating responses.
- Provide a clear chat option.
- Show relevant timestamps with answers.
- Allow users to process another video.

Example questions:

- What is this video about?
- Summarize the video.
- What are the main concepts discussed?
- Explain the topic discussed in the second section.
- What examples did the speaker provide?
- What did the speaker say about supervised learning?
- At what timestamp was a particular concept discussed?

### 5.9 Video Summarization

Provide a dedicated option to generate a summary of the processed video.

The summary should include:

- General overview.
- Important topics.
- Main discussion points.
- Key takeaways.

For long videos, process transcript sections separately and combine their summaries into a final summary rather than sending the entire transcript in one large prompt.

### 5.10 Timestamp References

Timestamp information must be preserved throughout the entire pipeline.

Requirements:

- Associate each chunk with its original timestamp range.
- Display relevant timestamp references in chatbot answers.
- Make YouTube timestamps clickable and open the original video at the corresponding position.
- Display timestamps clearly for local videos so users can locate the relevant section.

---

## 6. User Interface Requirements

Use Streamlit to create a simple, clean, and responsive interface.

### 6.1 Home Dashboard

The dashboard should contain:

- Application name and short description.
- YouTube URL input.
- Local video upload option.
- Process video button.
- Processing status.
- Appropriate validation and error messages.

Avoid unnecessary dashboard widgets.

### 6.2 Video Workspace

After processing, display:

- Video title or filename.
- Video source.
- Processing status.
- Video summary option.
- Chat interface.
- Transcript viewing option.

### 6.3 Sidebar

The sidebar should contain:

- Application branding.
- Current video details.
- Option to process a new video.
- Clear conversation option.
- Basic settings, if necessary.

The interface should prioritize ease of use over visual complexity.

---

## 7. Processing Workflow

The application should follow this workflow.

### YouTube Video

1. User enters a YouTube URL.
2. Application validates the URL and extracts its video ID.
3. Application attempts to retrieve an existing transcript.
4. If successful, it skips Whisper.
5. If unsuccessful, it attempts permitted audio extraction and uses Whisper as a fallback.
6. Transcript is converted into the unified format.
7. Transcript is divided into chunks.
8. Ollama generates embeddings.
9. ChromaDB stores the chunks and metadata.
10. The video becomes available for question answering.

### Local Video

1. User uploads a local video.
2. Application validates the file.
3. FFmpeg extracts the audio.
4. Whisper transcribes the audio.
5. Transcript is converted into the unified format.
6. Transcript is divided into chunks.
7. Ollama generates embeddings.
8. ChromaDB stores the chunks and metadata.
9. The video becomes available for question answering.

### Question Answering

1. User submits a question.
2. The question is converted into an embedding.
3. ChromaDB retrieves relevant transcript chunks.
4. LangChain constructs the RAG prompt.
5. Ollama generates the answer.
6. Streamlit displays the answer and timestamps.

---

## 8. Suggested Project Structure

Keep the code modular and easy to understand.

```text
local-video-ai/
│
├── app.py
│
├── components/
│   ├── youtube_processor.py
│   ├── video_processor.py
│   ├── audio_transcriber.py
│   └── transcript_processor.py
│
├── rag/
│   ├── embeddings.py
│   ├── vector_store.py
│   └── qa_chain.py
│
├── services/
│   └── summary_service.py
│
├── utils/
│   ├── helpers.py
│   └── validators.py
│
├── data/
│   ├── uploads/
│   ├── transcripts/
│   └── vector_db/
│
├── requirements.txt
├── .gitignore
└── README.md
```

Each module should have a clearly defined responsibility. Avoid introducing unnecessary classes and abstractions.

---

## 9. Data Management

- Assign a unique ID to every processed video.
- Store video metadata and transcript information locally.
- Associate transcript chunks with their original video.
- Persist vector embeddings in ChromaDB.
- Reuse previously processed transcripts and embeddings when possible.
- Avoid processing the same video repeatedly without a reason.
- Allow users to delete processed video data.
- Ensure that switching videos also switches the retrieval context.

For the MVP, local filesystem storage and ChromaDB persistence are sufficient. A separate database server is not required.

---

## 10. Error Handling

The application must handle the following scenarios:

- Invalid YouTube URL.
- Unavailable YouTube transcript.
- Restricted or private videos.
- YouTube transcript access failures.
- Audio extraction failures.
- Unsupported video formats.
- Missing audio tracks.
- Corrupted video files.
- Large video uploads.
- Whisper transcription errors.
- Ollama service unavailable.
- Required Ollama model not installed.
- ChromaDB errors.
- Empty or irrelevant retrieval results.
- LLM generation failures.

All errors should be communicated through understandable messages in the Streamlit interface.

---

## 11. Privacy and Non-Functional Requirements

### Privacy

- Process local video files without uploading them to external services.
- Run LLM inference and embeddings locally.
- Do not use external paid LLM APIs.
- Do not store unnecessary user information.
- Provide a way to delete locally stored video files, transcripts, and associated vector data.
- Do not expose local video paths or sensitive information in application logs.

YouTube URLs and transcript retrieval may involve external communication with YouTube services.

### Performance

- Avoid Whisper when an accessible YouTube transcript already exists.
- Show processing progress.
- Reuse previously generated transcripts and embeddings.
- Handle long videos without exceeding model context limits.
- Keep model selection configurable to accommodate different hardware.

### Maintainability

- Keep UI code separate from processing logic.
- Use reusable functions.
- Avoid unnecessary dependencies.
- Use clear naming conventions.
- Keep configuration separate from application logic.

---

## 12. MVP Scope

The initial release should include only the following features:

| Feature | Priority |
|---|---|
| YouTube URL input | Must have |
| Existing YouTube transcript extraction | Must have |
| Whisper fallback for accessible YouTube audio | Must have |
| Local video upload | Must have |
| Whisper transcription for local videos | Must have |
| Unified timestamped transcript format | Must have |
| Transcript chunking | Must have |
| Local embedding generation | Must have |
| ChromaDB integration | Must have |
| RAG-based question answering | Must have |
| Ollama integration | Must have |
| Streamlit chat interface | Must have |
| Video summarization | Must have |
| Timestamp references | Must have |
| Basic error handling | Must have |

---

## 13. Out of Scope

Do not implement these features in the initial version:

- LangGraph or multi-agent systems.
- Multiple LLM providers.
- Cloud-based LLM APIs.
- User authentication and authorization.
- Payment systems.
- Separate Spring Boot or FastAPI backend.
- Real-time video processing.
- Video frame understanding.
- OCR and slide extraction.
- Voice-based conversations.
- Multi-user collaboration.
- Cloud storage.
- Advanced analytics.
- Complex deployment infrastructure.

These features can be explored after the core application works reliably.

---

## 14. Future Enhancements

Potential improvements after the MVP:

- Visual question answering using extracted video frames.
- Extracting text from presentation slides.
- Automatic chapter and topic generation.
- Downloadable summaries and transcripts.
- Searching across multiple processed videos.
- Exporting notes to Markdown or PDF.
- Advanced retrieval and reranking.
- LangGraph integration for more complex workflows.
- Support for additional document formats.

---

## 15. Acceptance Criteria

The MVP will be considered complete when:

1. A user can submit a valid YouTube URL.
2. The application retrieves an available YouTube transcript without invoking Whisper.
3. If no accessible transcript exists, the application can attempt a permitted Whisper fallback.
4. A user can upload a supported local video file and generate a transcript using Whisper.
5. Both sources produce the same internal transcript format.
6. Transcript chunks retain their timestamp metadata.
7. Embeddings are generated locally using Ollama.
8. Transcript chunks are stored and retrieved using ChromaDB.
9. Users can ask natural-language questions about processed videos.
10. Answers are grounded in retrieved transcript content.
11. Relevant timestamps are displayed with answers.
12. Users can generate video summaries.
13. Switching videos does not mix retrieval contexts.
14. The application handles common failures gracefully.
15. The core application works without paid external LLM APIs.

---

## 16. Development Instructions

Build the application incrementally.

Recommended implementation order:

1. Set up the Streamlit application and video input interface.
2. Implement YouTube URL validation and transcript retrieval.
3. Implement the Whisper fallback for YouTube and local video transcription.
4. Standardize the transcript format.
5. Implement transcript chunking.
6. Integrate Ollama embeddings and ChromaDB.
7. Build the RAG question-answering pipeline.
8. Integrate the chatbot with Streamlit.
9. Add video summarization.
10. Add timestamps, error handling, and persistence.

Test each stage before moving to the next.

Do not generate the entire project as one complicated implementation. Prioritize readable, modular, beginner-friendly code and a functional MVP.

# Final Product Vision

Build a simple, privacy-focused, locally running AI video assistant that allows users to transform YouTube videos and local video files into searchable, interactive knowledge sources.

The core experience should be straightforward: provide a video, let the application process its transcript, and start asking questions about its content.