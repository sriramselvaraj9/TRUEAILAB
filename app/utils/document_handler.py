import logging
import json
import os
from typing import List
from app.models.schemas import Document, DocumentChunk
from app.services.chunker import DocumentChunker

logger = logging.getLogger(__name__)

class DocumentLoader:
    """Loads and manages documents from JSON file"""
    
    def __init__(self, json_path: str = "docs.json"):
        self.json_path = json_path
        self.documents: List[Document] = []
    
    def load_documents(self) -> List[Document]:
        """Load documents from JSON file"""
        if not os.path.exists(self.json_path):
            logger.error(f"Document file not found: {self.json_path}")
            return []
        
        try:
            with open(self.json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.documents = []
            for idx, doc_data in enumerate(data):
                doc = Document(
                    title=doc_data.get('title', f'Document {idx}'),
                    content=doc_data.get('content', ''),
                    metadata=doc_data.get('metadata', {})
                )
                self.documents.append(doc)
            
            logger.info(f"Loaded {len(self.documents)} documents from {self.json_path}")
            return self.documents
        
        except Exception as e:
            logger.error(f"Error loading documents: {e}")
            return []
    
    def get_documents(self) -> List[Document]:
        """Get loaded documents"""
        return self.documents


class DocumentIndexer:
    """Orchestrates document chunking and indexing"""
    
    def __init__(self, chunker: DocumentChunker = None):
        self.chunker = chunker or DocumentChunker()
    
    def prepare_documents(self, documents: List[Document]) -> List[DocumentChunk]:
        """
        Convert documents to chunks ready for embedding
        
        Args:
            documents: List of documents
            
        Returns:
            List of DocumentChunk objects
        """
        all_chunks = []
        
        for doc in documents:
            try:
                chunks = self.chunker.chunk_document(
                    title=doc.title,
                    content=doc.content,
                    doc_id=doc.title
                )
                all_chunks.extend(chunks)
                logger.info(f"Prepared document '{doc.title}' into {len(chunks)} chunks")
            
            except Exception as e:
                logger.error(f"Error preparing document '{doc.title}': {e}")
                continue
        
        logger.info(f"Total chunks prepared: {len(all_chunks)}")
        return all_chunks
