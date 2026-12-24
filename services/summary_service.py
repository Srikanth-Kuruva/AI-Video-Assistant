from components.transcript_processor import chunk_transcript
from rag.qa_chain import OllamaQA


class SummaryService:
    def __init__(self, qa: OllamaQA):
        self.qa = qa

    def summarize(self, transcript: dict) -> str:
        chunks = chunk_transcript(transcript, chunk_size=3500, chunk_overlap=200)
        section_summaries = []
        for index, chunk in enumerate(chunks, start=1):
            prompt = (
                "Summarize this section of a video transcript. Include important topics and "
                "key points. Do not add information that is not in the section.\n\n"
                f"Transcript section:\n{chunk['text']}"
            )
            section_summaries.append(
                f"[Section {index}]\n{self.qa.generate(prompt, temperature=0.1)}"
            )
        if len(section_summaries) == 1:
            final = section_summaries[0]
        else:
            prompt = (
                "Combine the section summaries below into one concise video summary. "
                "Include:\n1. General overview\n2. Important topics\n3. Main discussion points\n"
                "4. Key takeaways\nDo not add facts outside these summaries.\n\n"
                + "\n\n".join(section_summaries)
            )
            final = self.qa.generate(prompt, temperature=0.1)
        return final
