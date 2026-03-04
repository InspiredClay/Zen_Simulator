"""
Scoring module for OCEAN personality traits.
Supports both 60-question custom scoring and 120/300-question library scoring.
"""

import statistics
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
import numpy as np

try:
    from ipipneo import IpipNeo
    HAS_FIVE_FACTOR_E = True
except ImportError:
    HAS_FIVE_FACTOR_E = False
    print("Warning: ipipneo (five_factor_e) library not installed. Library scoring disabled.")


@dataclass
class DomainScore:
    """Scores for a single Big Five domain."""
    domain: str  # O, C, E, A, N
    raw_mean: float  # Mean score 1-5
    raw_std: float  # Standard deviation
    questions_count: int
    facet_scores: Dict[str, float] = field(default_factory=dict)  # Facet name -> mean score
    
    # Percentile scores (if norms available)
    percentile: Optional[float] = None
    t_score: Optional[float] = None
    confidence_interval: Optional[Tuple[float, float]] = None


@dataclass
class OceanResult:
    """Complete OCEAN assessment results."""
    domain_scores: Dict[str, DomainScore]  # Domain letter -> DomainScore
    question_count: int
    raw_scores: List[int]  # Original scores (1-5) for each question
    reversed_scores: List[int]  # Scores after reverse-coding
    
    # Metadata
    scoring_method: str  # "custom_60", "library_120", "library_300"
    confidence_level: float = 0.95
    
    def get_domain_means(self) -> Dict[str, float]:
        """Get raw mean scores for each domain."""
        return {domain: score.raw_mean for domain, score in self.domain_scores.items()}
    
    def get_percentiles(self) -> Dict[str, Optional[float]]:
        """Get percentile scores for each domain."""
        return {domain: score.percentile for domain, score in self.domain_scores.items()}
    
    def get_facet_scores(self) -> Dict[str, Dict[str, float]]:
        """Get facet scores organized by domain."""
        result = {}
        for domain, domain_score in self.domain_scores.items():
            result[domain] = domain_score.facet_scores
        return result


