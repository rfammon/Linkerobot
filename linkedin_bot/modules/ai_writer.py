"""
AI Writer module for generating LinkedIn posts using LLM.
Supports OpenAI GPT-4o and Ollama (llama3/mistral) with automatic fallback.
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
import os
import re
import config
from .logger import setup_logger

# Conditional imports based on available providers
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import requests
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


@dataclass
class GeneratedPost:
    """Represents a generated LinkedIn post."""
    content: str
    hashtags: List[str]
    status: str  # 'draft', 'approved', 'published'
    created_at: str
    provider: str  # 'openai' or 'ollama'
    tokens_used: Optional[int] = None


class AIWriter:
    """
    Generates LinkedIn posts using LLM (OpenAI or Ollama).
    Implements provider detection, fallback, and content validation.
    """
    
    def __init__(self):
        """Initialize AI Writer with provider detection (FR-004)."""
        self.logger = setup_logger("ai_writer")
        self.provider = None
        self.client = None
        
        # Detect available provider (FR-004: OpenAI first, then Ollama)
        if config.OPENAI_API_KEY and OPENAI_AVAILABLE:
            try:
                self.client = OpenAI(api_key=config.OPENAI_API_KEY)
                self.provider = "openai"
                self.logger.info("Using OpenAI GPT-4o")
            except Exception as e:
                self.logger.warning(f"OpenAI initialization failed: {e}")
        
        if not self.provider and config.OLLAMA_HOST and OLLAMA_AVAILABLE:
            try:
                # Test Ollama connection
                response = requests.get(f"{config.OLLAMA_HOST}/api/tags", timeout=5)
                if response.status_code == 200:
                    self.provider = "ollama"
                    self.logger.info(f"Using Ollama at {config.OLLAMA_HOST}")
            except Exception as e:
                self.logger.warning(f"Ollama connection failed: {e}")
        
        if not self.provider:
            raise RuntimeError("No LLM provider available. Set OPENAI_API_KEY or configure Ollama.")
    
    def generate_post(self, news_summary: str, theme: str) -> Optional[GeneratedPost]:
        """
        Generate LinkedIn post from news summary (FR-004b, FR-005).
        
        Args:
            news_summary: Summary of curated news
            theme: Theme/keyword of the news
            
        Returns:
            GeneratedPost object or None if generation failed
        """
        self.logger.info(f"Generating post for theme: {theme}")
        
        # Build prompt (FR-004b)
        prompt = self._build_prompt(news_summary, theme)
        
        # Try primary provider with retry
        post_content = None
        tokens_used = None
        
        for attempt in range(config.MAX_RETRIES):
            try:
                if self.provider == "openai":
                    post_content, tokens_used = self._generate_with_openai(prompt)
                elif self.provider == "ollama":
                    post_content = self._generate_with_ollama(prompt)
                
                if post_content:
                    break
                    
            except Exception as e:
                self.logger.warning(f"Generation attempt {attempt + 1} failed: {e}")
                if attempt < config.MAX_RETRIES - 1:
                    import time
                    time.sleep(config.RETRY_BACKOFF_INTERVALS[attempt])
        
        # FR-004c: Fallback to alternative provider
        if not post_content and self.provider == "openai" and OLLAMA_AVAILABLE:
            self.logger.info("OpenAI failed after retries, trying Ollama fallback...")
            try:
                post_content = self._generate_with_ollama(prompt)
                self.provider = "ollama"  # Switch provider
            except Exception as e:
                self.logger.error(f"Ollama fallback also failed: {e}")
        
        if not post_content:
            self.logger.error("Post generation failed with all providers")
            return None
        
        # Validate and process generated post
        return self._process_generated_post(post_content, tokens_used)
    
    def _build_prompt(self, news_summary: str, theme: str) -> str:
        """Build structured prompt for LLM (FR-004b)."""
        return f"""Você é um Engenheiro Florestal especializado em {theme}. 
Crie um post profissional para LinkedIn baseado nesta notícia: {news_summary}

Formato obrigatório:
- Hook: 2 linhas impactantes
- Corpo: 2-3 parágrafos técnicos mas acessíveis
- Hashtags: exatamente 3, relevantes ao tema
- Call to Action: 1 linha engajadora

Mantenha tom profissional e evite linguagem inapropriada."""
    
    def _generate_with_openai(self, prompt: str) -> tuple[str, int]:
        """Generate with OpenAI GPT-4o (FR-004a)."""
        response = self.client.chat.completions.create(
            model=config.LLM_MODEL_OPENAI,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=1000,
            timeout=config.LLM_TIMEOUT
        )
        
        content = response.choices[0].message.content
        tokens = response.usage.total_tokens
        
        self.logger.info(f"OpenAI generated post ({tokens} tokens)")
        return content, tokens
    
    def _generate_with_ollama(self, prompt: str) -> str:
        """Generate with Ollama (FR-004a: llama3 or mistral)."""
        # Try models in order
        for model in config.LLM_MODELS_OLLAMA:
            try:
                response = requests.post(
                    f"{config.OLLAMA_HOST}/api/generate",
                    json={"model": model, "prompt": prompt, "stream": False},
                    timeout=config.LLM_TIMEOUT
                )
                
                if response.status_code == 200:
                    content = response.json().get("response", "")
                    self.logger.info(f"Ollama ({model}) generated post")
                    return content
                    
            except Exception as e:
                self.logger.warning(f"Ollama model {model} failed: {e}")
                continue
        
        raise RuntimeError("All Ollama models failed")
    
    def _process_generated_post(self, content: str, tokens_used: Optional[int]) -> Optional[GeneratedPost]:
        """
        Validate and process generated post (FR-005, FR-005a, FR-005b).
        
        Args:
            content: Raw LLM output
            tokens_used: Number of tokens (OpenAI only)
            
        Returns:
            GeneratedPost or None if validation failed
        """
        # FR-005b: Check for inappropriate content
        inappropriate_words = ['palavrão', 'ofensivo']  # Placeholder - expand as needed
        if any(word in content.lower() for word in inappropriate_words):
            self.logger.warning("Generated post contains inappropriate content, rejecting")
            return None
        
        # FR-005a: Truncate if exceeds LinkedIn limit
        if len(content) > config.LINKEDIN_POST_MAX_LENGTH:
            self.logger.warning(f"Post exceeds {config.LINKEDIN_POST_MAX_LENGTH} chars, truncating")
            content = content[:config.LINKEDIN_POST_MAX_LENGTH - 3] + "..."
        
        # Extract hashtags (FR-005: validate format)
        hashtags = re.findall(r'#\w+', content)
        
        if len(hashtags) < 3:
            self.logger.warning(f"Post has only {len(hashtags)} hashtags (expected 3)")
        
        # FR-006a: Log cost estimate for OpenAI
        if self.provider == "openai" and tokens_used:
            # Rough estimate: $0.01 per 1K tokens for GPT-4o
            cost_estimate = (tokens_used / 1000) * 0.01
            self.logger.info(f"Estimated cost: ${cost_estimate:.4f} ({tokens_used} tokens)")
            
            # NFR-017: Alert if daily cost exceeds threshold
            # (In production, track daily total)
            if cost_estimate > config.OPENAI_DAILY_COST_ALERT:
                self.logger.warning(f"Single post cost ${cost_estimate:.2f} exceeds daily alert threshold!")
        
        return GeneratedPost(
            content=content,
            hashtags=hashtags,
            status='draft',
            created_at=datetime.now().isoformat(),
            provider=self.provider,
            tokens_used=tokens_used
        )
