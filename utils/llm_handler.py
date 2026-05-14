"""
llm_handler.py - Ollama integration for Phi-3 LLM
Purpose: Handle LLM inference with minimal memory overhead
Uses streaming to avoid loading full responses in memory
Implements smart caching to avoid repeated calls
"""

import os
import json
from typing import Optional, Generator
import requests
import time

# Constants for memory optimization
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "phi3"
REQUEST_TIMEOUT = 60  # seconds
MAX_TOKENS = 300  # Keep responses short to save memory


class OllamaHandler:
    def __init__(self, base_url: str = OLLAMA_BASE_URL, model: str = OLLAMA_MODEL):
        """
        Initialize Ollama handler
        Note: Ollama must be running separately in another terminal
        """
        self.base_url = base_url
        self.model = model
        self.available = False
        self.request_cache = {}  # Simple in-memory cache

    def is_running(self) -> bool:
        """Check if Ollama is running and model is available"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "") for m in models]
                self.available = any(self.model in name for name in model_names)
                return self.available
        except (requests.ConnectionError, requests.Timeout):
            pass
        return False

    def get_model_status(self) -> dict:
        """Get detailed model status"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    if self.model in model.get("name", ""):
                        return {
                            "available": True,
                            "name": model.get("name"),
                            "size": model.get("size"),
                        }
            return {"available": False}
        except Exception as e:
            return {"available": False, "error": str(e)}

    def generate(
        self, prompt: str, use_cache: bool = True, stream: bool = False
    ) -> Optional[str]:
        """
        Generate response from Phi-3 model
        
        Args:
            prompt: Input prompt for the model
            use_cache: Whether to use cached responses
            stream: Whether to stream output (for memory efficiency)
            
        Returns:
            Generated text or None if error
        """
        # Check cache first (avoid repeated LLM calls)
        if use_cache:
            cache_key = hash(prompt) % 100000  # Simple hash for caching
            if cache_key in self.request_cache:
                return self.request_cache[cache_key]

        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": stream,
                "options": {
                    "num_predict": MAX_TOKENS,
                    "temperature": 0.5,  # Lower = more focused
                    "top_p": 0.9,
                },
            }

            if stream:
                return self._generate_streaming(payload)
            else:
                response = requests.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=REQUEST_TIMEOUT,
                    stream=False,
                )

                if response.status_code == 200:
                    result = response.json().get("response", "").strip()
                    # Cache the result
                    cache_key = hash(prompt) % 100000
                    self.request_cache[cache_key] = result
                    return result
                else:
                    return None

        except Exception as e:
            print(f"LLM Error: {e}")
            return None

    def _generate_streaming(self, payload: dict) -> Generator[str, None, None]:
        """
        Stream output from LLM for better memory efficiency
        Yields chunks of text as they arrive
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=REQUEST_TIMEOUT,
                stream=True,
            )

            for line in response.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        text = data.get("response", "")
                        if text:
                            yield text
                        if data.get("done", False):
                            break
                    except json.JSONDecodeError:
                        continue
        except Exception as e:
            print(f"Streaming Error: {e}")
            return

    def generate_with_fallback(
        self, prompt: str, fallback_text: str = ""
    ) -> str:
        """
        Generate with graceful fallback if LLM is unavailable
        Returns generated text or fallback text
        """
        response = self.generate(prompt, use_cache=True, stream=False)
        return response if response else fallback_text

    def clear_cache(self):
        """Clear the request cache"""
        self.request_cache.clear()

    def health_check(self) -> dict:
        """
        Check system health and readiness
        """
        status = {
            "ollama_running": self.is_running(),
            "model_available": self.available,
            "model_name": self.model,
        }

        if status["ollama_running"]:
            model_info = self.get_model_status()
            status.update(model_info)

        return status


# Singleton pattern for LLM handler (memory efficient)
_llm_instance = None


def get_llm_handler() -> OllamaHandler:
    """Get or create singleton LLM handler instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = OllamaHandler()
    return _llm_instance


if __name__ == "__main__":
    # Quick test
    handler = OllamaHandler()

    # Check if Ollama is running
    print("Health Check:", handler.health_check())

    # Try to generate a response
    if handler.is_running():
        print("\nGenerating response...")
        response = handler.generate(
            "Explain ISO 27001 in one sentence.",
            use_cache=False,
        )
        print("Response:", response)
    else:
        print("\nOllama is not running. Start it with:")
        print("  ollama serve")
        print("\nThen run this test again.")
