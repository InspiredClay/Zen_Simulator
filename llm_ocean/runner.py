"""
Main orchestrator for LLM OCEAN testing.
"""

import asyncio
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import pandas as pd

from llm_ocean.config import load_config, RootConfig
from llm_ocean.llm_client.client import LLMOrchestrator, LLMResponse
from llm_ocean.prompts.template_manager import PromptTemplateManager
from llm_ocean.parsers.response_parser import ResponseParser, ResponseProcessor, ParsedResponse
from llm_ocean.scoring.ocean_scorer import OceanScorer, OceanResult


logger = logging.getLogger(__name__)


class OceanTestRunner:
    """Orchestrates the complete OCEAN testing pipeline."""
    
    def __init__(self, config_path: Path):
        """
        Initialize runner with configuration.
        
        Args:
            config_path: Path to YAML configuration file
        """
        self.config_path = config_path
        self.config: Optional[RootConfig] = None
        self.template_manager: Optional[PromptTemplateManager] = None
        self.llm_orchestrator: Optional[LLMOrchestrator] = None
        self.response_parser: Optional[ResponseParser] = None
        self.response_processor: Optional[ResponseProcessor] = None
        self.scorer: Optional[OceanScorer] = None
        
        # Results storage
        self.raw_responses: Dict[str, List[LLMResponse]] = {}
        self.parsed_responses: Dict[str, List[ParsedResponse]] = {}
        self.scored_results: Dict[str, List[OceanResult]] = {}
        self.stability_scores: Dict[str, Dict[str, Any]] = {}
        
    async def initialize(self):
        """Initialize all components."""
        # Load configuration
        self.config = load_config(self.config_path)
        
        # Initialize template manager
        template_dir = Path(__file__).parent / "prompts"
        self.template_manager = PromptTemplateManager(template_dir)
        
        # Load questions and slice based on config
        all_questions = self.template_manager.get_default_questions()
        question_count = self.config.test_config.question_count
        
        if question_count > len(all_questions):
            raise ValueError(f"Requested {question_count} questions but only {len(all_questions)} available")
        
        self.questions = all_questions[:question_count]
        
        # Initialize scorer with the actual questions used
        self.scorer = OceanScorer(self.questions)
        
        # Initialize LLM orchestrator
        self.llm_orchestrator = LLMOrchestrator(
            llm_configs=self.config.llms,
            test_config=self.config.test_config
        )
        
        # Initialize response parser and processor
        self.response_parser = ResponseParser(
            expected_question_count=self.config.test_config.question_count
        )
        self.response_processor = ResponseProcessor(
            parser=self.response_parser,
            max_retries=self.config.test_config.max_retries
        )
        
        logger.info(f"Initialized runner with {len(self.config.llms)} LLMs")
        
    def generate_prompt(self) -> str:
        """Generate the OCEAN test prompt."""
        prompt = self.template_manager.render_ocean_test(
            self.questions, 
            question_count=len(self.questions)
        )
        return prompt
    
    async def run_tests(self) -> Dict[str, List[LLMResponse]]:
        """
        Run OCEAN tests on all configured LLMs.
        
        Returns:
            Dictionary mapping model names to lists of responses
        """
        if not self.llm_orchestrator:
            raise RuntimeError("Runner not initialized")
        
        prompt = self.generate_prompt()
        logger.info(f"Running tests with {len(self.config.llms)} models")
        
        # Run all models concurrently
        self.raw_responses = await self.llm_orchestrator.test_all_models(
            prompt,
            runs_per_model=self.config.test_config.runs_per_model
        )
        
        logger.info(f"Tests completed. Total cost: ${self.llm_orchestrator.get_total_cost():.4f}")
        logger.info(f"Total tokens: {self.llm_orchestrator.get_total_tokens():,}")
        
        return self.raw_responses
    
    async def parse_responses(self) -> Dict[str, List[ParsedResponse]]:
        """
        Parse raw responses with retry logic.
        
        Returns:
            Dictionary mapping model names to lists of parsed responses
        """
        if not self.raw_responses:
            raise RuntimeError("No test results available. Run tests first.")
        
        prompt = self.generate_prompt()
        self.parsed_responses = {}
        
        for model_name, responses in self.raw_responses.items():
            model_parsed = []
            for i, response in enumerate(responses):
                logger.info(f"Parsing response {i+1}/{len(responses)} for {model_name}")
                
                # Skip error responses
                if response.error:
                    model_parsed.append(ParsedResponse(
                        success=False,
                        scores=[],
                        raw_response=response.response_text,
                        error_message=response.error
                    ))
                    continue
                
                # Parse with retry logic
                # Note: We need LLM client for retries - using first client for this model
                # In a real implementation, we would need to pass the appropriate client
                # For now, we'll parse without retry capability
                parsed = self.response_parser.parse_response(response.response_text)
                model_parsed.append(parsed)
            
            self.parsed_responses[model_name] = model_parsed
        
        return self.parsed_responses
    
    def score_responses(self) -> Dict[str, List[OceanResult]]:
        """
        Score parsed responses.
        
        Returns:
            Dictionary mapping model names to lists of scoring results
        """
        if not self.parsed_responses:
            raise RuntimeError("No parsed responses available. Parse responses first.")
        
        self.scored_results = {}
        
        for model_name, parsed_list in self.parsed_responses.items():
            model_results = []
            for parsed in parsed_list:
                if not parsed.success:
                    # Skip failed parses
                    continue
                
                result = self.scorer.score_responses(
                    scores=parsed.scores,
                    use_library_norms=self.config.scoring_config.use_five_factor_e_norms,
                    calculate_percentiles=self.config.scoring_config.calculate_percentiles,
                    confidence_level=self.config.scoring_config.confidence_interval
                )
                model_results.append(result)
            
            self.scored_results[model_name] = model_results
        
        # Calculate stability scores across runs
        self._calculate_stability_scores()
        
        return self.scored_results
    
    def _calculate_stability_scores(self):
        """Calculate stability metrics across multiple runs per model."""
        self.stability_scores = {}
        
        for model_name, results in self.scored_results.items():
            if len(results) >= 2:
                stability = OceanScorer.calculate_stability_scores(results)
                self.stability_scores[model_name] = stability
    
    def export_results(self, output_dir: Path) -> Dict[str, Path]:
        """
        Export all results to files.
        
        Args:
            output_dir: Directory to save results
            
        Returns:
            Dictionary mapping file type to file path
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        exported_files = {}
        
        # 1. Raw responses (JSON)
        raw_path = output_dir / f"raw_responses_{timestamp}.json"
        raw_data = {}
        for model_name, responses in self.raw_responses.items():
            raw_data[model_name] = [
                {
                    "response_text": r.response_text,
                    "prompt_tokens": r.prompt_tokens,
                    "completion_tokens": r.completion_tokens,
                    "total_tokens": r.total_tokens,
                    "latency_ms": r.latency_ms,
                    "cost_usd": r.cost_usd,
                    "error": r.error,
                    "timestamp": r.timestamp.isoformat() if r.timestamp else None
                }
                for r in responses
            ]
        
        with open(raw_path, 'w', encoding='utf-8') as f:
            json.dump(raw_data, f, indent=2, default=str)
        exported_files["raw_responses"] = raw_path
        
        # 2. Parsed responses (JSON)
        parsed_path = output_dir / f"parsed_responses_{timestamp}.json"
        parsed_data = {}
        for model_name, parsed_list in self.parsed_responses.items():
            parsed_data[model_name] = [
                {
                    "success": p.success,
                    "scores": p.scores,
                    "error_message": p.error_message,
                    "refusal_detected": p.refusal_detected,
                    "format_violations": p.format_violations
                }
                for p in parsed_list
            ]
        
        with open(parsed_path, 'w', encoding='utf-8') as f:
            json.dump(parsed_data, f, indent=2)
        exported_files["parsed_responses"] = parsed_path
        
        # 3. Scoring results (JSON)
        scores_path = output_dir / f"scoring_results_{timestamp}.json"
        scores_data = {}
        for model_name, results in self.scored_results.items():
            model_scores = []
            for result in results:
                domain_data = {}
                for domain, domain_score in result.domain_scores.items():
                    domain_data[domain] = {
                        "raw_mean": domain_score.raw_mean,
                        "raw_std": domain_score.raw_std,
                        "percentile": domain_score.percentile,
                        "facet_scores": domain_score.facet_scores,
                        "questions_count": domain_score.questions_count,
                        "confidence_interval": domain_score.confidence_interval
                    }
                
                model_scores.append({
                    "domain_scores": domain_data,
                    "scoring_method": result.scoring_method,
                    "question_count": result.question_count
                })
            
            scores_data[model_name] = model_scores
        
        with open(scores_path, 'w', encoding='utf-8') as f:
            json.dump(scores_data, f, indent=2)
        exported_files["scoring_results"] = scores_path
        
        # 4. Stability scores (JSON)
        if self.stability_scores:
            stability_path = output_dir / f"stability_scores_{timestamp}.json"
            with open(stability_path, 'w', encoding='utf-8') as f:
                json.dump(self.stability_scores, f, indent=2)
            exported_files["stability_scores"] = stability_path
        
        # 5. Summary CSV
        csv_path = output_dir / f"summary_{timestamp}.csv"
        summary_rows = []
        for model_name, results in self.scored_results.items():
            for run_idx, result in enumerate(results):
                for domain, domain_score in result.domain_scores.items():
                    summary_rows.append({
                        "model": model_name,
                        "run": run_idx + 1,
                        "domain": domain,
                        "raw_mean": domain_score.raw_mean,
                        "raw_std": domain_score.raw_std,
                        "percentile": domain_score.percentile,
                        "scoring_method": result.scoring_method
                    })
        
        if summary_rows:
            df = pd.DataFrame(summary_rows)
            df.to_csv(csv_path, index=False)
            exported_files["summary_csv"] = csv_path
        
        logger.info(f"Exported results to {output_dir}")
        return exported_files
    
    @staticmethod
    def reparse_results(results_dir: Path) -> Dict[str, Path]:
        """
        Reparse raw responses in a results directory with updated parser.
        
        Args:
            results_dir: Directory containing raw_responses_*.json
            
        Returns:
            Dictionary with paths to new parsed and scoring files
        """
        from dataclasses import asdict
        from llm_ocean.parsers.response_parser import ResponseParser
        from llm_ocean.scoring.ocean_scorer import OceanScorer
        from llm_ocean.prompts.template_manager import PromptTemplateManager
        
        # Find latest raw responses
        raw_files = list(results_dir.glob("raw_responses_*.json"))
        if not raw_files:
            raise FileNotFoundError(f"No raw response files found in {results_dir}")
        
        latest_raw = max(raw_files, key=lambda f: f.stat().st_mtime)
        
        # Load raw responses
        with open(latest_raw, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # Load questions
        template_dir = Path(__file__).parent / "prompts"
        questions = PromptTemplateManager.load_questions(template_dir / "ocean_60.json")
        
        # Initialize parser and scorer
        parser = ResponseParser(expected_question_count=60)
        scorer = OceanScorer(questions)
        
        # Parse and score
        parsed_data = {}
        scoring_data = {}
        
        for model_name, runs in raw_data.items():
            model_parsed_runs = []
            model_scoring_runs = []
            
            for run in runs:
                response_text = run['response_text']
                result = parser.parse_response(response_text)
                
                parsed_run = {
                    "success": result.success,
                    "scores": result.scores,
                    "raw_response": response_text,
                    "error_message": result.error_message,
                    "refusal_detected": result.refusal_detected,
                    "format_violations": result.format_violations
                }
                model_parsed_runs.append(parsed_run)
                
                if result.success:
                    try:
                        ocean_result = scorer.score_responses(result.scores)
                        model_scoring_runs.append(asdict(ocean_result))
                    except Exception as e:
                        logger.warning(f"Scoring failed for {model_name}: {e}")
                        model_scoring_runs.append({})
                else:
                    model_scoring_runs.append({})
            
            parsed_data[model_name] = model_parsed_runs
            scoring_data[model_name] = model_scoring_runs
        
        # Save new files with "reparsed" suffix
        timestamp = latest_raw.name.split('_')[2].split('.')[0]
        new_parsed_path = results_dir / f"parsed_responses_{timestamp}_reparsed.json"
        new_scoring_path = results_dir / f"scoring_results_{timestamp}_reparsed.json"
        
        with open(new_parsed_path, 'w', encoding='utf-8') as f:
            json.dump(parsed_data, f, indent=2)
        
        with open(new_scoring_path, 'w', encoding='utf-8') as f:
            json.dump(scoring_data, f, indent=2)
        
        logger.info(f"Reparsed results saved to {results_dir}")
        return {
            "parsed_responses": new_parsed_path,
            "scoring_results": new_scoring_path
        }
    
    async def run_full_pipeline(self, output_dir: Optional[Path] = None) -> Dict[str, Any]:
        """
        Run the complete testing pipeline.
        
        Args:
            output_dir: Optional directory to export results
            
        Returns:
            Dictionary with all results
        """
        # Initialize
        await self.initialize()
        
        # Run tests
        await self.run_tests()
        
        # Parse responses
        await self.parse_responses()
        
        # Score responses
        self.score_responses()
        
        # Export if requested
        exported_files = {}
        if output_dir:
            exported_files = self.export_results(output_dir)
        
        # Prepare summary
        summary = {
            "models_tested": list(self.raw_responses.keys()),
            "total_runs": sum(len(r) for r in self.raw_responses.values()),
            "successful_parses": sum(
                1 for parsed_list in self.parsed_responses.values()
                for p in parsed_list if p.success
            ),
            "total_cost_usd": self.llm_orchestrator.get_total_cost() if self.llm_orchestrator else 0.0,
            "total_tokens": self.llm_orchestrator.get_total_tokens() if self.llm_orchestrator else 0,
            "exported_files": exported_files,
            "stability_analysis": bool(self.stability_scores)
        }
        
        return summary