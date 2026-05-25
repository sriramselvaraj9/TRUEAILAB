import logging
from typing import List, Optional, Dict
from abc import ABC, abstractmethod
from app.models.schemas import ConversationMessage

logger = logging.getLogger(__name__)

class LLMProvider(ABC):
    """Abstract base class for LLM providers"""
    
    @abstractmethod
    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 500
    ) -> tuple[str, Optional[int]]:
        """
        Generate response from LLM
        
        Returns:
            (response_text, tokens_used)
        """
        pass


class OpenAILLM(LLMProvider):
    """OpenAI LLM provider"""
    
    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
            self.model = model
            logger.info(f"OpenAI LLM initialized with model {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI LLM: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 500
    ) -> tuple[str, Optional[int]]:
        """Generate response using OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            text = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else None
            
            logger.info(f"OpenAI response generated. Tokens: {tokens}")
            return text, tokens
        except Exception as e:
            logger.error(f"Error generating OpenAI response: {e}")
            raise


class GeminiLLM(LLMProvider):
    """Google Gemini LLM provider"""
    
    def __init__(self, api_key: str):
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-pro')
            logger.info(f"Gemini LLM initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini LLM: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 500
    ) -> tuple[str, Optional[int]]:
        """Generate response using Gemini"""
        try:
            import google.generativeai as genai
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens,
                )
            )
            
            text = response.text
            # Gemini doesn't provide token count, use approximate estimate
            tokens = len(text.split()) + len(prompt.split())
            
            logger.info(f"Gemini response generated. Est. tokens: {tokens}")
            return text, tokens
        except Exception as e:
            logger.error(f"Error generating Gemini response: {e}")
            raise


class ClaudeLLM(LLMProvider):
    """Anthropic Claude LLM provider"""
    
    def __init__(self, api_key: str):
        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=api_key)
            self.model = "claude-3-haiku-20240307"
            logger.info(f"Claude LLM initialized with model {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize Claude LLM: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 500
    ) -> tuple[str, Optional[int]]:
        """Generate response using Claude"""
        try:
            import anthropic
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            text = message.content[0].text
            tokens = message.usage.output_tokens + message.usage.input_tokens if message.usage else None
            
            logger.info(f"Claude response generated. Tokens: {tokens}")
            return text, tokens
        except Exception as e:
            logger.error(f"Error generating Claude response: {e}")
            raise


class MistralLLM(LLMProvider):
    """Mistral LLM provider"""
    
    def __init__(self, api_key: str):
        try:
            from mistralai.client import MistralClient
            self.client = MistralClient(api_key=api_key)
            self.model = "mistral-small-latest"
            logger.info(f"Mistral LLM initialized with model {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize Mistral LLM: {e}")
            raise
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 500
    ) -> tuple[str, Optional[int]]:
        """Generate response using Mistral"""
        try:
            from mistralai.models.chat_message import ChatMessage
            
            message = ChatMessage(role="user", content=prompt)
            response = self.client.chat(
                model=self.model,
                messages=[message],
                temperature=temperature,
                max_tokens=max_tokens
            )
            
            text = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else None
            
            logger.info(f"Mistral response generated. Tokens: {tokens}")
            return text, tokens
        except Exception as e:
            logger.error(f"Error generating Mistral response: {e}")
            raise


class MockLLM(LLMProvider):
    """Mock LLM provider for testing"""
    
    def generate(
        self,
        prompt: str,
        temperature: float = 0.2,
        max_tokens: int = 500
    ) -> tuple[str, Optional[int]]:
        """Return mock response"""
        response = "This is a mock response from the LLM. In production, this would be a real LLM response based on the provided context and conversation history."
        tokens = len(response.split())
        logger.info(f"Mock LLM response generated. Tokens: {tokens}")
        return response, tokens


def create_llm_provider(provider: str, api_key: str = None) -> LLMProvider:
    """Factory function to create LLM provider"""
    provider = provider.lower()
    
    if provider == "openai":
        logger.info("Using OpenAI LLM provider")
        if not api_key:
            raise ValueError("OpenAI API key is required")
        return OpenAILLM(api_key)
    elif provider == "gemini":
        logger.info("Using Gemini LLM provider")
        if not api_key:
            raise ValueError("Gemini API key is required")
        return GeminiLLM(api_key)
    elif provider == "claude":
        logger.info("Using Claude LLM provider")
        if not api_key:
            raise ValueError("Claude API key is required")
        return ClaudeLLM(api_key)
    elif provider == "mistral":
        logger.info("Using Mistral LLM provider")
        if not api_key:
            raise ValueError("Mistral API key is required")
        return MistralLLM(api_key)
    elif provider == "mock":
        logger.info("Using mock LLM provider")
        return MockLLM()
    else:
        logger.warning(f"Unknown LLM provider: {provider}, defaulting to mock")
        return MockLLM()
