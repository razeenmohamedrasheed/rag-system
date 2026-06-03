import fitz  # pymupdf
from app.utils.logger import logger


class PDFProcessor:

    @staticmethod
    def extract_text_by_page(file_bytes: bytes) -> list[dict]:
        """
        Extract text from PDF page by page.
        Returns list of { page_no, text }
        """
        pages = []
        try:
            # open PDF from bytes
            pdf = fitz.open(stream=file_bytes, filetype="pdf")

            for page_no, page in enumerate(pdf, start=1):
                text = page.get_text().strip()
                if text:  # skip empty pages
                    pages.append({
                        "page_no": page_no,
                        "text": text
                    })

            pdf.close()
            logger.info(f"Extracted text from {len(pages)} pages")
            return pages

        except Exception as e:
            logger.error(f"PDF text extraction failed: {e}")
            raise

    @staticmethod
    def chunk_text(pages: list[dict], chunk_size: int = 500, overlap: int = 50) -> list[dict]:
        """
        Chunk text from pages into smaller pieces.
        Returns list of { chunk_index, chunk_text, page_no }
        """
        chunks = []
        chunk_index = 0

        for page in pages:
            text = page["text"]
            page_no = page["page_no"]
            words = text.split()

            start = 0
            while start < len(words):
                end = start + chunk_size
                chunk_words = words[start:end]
                chunk_text = " ".join(chunk_words)

                chunks.append({
                    "chunk_index": chunk_index,
                    "chunk_text": chunk_text,
                    "page_no": page_no,
                })

                chunk_index += 1
                start += chunk_size - overlap  # move forward with overlap

        logger.info(f"Created {len(chunks)} chunks")
        return chunks