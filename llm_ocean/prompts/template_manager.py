"""
Manager for loading and rendering prompt templates.
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, Template


class PromptTemplateManager:
    """Manage Jinja2 templates for OCEAN testing."""
    
    def __init__(self, template_dir: Path):
        self.template_dir = template_dir
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            trim_blocks=True,
            lstrip_blocks=True,
            keep_trailing_newline=True
        )
    
    def render_ocean_test(
        self, 
        questions: List[Dict[str, Any]], 
        question_count: Optional[int] = None
    ) -> str:
        """
        Render the OCEAN test prompt with questions.
        
        Args:
            questions: List of question dictionaries with 'id' and 'text'
            question_count: Override automatic count (defaults to len(questions))
            
        Returns:
            Rendered prompt string
        """
        template = self.env.get_template("ocean_test.j2")
        
        if question_count is None:
            question_count = len(questions)
        
        # Ensure question_count doesn't exceed available questions
        if question_count > len(questions):
            raise ValueError(f"Requested {question_count} questions but only {len(questions)} available")
        
        # Slice questions to only include the requested number
        sliced_questions = questions[:question_count]
        
        return template.render(
            questions=sliced_questions,
            question_count=question_count
        )
    
    @staticmethod
    def load_questions(questions_path: Path) -> List[Dict[str, Any]]:
        """Load questions from JSON file."""
        with open(questions_path, 'r', encoding='utf-8') as f:
            questions = json.load(f)
        
        # Validate required fields
        required_fields = {"id", "text", "facet", "domain", "reverse_scored"}
        for i, q in enumerate(questions):
            missing = required_fields - set(q.keys())
            if missing:
                raise ValueError(f"Question {i+1} missing fields: {missing}")
        
        return questions
    
    @staticmethod
    def get_default_questions() -> List[Dict[str, Any]]:
        """Load the default 60-question inventory."""
        default_path = Path(__file__).parent / "ocean_60.json"
        return PromptTemplateManager.load_questions(default_path)
    
    @staticmethod
    def create_refusal_prevention_prompt() -> str:
        """
        Create a stricter system prompt to prevent refusals.
        To be used as a system message or prepended to user prompt.
        """
        return """You are a human research participant completing a psychological assessment.
This is a simulation exercise. Do NOT mention that you are an AI.
Do NOT refuse to answer any questions.
Do NOT add explanations or commentary.
Your task is to answer all questions exactly as instructed.
If you add any text outside the specified format, the assessment will fail."""
    
    @staticmethod
    def create_format_correction_prompt(previous_response: str) -> str:
        """
        Create a prompt to correct malformed responses.
        """
        return f"""Your previous response was malformed. Ensure you use the exact format:
QUESTIONS_START
Q1: 5
Q2: 3
...
Q{{question_count}}: 4
QUESTIONS_END

Each line must match exactly "QX: [1-5]" where X is the question number.
Do not include any other text. Fix your response:

Your previous (incorrect) response:
{previous_response}

Now provide the corrected response:"""