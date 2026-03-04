"""
LLM OCEAN Benchmark - CLI Entry Point
"""

import argparse
import asyncio
import sys
from pathlib import Path
import json

from llm_ocean.runner import OceanTestRunner
from llm_ocean.config.loader import create_default_config
from llm_ocean.prompts.question_generator import generate_questions


def main():
    parser = argparse.ArgumentParser(
        description="LLM OCEAN Benchmark - Compare personality traits across language models"
    )
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Run OCEAN benchmark")
    run_parser.add_argument(
        "--config", 
        type=Path, 
        default=Path("config.yaml"),
        help="Path to configuration file (default: config.yaml)"
    )
    run_parser.add_argument(
        "--output", 
        type=Path, 
        default=Path("results"),
        help="Output directory for results (default: results/)"
    )
    
    # Config command
    config_parser = subparsers.add_parser("config", help="Configuration utilities")
    config_parser.add_argument(
        "action",
        choices=["generate", "validate"],
        help="Generate a default config or validate existing config"
    )
    config_parser.add_argument(
        "--output",
        type=Path,
        default=Path("config.yaml"),
        help="Output path for generated config (default: config.yaml)"
    )
    
    # Generate questions command
    questions_parser = subparsers.add_parser("generate-questions", help="Generate question inventory")
    questions_parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output path for questions JSON (default: llm_ocean/prompts/ocean_60.json)"
    )
    questions_parser.add_argument(
        "--count",
        type=int,
        default=60,
        choices=[60, 120, 300],
        help="Number of questions to generate (default: 60)"
    )
    
    # Reparse command
    reparse_parser = subparsers.add_parser("reparse", help="Reparse raw responses with updated parser")
    reparse_parser.add_argument(
        "results_dir",
        type=Path,
        help="Directory containing raw_responses_*.json files"
    )
    
    args = parser.parse_args()
    
    if args.command == "run":
        asyncio.run(run_benchmark(args))
    elif args.command == "config":
        handle_config(args)
    elif args.command == "generate-questions":
        generate_questions_command(args)
    elif args.command == "reparse":
        handle_reparse(args)
    else:
        parser.print_help()
        sys.exit(1)


async def run_benchmark(args):
    """Run the benchmark pipeline."""
    config_path = args.config
    output_dir = args.output
    
    if not config_path.exists():
        print(f"Error: Config file not found: {config_path}")
        print("Generate a default config with: python -m llm_ocean config generate")
        sys.exit(1)
    
    print(f"🚀 Starting LLM OCEAN Benchmark")
    print(f"📁 Config: {config_path}")
    print(f"📁 Output: {output_dir}")
    print()
    
    runner = OceanTestRunner(config_path)
    
    try:
        print("🔧 Initializing...")
        await runner.initialize()
        
        print("🧪 Running tests on all LLMs...")
        await runner.run_tests()
        
        print("📊 Parsing responses...")
        await runner.parse_responses()
        
        print("📈 Scoring responses...")
        runner.score_responses()
        
        print("💾 Exporting results...")
        exported = runner.export_results(output_dir)
        
        # Print summary
        print("\n" + "="*50)
        print("✅ Benchmark Complete!")
        print("="*50)
        
        total_cost = runner.llm_orchestrator.get_total_cost() if runner.llm_orchestrator else 0
        total_tokens = runner.llm_orchestrator.get_total_tokens() if runner.llm_orchestrator else 0
        
        print(f"📊 Models tested: {len(runner.raw_responses)}")
        print(f"🔄 Total runs: {sum(len(r) for r in runner.raw_responses.values())}")
        print(f"💰 Estimated cost: ${total_cost:.4f}")
        print(f"🔤 Total tokens: {total_tokens:,}")
        
        # Print domain scores for first run of each model
        print("\n📋 Domain Scores (first run):")
        print("-" * 60)
        for model_name, results in runner.scored_results.items():
            if results:
                result = results[0]
                scores = result.get_domain_means()
                score_str = " ".join([f"{domain}: {mean:.2f}" for domain, mean in scores.items()])
                print(f"{model_name}: {score_str}")
        
        print(f"\n💾 Results exported to:")
        for file_type, file_path in exported.items():
            print(f"  • {file_type}: {file_path}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def handle_config(args):
    """Handle config commands."""
    if args.action == "generate":
        config = create_default_config()
        
        with open(args.output, 'w', encoding='utf-8') as f:
            import yaml
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)
        
        print(f"✅ Generated default config at: {args.output}")
        print("⚠️  Remember to:")
        print("   1. Set OPENROUTER_API_KEY environment variable")
        print("   2. Review and customize the config as needed")
        
    elif args.action == "validate":
        if not args.output.exists():
            print(f"Error: Config file not found: {args.output}")
            sys.exit(1)
        
        try:
            from llm_ocean.config import load_config
            config = load_config(args.output)
            print(f"✅ Config is valid: {len(config.llms)} LLMs configured")
            for llm in config.llms:
                print(f"   • {llm.name} ({llm.model_id})")
            
        except Exception as e:
            print(f"❌ Config validation failed: {e}")
            sys.exit(1)


def generate_questions_command(args):
    """Generate question inventory."""
    if args.count != 60:
        print(f"⚠️  Warning: Only 60 questions are fully supported. Custom scoring will be used.")
    
    if args.output is None:
        args.output = Path(__file__).parent / "prompts" / f"ocean_{args.count}.json"
    
    args.output.parent.mkdir(parents=True, exist_ok=True)
    
    # For now, we only have 60-question generator
    if args.count == 60:
        questions = generate_questions(args.output)
        print(f"✅ Generated {len(questions)} questions at: {args.output}")
    else:
        print(f"❌ {args.count}-question generation not yet implemented")
        print("   Use --count 60 for the default inventory")
        sys.exit(1)


def handle_reparse(args):
    """Handle reparse command."""
    results_dir = args.results_dir
    
    if not results_dir.exists():
        print(f"❌ Results directory not found: {results_dir}")
        sys.exit(1)
    
    print(f"🔄 Reparsing results in {results_dir}")
    
    try:
        from llm_ocean.runner import OceanTestRunner
        result_files = OceanTestRunner.reparse_results(results_dir)
        
        print(f"✅ Successfully reparsed results!")
        print(f"   Parsed responses: {result_files['parsed_responses']}")
        print(f"   Scoring results: {result_files['scoring_results']}")
        
        # Show summary
        with open(result_files['scoring_results'], 'r', encoding='utf-8') as f:
            scoring_data = json.load(f)
        
        successful_models = [k for k, v in scoring_data.items() if v and any(v)]
        print(f"📊 Models with successful scores: {len(successful_models)}/{len(scoring_data)}")
        print(f"   Successful: {', '.join(successful_models)}")
        
        failed_models = [k for k, v in scoring_data.items() if not v or not any(v)]
        if failed_models:
            print(f"   Failed: {', '.join(failed_models)}")
        
    except Exception as e:
        print(f"❌ Error reparsing results: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()