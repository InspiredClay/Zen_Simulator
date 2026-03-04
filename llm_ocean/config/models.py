from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from enum import Enum


class LLMProvider(str, Enum):
    OPENROUTER = "openrouter"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"


class LLMConfig(BaseModel):
    name: str = Field(..., description="Display name for the LLM")
    model_id: str = Field(..., description="OpenRouter model ID (e.g., anthropic/claude-3-opus)")
    provider: LLMProvider = Field(default=LLMProvider.OPENROUTER, description="API provider")
    api_key_env: str = Field(default="OPENROUTER_API_KEY", description="Environment variable for API key")
    temperature: float = Field(default=0.0, ge=0.0, le=2.0, description="Temperature for deterministic responses")
    max_tokens: int = Field(default=4000, ge=1, description="Maximum tokens in response")
    personality: Optional[str] = Field(default=None, description="Optional personality description")
    icon: Optional[str] = Field(default=None, description="Optional emoji icon")


class TestConfig(BaseModel):
    question_count: int = Field(default=60, ge=1, le=300, description="Number of questions (60, 120, or 300)")
    runs_per_model: int = Field(default=3, ge=1, le=10, description="Number of test runs per model for stability")
    temperature: float = Field(default=0.0, ge=0.0, le=1.0, description="Temperature for LLM responses")
    max_tokens: int = Field(default=4000, ge=100, description="Maximum tokens per response")
    timeout_seconds: int = Field(default=60, ge=10, description="Timeout per API call")
    max_retries: int = Field(default=3, ge=0, description="Max retries for rate limits/failures")
    backoff_factor: float = Field(default=2.0, ge=1.0, description="Exponential backoff factor")


class ScoringConfig(BaseModel):
    use_five_factor_e_norms: bool = Field(default=False, description="Use library norms for 120/300 questions")
    calculate_percentiles: bool = Field(default=True, description="Calculate percentile ranks if norms available")
    custom_norm_mean: Optional[float] = Field(default=None, description="Custom mean for raw score normalization")
    custom_norm_std: Optional[float] = Field(default=None, description="Custom standard deviation")
    confidence_interval: float = Field(default=0.95, ge=0.5, le=0.99, description="Confidence interval for stability")


class RootConfig(BaseModel):
    llms: List[LLMConfig] = Field(..., min_items=1, max_items=10, description="List of LLMs to test")
    test_config: TestConfig = Field(default_factory=TestConfig)
    scoring_config: ScoringConfig = Field(default_factory=ScoringConfig)