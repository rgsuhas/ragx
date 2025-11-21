"""LLM service using Google Gemini API."""
import logging
import time
import google.generativeai as genai
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class LLMService:
    """Service for interacting with Gemini API."""
    
    def __init__(self, api_key: str, model_name: str = "gemini-pro"):
        """
        Initialize LLM service.
        
        Args:
            api_key: Google Gemini API key
            model_name: Name of the Gemini model to use
        """
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model_name)
        self.model_name = model_name
        logger.info(f"LLM service initialized with model: {model_name}")
    
    def generate(
        self,
        prompt: str,
        context: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Generate response using Gemini API.
        
        Args:
            prompt: User prompt
            context: Optional context to include
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Dictionary with 'text', 'token_usage', and 'latency_ms'
        """
        start_time = time.time()
        
        # Construct full prompt with context
        if context:
            full_prompt = f"""Context:
{context}

Question: {prompt}

Answer based on the context provided above. If the context doesn't contain enough information to answer the question, say so."""
        else:
            full_prompt = prompt
        
        try:
            # Generate response
            response = self.model.generate_content(
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=max_tokens
                )
            )
            
            elapsed_ms = (time.time() - start_time) * 1000
            
            # Extract response text
            answer = response.text if response.text else "I couldn't generate a response."
            
            # Estimate token usage (Gemini API doesn't always return this)
            # Rough estimate: 1 token ≈ 4 characters
            input_tokens = len(full_prompt) // 4
            output_tokens = len(answer) // 4
            
            token_usage = {
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens
            }
            
            logger.info(f"Generated response in {elapsed_ms:.2f}ms, tokens: {token_usage['total_tokens']}")
            
            return {
                "text": answer,
                "token_usage": token_usage,
                "latency_ms": elapsed_ms
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            raise ValueError(f"Failed to generate response: {str(e)}")

