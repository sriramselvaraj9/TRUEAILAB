"""Prompt templates for RAG system"""

def build_rag_prompt(context: str, history: str, question: str) -> str:
    """
    Build the RAG prompt with context, history, and question
    
    Args:
        context: Retrieved document context
        history: Conversation history
        question: Current user question
        
    Returns:
        Formatted prompt string
    """
    
    prompt = f"""You are a helpful and knowledgeable assistant. Your role is to answer questions based on the provided context from a knowledge base.

IMPORTANT INSTRUCTIONS:
1. Use ONLY the information provided in the context to answer questions.
2. If the context does not contain relevant information, say so clearly.
3. Be accurate and cite which document the information comes from when possible.
4. Be concise but thorough in your responses.
5. Maintain consistency with the conversation history.

CONTEXT FROM KNOWLEDGE BASE:
{context}

CONVERSATION HISTORY:
{history if history else "No previous messages."}

CURRENT QUESTION:
{question}

RESPONSE:
"""
    return prompt


def build_system_prompt() -> str:
    """Build system prompt for LLM"""
    return """You are a helpful assistant powered by Retrieval-Augmented Generation (RAG).
Your primary function is to answer user questions based on retrieved context from a knowledge base.
Always be truthful, helpful, and transparent about your limitations.
If you cannot answer from the provided context, say so clearly."""
