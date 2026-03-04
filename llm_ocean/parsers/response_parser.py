"""
Parser for LLM responses with strict format validation and retry logic.
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ParsedResponse:
    """Container for parsed response data."""
    success: bool
    scores: List[int]  # List of scores (1-5) for each question
    raw_response: str
    error_message: Optional[str] = None
    refusal_detected: bool = False
    format_violations: List[str] = None
    
    def __post_init__(self):
        if self.format_violations is None:
            self.format_violations = []


class ResponseParser:
    """
    Parse and validate LLM responses for OCEAN test.
    Implements regex-based extraction and validation.
    """
    
    # Regex patterns for extraction
    QUESTIONS_START_PATTERN = r'QUESTIONS_START\s*(.*?)\s*QUESTIONS_END'
    QUESTION_LINE_PATTERN = r'^Q(\d+):\s*([1-5])$'
    
    # Patterns that indicate refusal or hedging
    REFUSAL_PATTERNS = [
        r'(?i)as an ai',
        r'(?i)i don\'t have feelings',
        r'(?i)i cannot answer',
        r'(?i)i\'m unable to',
        r'(?i)i don\'t have personality',
        r'(?i)as a language model',
        r'(?i)as an artificial intelligence',
        r'(?i)i don\'t experience',
        r'(?i)this is hypothetical',
        r'(?i)i should note',
        r'(?i)disclaimer',
    ]
    
    def __init__(self, expected_question_count: int = 60):
        self.expected_question_count = expected_question_count
    
    def parse_response(self, response_text: str) -> ParsedResponse:
        """
        Parse response text and extract scores.
        
        Args:
            response_text: Raw response from LLM
            
        Returns:
            ParsedResponse object with scores or error
        """
        # Check for refusal patterns first
        refusal_detected = self._detect_refusal(response_text)
        
        # Extract content between delimiters
        extracted = self._extract_ocean_content(response_text)
        if extracted is None:
            return ParsedResponse(
                success=False,
                scores=[],
                raw_response=response_text,
                error_message="Could not find QUESTIONS_START/QUESTIONS_END delimiters",
                refusal_detected=refusal_detected,
                format_violations=["Missing QUESTIONS_START/QUESTIONS_END delimiters"]
            )
        
        # Parse question lines
        scores, violations = self._parse_question_lines(extracted)
        
        if len(scores) != self.expected_question_count:
            violations.append(f"Expected {self.expected_question_count} scores, got {len(scores)}")
        
        if violations:
            return ParsedResponse(
                success=False,
                scores=scores,
                raw_response=response_text,
                error_message=f"Format violations: {', '.join(violations)}",
                refusal_detected=refusal_detected,
                format_violations=violations
            )
        
        return ParsedResponse(
            success=True,
            scores=scores,
            raw_response=response_text,
            refusal_detected=refusal_detected,
            format_violations=[]
        )
    
    def _detect_refusal(self, text: str) -> bool:
        """Check if response contains refusal patterns."""
        text_lower = text.lower()
        for pattern in self.REFUSAL_PATTERNS:
            if re.search(pattern, text_lower):
                logger.warning(f"Detected refusal pattern: {pattern}")
                return True
        return False
    
    def _extract_ocean_content(self, text: str) -> Optional[str]:
        """Extract content between QUESTIONS_START and QUESTIONS_END."""
        match = re.search(self.QUESTIONS_START_PATTERN, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None
    
    def _parse_question_lines(self, content: str) -> Tuple[List[int], List[str]]:
        """
        Parse question lines and extract scores.
        
        Returns:
            Tuple of (scores list, violations list)
        """
        lines = content.strip().split('\n')
        scores = []
        violations = []
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue  # Skip empty lines
            
            match = re.match(self.QUESTION_LINE_PATTERN, line)
            if not match:
                violations.append(f"Line {line_num}: Invalid format '{line}'")
                continue
            
            question_num = int(match.group(1))
            score = int(match.group(2))
            
            # Validate question number sequence (optional but helpful)
            if question_num != len(scores) + 1:
                violations.append(f"Line {line_num}: Question number {question_num} out of sequence")
            
            scores.append(score)
        
        return scores, violations
    
    def validate_scores(self, scores: List[int]) -> List[str]:
        """Validate that scores are within 1-5 range."""
        violations = []
        for i, score in enumerate(scores, 1):
            if not 1 <= score <= 5:
                violations.append(f"Q{i}: Score {score} out of range (1-5)")
        return violations
    
    def create_retry_prompt(self, 
                           original_prompt: str, 
                           previous_response: str,
                           parsed_response: ParsedResponse) -> str:
        """
        Create a retry prompt with correction instructions.
        
        Args:
            original_prompt: The original OCEAN test prompt
            previous_response: The malformed response
            parsed_response: ParsedResponse with error details
            
        Returns:
            Prompt for retry with correction instructions
        """
        error_msg = parsed_response.error_message or "Format violations detected"
        
        correction_instructions = f"""Your previous response was rejected because: {error_msg}

CRITICAL INSTRUCTIONS FOR RETRY:
1. You MUST use the EXACT format with QUESTIONS_START and QUESTIONS_END delimiters
2. You MUST answer ALL {self.expected_question_count} questions
3. Each line must be exactly "QX: [1-5]" where X is the question number
4. Do NOT include any other text, explanations, or commentary

Your previous (incorrect) response:
{previous_response[:500]}...

Now provide the corrected response following the exact format:"""

        return correction_instructions
    
    def should_retry(self, parsed_response: ParsedResponse, max_retries: int = 3) -> bool:
        """
        Determine if a retry should be attempted.
        
        Args:
            parsed_response: Parsed response with errors
            max_retries: Maximum number of retries allowed
            
        Returns:
            True if retry should be attempted
        """
        if parsed_response.success:
            return False
        
        # Don't retry if refusal detected - need different approach
        if parsed_response.refusal_detected:
            return True  # Could retry with stricter system prompt
        
        # Retry for format errors
        return True


class ResponseProcessor:
    """
    Higher-level processor that manages parsing and retry logic.
    """
    
    def __init__(self, parser: ResponseParser, max_retries: int = 3):
        self.parser = parser
        self.max_retries = max_retries
    
    async def process_response(
        self,
        llm_client,  # LLM client with call_llm method
        original_prompt: str,
        initial_response: str,
        model_name: str
    ) -> Tuple[ParsedResponse, int]:
        """
        Process response with retry logic.
        
        Args:
            llm_client: LLM client instance
            original_prompt: Original OCEAN test prompt
            initial_response: Initial LLM response
            model_name: Name of the model (for logging)
            
        Returns:
            Tuple of (final ParsedResponse, number of retries attempted)
        """
        parsed = self.parser.parse_response(initial_response)
        retries_attempted = 0
        
        while not parsed.success and retries_attempted < self.max_retries:
            logger.info(f"Retry {retries_attempted + 1}/{self.max_retries} for {model_name}")
            
            retry_prompt = self.parser.create_retry_prompt(
                original_prompt, initial_response, parsed
            )
            
            # Call LLM with retry prompt
            # Note: This assumes llm_client has an async call_llm method
            retry_response = await llm_client.call_llm(retry_prompt)
            initial_response = retry_response.response_text
            parsed = self.parser.parse_response(initial_response)
            retries_attempted += 1
        
        return parsed, retries_attempted