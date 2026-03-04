import asyncio
import logging
import os
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field
from openai import AsyncOpenAI
from openai.types.chat import ChatCompletion
import backoff
from datetime import datetime

from llm_ocean.config.models import LLMConfig, TestConfig


logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    """Container for LLM response with metadata."""
    model_name: str
    response_text: str
    raw_response: Any
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


class LLMClient:
    """Async client for LLM APIs with retry logic and cost tracking."""
    
    def __init__(self, config: LLMConfig, test_config: TestConfig):
        self.config = config
        self.test_config = test_config
        self.client = self._create_client()
        self.total_cost_usd = 0.0
        self.total_tokens = 0
        
    def _create_client(self) -> AsyncOpenAI:
        """Create AsyncOpenAI client configured for the provider."""
        api_key = os.environ.get(self.config.api_key_env)
        if not api_key:
            raise ValueError(f"API key environment variable '{self.config.api_key_env}' not set")
        
        base_url = "https://openrouter.ai/api/v1"
        if self.config.provider == "openai":
            base_url = "https://api.openai.com/v1"
        elif self.config.provider == "anthropic":
            base_url = "https://api.anthropic.com/v1"
        
        return AsyncOpenAI(
            base_url=base_url,
            api_key=api_key,
            timeout=self.test_config.timeout_seconds,
        )
    
    @backoff.on_exception(
        backoff.expo,
        Exception,
        max_tries=3,
        max_time=30,
        logger=logger
    )
    async def call_llm(self, prompt: str, **kwargs) -> LLMResponse:
        """
        Call LLM with exponential backoff retry.
        
        Args:
            prompt: The prompt to send
            **kwargs: Additional parameters to override defaults
            
        Returns:
            LLMResponse object with response and metadata
        """
        temperature = kwargs.get('temperature', self.config.temperature)
        max_tokens = kwargs.get('max_tokens', self.config.max_tokens)
        
        start_time = datetime.now()
        
        try:
            response: ChatCompletion = await self.client.chat.completions.create(
                model=self.config.model_id,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            end_time = datetime.now()
            latency_ms = (end_time - start_time).total_seconds() * 1000
            
            content = response.choices[0].message.content or ""
            usage = response.usage
            
            # Calculate cost (rough estimate)
            cost = self._estimate_cost(usage.prompt_tokens, usage.completion_tokens)
            self.total_cost_usd += cost
            self.total_tokens += usage.total_tokens
            
            return LLMResponse(
                model_name=self.config.name,
                response_text=content,
                raw_response=response,
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                total_tokens=usage.total_tokens,
                latency_ms=latency_ms,
                cost_usd=cost,
            )
            
        except Exception as e:
            logger.error(f"Error calling LLM {self.config.name}: {str(e)}")
            return LLMResponse(
                model_name=self.config.name,
                response_text="",
                raw_response=None,
                error=str(e),
            )
    
    def _estimate_cost(self, prompt_tokens: int, completion_tokens: int) -> float:
        """
        Estimate cost based on token counts.
        This is a simplified estimation - real costs vary by model.
        """
        # Rough estimates per 1M tokens (approximate as of early 2025)
        # These are example rates; should be configured per model
        prompt_cost_per_million = {
            "claude-3-opus": 15.00,
            "gpt-4o": 5.00,
            "gemini-2.0-pro": 1.25,
            "llama-3.3-70b": 0.80,
            "deepseek-chat": 0.14,
        }
        
        # Find matching model
        model_lower = self.config.model_id.lower()
        cost_per_million = 1.00  # Default $1 per million tokens
        
        for key, cost in prompt_cost_per_million.items():
            if key in model_lower:
                cost_per_million = cost
                break
        
        # Assume completion costs are 2x prompt costs (common pattern)
        completion_cost_per_million = cost_per_million * 2
        
        total_cost = (
            (prompt_tokens / 1_000_000) * cost_per_million +
            (completion_tokens / 1_000_000) * completion_cost_per_million
        )
        
        return total_cost


class LLMOrchestrator:
    """Orchestrates concurrent LLM testing across multiple models."""
    
    def __init__(self, llm_configs: List[LLMConfig], test_config: TestConfig):
        self.llm_configs = llm_configs
        self.test_config = test_config
        self.clients = [LLMClient(config, test_config) for config in llm_configs]
        
    async def test_all_models(self, prompt: str, runs_per_model: Optional[int] = None) -> Dict[str, List[LLMResponse]]:
        """
        Test all models concurrently with multiple runs per model.
        
        Args:
            prompt: The prompt to test
            runs_per_model: Override default runs_per_model from test_config
            
        Returns:
            Dictionary mapping model names to lists of responses
        """
        runs = runs_per_model or self.test_config.runs_per_model
        
        # Create tasks for all models and runs
        tasks = []
        for client in self.clients:
            for run in range(runs):
                tasks.append(client.call_llm(prompt))
        
        # Run all tasks concurrently
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Organize results by model
        organized_results: Dict[str, List[LLMResponse]] = {config.name: [] for config in self.llm_configs}
        
        result_idx = 0
        for client in self.clients:
            for run in range(runs):
                result = results[result_idx]
                result_idx += 1
                
                if isinstance(result, Exception):
                    organized_results[client.config.name].append(LLMResponse(
                        model_name=client.config.name,
                        response_text="",
                        raw_response=None,
                        error=str(result),
                    ))
                else:
                    organized_results[client.config.name].append(result)
        
        return organized_results
    
    def get_total_cost(self) -> float:
        """Get total cost across all clients."""
        return sum(client.total_cost_usd for client in self.clients)
    
    def get_total_tokens(self) -> int:
        """Get total tokens across all clients."""
        return sum(client.total_tokens for client in self.clients)