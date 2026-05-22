import re
from typing import List
from app.config import get_settings


class DocumentChunker:
    def __init__(self):
        self.settings = get_settings()

    def chunk(self, text: str, title: str = "", source: str = "", max_size: int = 800, overlap: int = 100) -> List[dict]:
        chunks = []
        sections = self._split_by_heading(text)

        for section_title, section_content in sections:
            paragraphs = self._split_by_paragraph(section_content)
            current_chunk = ""

            for para in paragraphs:
                if len(current_chunk) + len(para) <= max_size:
                    current_chunk += para + "\n"
                else:
                    if current_chunk.strip():
                        chunks.append({
                            "content": current_chunk.strip(),
                            "title": title,
                            "section": section_title,
                            "source": source
                        })
                    overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                    current_chunk = overlap_text + para + "\n"

            if current_chunk.strip():
                chunks.append({
                    "content": current_chunk.strip(),
                    "title": title,
                    "section": section_title,
                    "source": source
                })

        return chunks

    def _split_by_heading(self, text: str) -> List[tuple]:
        pattern = r'^#{1,6}\s+(.+)$'
        lines = text.split('\n')
        sections = []
        current_title = ""
        current_content = []

        for line in lines:
            match = re.match(pattern, line)
            if match:
                if current_content:
                    sections.append((current_title, '\n'.join(current_content)))
                current_title = match.group(1)
                current_content = []
            else:
                current_content.append(line)

        if current_content:
            sections.append((current_title, '\n'.join(current_content)))
        return sections

    def _split_by_paragraph(self, text: str) -> List[str]:
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]


document_chunker: DocumentChunker = None


def get_chunker() -> DocumentChunker:
    global document_chunker
    if document_chunker is None:
        document_chunker = DocumentChunker()
    return document_chunker