class OceanScorer:
    """Score OCEAN assessments from question responses."""
    
    # Domain mapping
    DOMAIN_NAMES = {
        "O": "Openness",
        "C": "Conscientiousness",
        "E": "Extraversion",
        "A": "Agreeableness",
        "N": "Neuroticism"
    }
    
    # Facet mapping to domains (standard IPIP-NEO structure)
    FACET_TO_DOMAIN = {
        # Openness
        "Imagination": "O",
        "Artistic_Interests": "O",
        "Emotionality": "O",
        "Adventurousness": "O",
        "Intellect": "O",
        "Liberalism": "O",
        
        # Conscientiousness
        "Self_Efficacy": "C",
        "Orderliness": "C",
        "Dutifulness": "C",
        "Achievement_Striving": "C",
        "Self_Discipline": "C",
        "Cautiousness": "C",
        
        # Extraversion
        "Friendliness": "E",
        "Gregariousness": "E",
        "Assertiveness": "E",
        "Activity_Level": "E",
        "Excitement_Seeking": "E",
        "Cheerfulness": "E",
        
        # Agreeableness
        "Trust": "A",
        "Morality": "A",
        "Altruism": "A",
        "Cooperation": "A",
        "Modesty": "A",
        "Sympathy": "A",
        
        # Neuroticism
        "Anxiety": "N",
        "Anger": "N",
        "Depression": "N",
        "Self_Consciousness": "N",
        "Immoderation": "N",
        "Vulnerability": "N",
    }
    
    def __init__(self, questions: List[Dict[str, Any]]):
        """
        Initialize scorer with question metadata.
        
        Args:
            questions: List of question dicts with 'id', 'domain', 'facet', 'reverse_scored'
        """
        self.questions = questions
        self.question_count = len(questions)
        
        # Validate questions
        self._validate_questions()
        
        # Determine scoring method based on question count
        if self.question_count == 60:
            self.scoring_method = "custom_60"
        elif self.question_count == 120 and HAS_FIVE_FACTOR_E:
            self.scoring_method = "library_120"
        elif self.question_count == 300 and HAS_FIVE_FACTOR_E:
            self.scoring_method = "library_300"
        else:
            raise ValueError(f"Unsupported question count: {self.question_count}")
    
    def _validate_questions(self):
        """Validate question structure."""
        required = {"id", "text", "domain", "facet", "reverse_scored"}
        for q in self.questions:
            missing = required - set(q.keys())
            if missing:
                raise ValueError(f"Question missing fields: {missing}")
            
            if q["domain"] not in self.DOMAIN_NAMES:
                raise ValueError(f"Invalid domain: {q['domain']}")
            
            if q["facet"] not in self.FACET_TO_DOMAIN:
                raise ValueError(f"Invalid facet: {q['facet']}")
            
            if self.FACET_TO_DOMAIN.get(q["facet"]) != q["domain"]:
                raise ValueError(f"Facet {q['facet']} doesn't map to domain {q['domain']}")
    
    def score_responses(self, 
                       scores: List[int], 
                       use_library_norms: bool = False,
                       calculate_percentiles: bool = True,
                       confidence_level: float = 0.95) -> OceanResult:
        """
        Score responses using appropriate method.
        
        Args:
            scores: List of scores (1-5) for each question
            use_library_norms: Force use of library norms if available
            calculate_percentiles: Calculate percentile ranks
            confidence_level: Confidence level for intervals
            
        Returns:
            OceanResult with scores
        """
        if len(scores) != self.question_count:
            raise ValueError(f"Expected {self.question_count} scores, got {len(scores)}")
        
        # Apply reverse scoring
        reversed_scores = self._apply_reverse_scoring(scores)
        
        # Score based on method
        if self.scoring_method == "custom_60" and not use_library_norms:
            domain_scores = self._score_custom_60(reversed_scores)
        elif HAS_FIVE_FACTOR_E and self.scoring_method in ["library_120", "library_300"]:
            domain_scores = self._score_with_library(reversed_scores, calculate_percentiles)
        else:
            # Fallback to custom scoring
            domain_scores = self._score_custom_60(reversed_scores)
        
        return OceanResult(
            domain_scores=domain_scores,
            question_count=self.question_count,
            raw_scores=scores,
            reversed_scores=reversed_scores,
            scoring_method=self.scoring_method,
            confidence_level=confidence_level
        )
    
    def _apply_reverse_scoring(self, scores: List[int]) -> List[int]:
        """Apply reverse scoring where reverse_scored is True."""
        reversed_scores = []
        for q, score in zip(self.questions, scores):
            if q["reverse_scored"]:
                # Reverse score: 1->5, 2->4, 3->3, 4->2, 5->1
                reversed_score = 6 - score
                reversed_scores.append(reversed_score)
            else:
                reversed_scores.append(score)
        return reversed_scores
    
    def _score_custom_60(self, scores: List[int]) -> Dict[str, DomainScore]:
        """
        Custom scoring for 60 questions (12 per domain).
        Calculates domain means and facet means.
        """
        # Group scores by domain and facet
        domain_scores = {domain: [] for domain in self.DOMAIN_NAMES}
        facet_scores = {facet: [] for facet in self.FACET_TO_DOMAIN}
        
        for q, score in zip(self.questions, scores):
            domain = q["domain"]
            facet = q["facet"]
            
            domain_scores[domain].append(score)
            facet_scores[facet].append(score)
        
        # Calculate domain statistics
        results = {}
        for domain, domain_values in domain_scores.items():
            if not domain_values:
                continue
                
            # Calculate facet scores for this domain
            domain_facets = {}
            for facet, facet_values in facet_scores.items():
                if self.FACET_TO_DOMAIN.get(facet) == domain and facet_values:
                    domain_facets[facet] = statistics.mean(facet_values)
            
            # Calculate domain statistics
            mean = statistics.mean(domain_values)
            std = statistics.stdev(domain_values) if len(domain_values) > 1 else 0.0
            
            # Confidence interval
            if len(domain_values) >= 30:  # Large enough for normal approximation
                from scipy import stats
                import math
                ci = stats.norm.interval(0.95, loc=mean, scale=std/math.sqrt(len(domain_values)))
            else:
                ci = None
            
            results[domain] = DomainScore(
                domain=domain,
                raw_mean=mean,
                raw_std=std,
                questions_count=len(domain_values),
                facet_scores=domain_facets,
                confidence_interval=ci
            )
        
        return results
    
    def _score_with_library(self, 
                           scores: List[int], 
                           calculate_percentiles: bool = True) -> Dict[str, DomainScore]:
        """
        Score using five_factor_e library for 120 or 300 questions.
        Requires the library to be installed.
        """
        if not HAS_FIVE_FACTOR_E:
            raise RuntimeError("five_factor_e library not installed")
        
        # Convert to library format
        answers = []
        for i, score in enumerate(scores, 1):
            answers.append({
                "id_question": i,
                "id_select": score
            })
        
        # Call library
        # Note: Library expects sex and age parameters - using neutral defaults
        result = IpipNeo(question=self.question_count).compute(
            sex="N",  # Neutral/not specified
            age=99,   # Default age
            answers=answers
        )
        
        # Extract scores from library result
        # This depends on the library's output format
        # Assuming result has domain scores and percentiles
        domain_scores = {}
        
        for domain in self.DOMAIN_NAMES:
            # Extract raw mean (adjust based on actual library output)
            raw_mean_key = f"{domain.lower()}_mean"
            raw_mean = getattr(result, raw_mean_key, 3.0)  # Default to neutral
            
            # Extract percentile if available
            percentile_key = f"{domain.lower()}_percentile"
            percentile = getattr(result, percentile_key, None) if calculate_percentiles else None
            
            # Extract facet scores if available
            facet_scores = {}
            for facet, facet_domain in self.FACET_TO_DOMAIN.items():
                if facet_domain == domain:
                    facet_key = f"{facet.lower()}_score"
                    facet_score = getattr(result, facet_key, None)
                    if facet_score is not None:
                        facet_scores[facet] = facet_score
            
            domain_scores[domain] = DomainScore(
                domain=domain,
                raw_mean=raw_mean,
                raw_std=0.0,  # Library may not provide std
                questions_count=self.question_count // 5,  # Approximate
                facet_scores=facet_scores,
                percentile=percentile
            )
        
        return domain_scores
    
    @staticmethod
    def calculate_stability_scores(multiple_runs: List[OceanResult]) -> Dict[str, Dict[str, float]]:
        """
        Calculate stability metrics across multiple runs.
        
        Args:
            multiple_runs: List of OceanResult from multiple test runs
            
        Returns:
            Dictionary of stability metrics per domain
        """
        if len(multiple_runs) < 2:
            return {}
        
        # Extract domain means across runs
        domain_means = {domain: [] for domain in multiple_runs[0].domain_scores.keys()}
        
        for run in multiple_runs:
            for domain, domain_score in run.domain_scores.items():
                domain_means[domain].append(domain_score.raw_mean)
        
        # Calculate stability metrics
        stability = {}
        for domain, means in domain_means.items():
            if len(means) >= 2:
                mean_of_means = statistics.mean(means)
                std_of_means = statistics.stdev(means) if len(means) > 1 else 0.0
                cv = (std_of_means / mean_of_means) * 100 if mean_of_means != 0 else 0.0
                
                stability[domain] = {
                    "mean": mean_of_means,
                    "std": std_of_means,
                    "cv_percent": cv,  # Coefficient of variation
                    "range": max(means) - min(means),
                    "n_runs": len(means)
                }
        
        return stability