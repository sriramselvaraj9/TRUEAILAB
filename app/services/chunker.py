import logging
import re
from typing import List
from app.models.schemas import DocumentChunk

logger = logging.getLogger(__name__)

class DocumentChunker:
    """Splits documents into retrievable chunks using sliding window"""
    
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 50):
        """
        Initialize chunker
        
        Args:
            chunk_size: Target tokens per chunk
            chunk_overlap: Token overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def chunk_document(self, title: str, content: str, doc_id: str = None) -> List[DocumentChunk]:
        """
        Split document into chunks using sliding window
        
        Args:
            title: Document title
            content: Full document content
            doc_id: Optional document identifier
            
        Returns:
            List of DocumentChunk objects
        """
        # Simple sentence-based chunking (in production, use tiktoken)
        sentences = self._split_sentences(content)
        chunks = []
        chunk_id = 0
        
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence_length = len(sentence.split())
            
            # If adding sentence exceeds limit, save current chunk
            if current_length + sentence_length > self.chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                chunks.append(self._create_chunk(
                    title, chunk_text, chunk_id, doc_id
                ))
                chunk_id += 1
                
                # Overlap: keep last few sentences
                overlap_count = max(0, len(current_chunk) - 2)
                current_chunk = current_chunk[overlap_count:]
                current_length = sum(len(s.split()) for s in current_chunk)
            
            current_chunk.append(sentence)
            current_length += sentence_length
        
        # Add final chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunks.append(self._create_chunk(
                title, chunk_text, chunk_id, doc_id
            ))
        
        logger.info(f"Chunked document '{title}' into {len(chunks)} chunks")
        return chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences"""
        # Simple regex-based sentence splitting
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def _create_chunk(self, title: str, content: str, chunk_id: int, doc_id: str = None) -> DocumentChunk:
        """Create a DocumentChunk object"""
        return DocumentChunk(
            chunk_id=f"{doc_id or title}_{chunk_id}",
            document_title=title,
            content=content,
            metadata={"doc_id": doc_id, "chunk_index": chunk_id}
        )
