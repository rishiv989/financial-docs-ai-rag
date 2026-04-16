import pdfplumber
import re

def extract_text_and_chunk(file_path: str, chunk_size: int = 500, overlap: int = 50):
    """
    Extracts text from a PDF page by page, yielding semantic-friendly chunks.
    Preserves page boundaries directly to allow precision tracking later.
    """
    chunks = []
    
    with pdfplumber.open(file_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            text = page.extract_text()
            if not text:
                continue
                
            # Basic whitespace cleanup
            text = re.sub(r'\s+', ' ', text).strip()
            
            # Simple recursive chunking snapping to word boundaries to avoid slicing words
            start = 0
            while start < len(text):
                end = start + chunk_size
                if end < len(text):
                    # Seek the last whitespace within bounds
                    last_space = text.rfind(' ', start, end)
                    if last_space != -1 and last_space > start + (chunk_size // 2):
                        end = last_space
                
                chunk_str = text[start:end].strip()
                if len(chunk_str) > 10:  # Skip tiny fractured string artifacts
                    chunks.append({
                        "text": chunk_str,
                        "page_map": page_num + 1
                    })
                
                start = end - overlap
    
    return chunks
