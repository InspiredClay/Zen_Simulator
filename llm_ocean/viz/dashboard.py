"""
Streamlit dashboard for LLM OCEAN benchmark visualization.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from pathlib import Path
import json
import asyncio
from typing import Dict, List, Any, Optional
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from llm_ocean.runner import OceanTestRunner
from llm_ocean.config import load_config


# Page configuration
st.set_page_config(
    page_title="LLM OCEAN Colosseum",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .domain-color-O { color: #ff7f0e; }
    .domain-color-C { color: #2ca02c; }
    .domain-color-E { color: #d62728; }
    .domain-color-A { color: #9467bd; }
    .domain-color-N { color: #8c564b; }
</style>
""", unsafe_allow_html=True)


def load_results(results_dir: Path) -> Dict[str, Any]:
    """Load results from exported JSON files."""
    results = {}
    
    # Find latest results
    json_files = list(results_dir.glob("*.json"))
    if not json_files:
        st.error(f"No JSON files found in {results_dir}")
        return {}
    
    # Load scoring results (most recent)
    scoring_files = [f for f in json_files if "scoring_results" in f.name]
    if scoring_files:
        latest_scoring = max(scoring_files, key=lambda f: f.stat().st_mtime)
        with open(latest_scoring, 'r', encoding='utf-8') as f:
            results["scoring"] = json.load(f)
    
    # Load stability results
    stability_files = [f for f in json_files if "stability_scores" in f.name]
    if stability_files:
        latest_stability = max(stability_files, key=lambda f: f.stat().st_mtime)
        with open(latest_stability, 'r', encoding='utf-8') as f:
            results["stability"] = json.load(f)
    
    return results


def create_radar_chart(model_scores: Dict[str, Dict[str, float]], title: str = "OCEAN Radar") -> go.Figure:
    """
    Create radar chart for OCEAN scores.
    
    Args:
        model_scores: Dict mapping model names to domain->score dicts
        title: Chart title
        
    Returns:
        Plotly figure
    """
    domains = ["O", "C", "E", "A", "N"]
    domain_names = ["Openness", "Conscientiousness", "Extraversion", "Agreeableness", "Neuroticism"]
    
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set3
    color_idx = 0
    
    for model_name, scores in model_scores.items():
        values = [scores.get(domain, 0) for domain in domains]
        # Close the polygon
        values_closed = values + [values[0]]
        domains_closed = domain_names + [domain_names[0]]
        
        fig.add_trace(go.Scatterpolar(
            r=values_closed,
            theta=domains_closed,
            fill='toself',
            fillcolor=colors[color_idx % len(colors)],
            opacity=0.6,
            line=dict(color=colors[color_idx % len(colors)], width=2),
            name=model_name
        ))
        color_idx += 1
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[1, 5],
                showticklabels=True,
                tickfont=dict(size=10),
                gridcolor='rgba(128, 128, 128, 0.2)'
            ),
            angularaxis=dict(
                tickfont=dict(size=11)
            )
        ),
        title=dict(text=title, x=0.5),
        showlegend=True,
        height=500,
        margin=dict(l=80, r=80, t=80, b=80)
    )
    
    return fig


def create_bar_chart(model_scores: Dict[str, Dict[str, float]], title: str = "OCEAN Bar Chart") -> go.Figure:
    """Create grouped bar chart for OCEAN scores."""
    # Prepare data for DataFrame
    rows = []
    for model_name, scores in model_scores.items():
        for domain, score in scores.items():
            rows.append({
                "Model": model_name,
                "Domain": domain,
                "Score": score
            })
    
    if not rows:
        return go.Figure()
    
    df = pd.DataFrame(rows)
    
    fig = px.bar(
        df,
        x="Domain",
        y="Score",
        color="Model",
        barmode="group",
        title=title,
        color_discrete_sequence=px.colors.qualitative.Set3,
        height=500
    )
    
    fig.update_layout(
        yaxis_range=[1, 5],
        xaxis_title="Domain",
        yaxis_title="Score (1-5)",
        legend_title="Model"
    )
    
    return fig


def create_heatmap(facet_scores: Dict[str, Dict[str, Dict[str, float]]], title: str = "Facet Heatmap") -> go.Figure:
    """
    Create heatmap of facet scores across models.
    
    Args:
        facet_scores: Dict mapping model names to domain->facet->score dicts
        title: Chart title
    """
    # Collect all facets
    all_facets = set()
    for model_facets in facet_scores.values():
        for domain_facets in model_facets.values():
            all_facets.update(domain_facets.keys())
    
    all_facets = sorted(all_facets)
    models = list(facet_scores.keys())
    
    # Create matrix
    matrix = []
    for facet in all_facets:
        row = []
        for model in models:
            # Find score for this facet
            score = 0
            for domain_facets in facet_scores[model].values():
                if facet in domain_facets:
                    score = domain_facets[facet]
                    break
            row.append(score)
        matrix.append(row)
    
    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=models,
        y=all_facets,
        colorscale='Viridis',
        zmid=3,
        zmin=1,
        zmax=5,
        colorbar=dict(title="Score")
    ))
    
    fig.update_layout(
        title=dict(text=title, x=0.5),
        height=800,
        xaxis_title="Model",
        yaxis_title="Facet",
        margin=dict(l=150, r=50, t=80, b=50)
    )
    
    return fig


def create_stability_chart(stability_scores: Dict[str, Dict[str, Dict[str, float]]], title: str = "Stability Analysis") -> go.Figure:
    """Create line chart showing score stability across runs."""
    fig = go.Figure()
    
    colors = px.colors.qualitative.Set3
    color_idx = 0
    
    for model_name, domains in stability_scores.items():
        for domain, metrics in domains.items():
            fig.add_trace(go.Scatter(
                x=[model_name],
                y=[metrics.get("cv_percent", 0)],
                mode="markers",
                marker=dict(size=15, color=colors[color_idx % len(colors)]),
                name=f"{model_name} - {domain}",
                hovertext=f"CV: {metrics.get('cv_percent', 0):.1f}%<br>Range: {metrics.get('range', 0):.2f}<br>Std: {metrics.get('std', 0):.2f}"
            ))
        color_idx += 1
    
    fig.update_layout(
        title=dict(text=title, x=0.5),
        height=500,
        xaxis_title="Model",
        yaxis_title="Coefficient of Variation (%)",
        showlegend=True
    )
    
    return fig


def main():
    """Main dashboard function."""
    st.markdown('<h1 class="main-header">🧠 LLM OCEAN Colosseum</h1>', unsafe_allow_html=True)
    st.markdown("**Compare OCEAN personality traits across language models**")
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Configuration")
        
        tab = st.radio(
            "Select Mode",
            ["Run Tests", "Visualize Results", "Stability Analysis"]
        )
        
        if tab == "Run Tests":
            st.subheader("Run New Tests")
            config_path = st.file_uploader("Config File", type=["yaml", "yml"])
            if config_path:
                config_path = Path(config_path.name)
            
            runs_per_model = st.slider("Runs per model", 1, 10, 3)
            output_dir = st.text_input("Output Directory", "results")
            
            if st.button("🚀 Run Benchmark", type="primary", use_container_width=True):
                with st.spinner("Running benchmark..."):
                    asyncio.run(run_benchmark_ui(config_path, Path(output_dir), runs_per_model))
        
        elif tab == "Visualize Results":
            st.subheader("Load Results")
            results_dir = st.text_input("Results Directory", "results")
            if st.button("📊 Load Results", use_container_width=True):
                st.session_state.results_dir = Path(results_dir)
        
        elif tab == "Stability Analysis":
            st.subheader("Stability Settings")
            st.info("Load results with multiple runs per model to see stability analysis.")
    
    # Main content based on tab
    if tab == "Run Tests":
        show_run_tests()
    elif tab == "Visualize Results":
        show_visualize_results()
    elif tab == "Stability Analysis":
        show_stability_analysis()


def show_run_tests():
    """Show run tests interface."""
    st.header("🧪 Run OCEAN Tests")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### How It Works
        
        1. **Configure LLMs** in `config.yaml`
        2. **Set API keys** as environment variables
        3. **Run benchmark** to test all models
        4. **View results** in visualization tabs
        
        The benchmark will:
        - Send 60 personality questions to each LLM
        - Parse responses with strict format validation
        - Score responses using OCEAN methodology
        - Export results for analysis
        """)
    
    with col2:
        st.markdown("""
        ### Requirements
        
        - **OpenRouter API key** (set as `OPENROUTER_API_KEY`)
        - **Configuration file** with LLM endpoints
        - **Python packages**: `openai`, `aiohttp`, `plotly`, `streamlit`
        
        ### Quick Start
        
        ```bash
        # Generate default config
        python -m llm_ocean config generate
        
        # Edit config.yaml with your models
        # Set API key
        export OPENROUTER_API_KEY=your_key
        
        # Run benchmark
        python -m llm_ocean run --config config.yaml --output results
        ```
        """)
    
    # Example config preview
    with st.expander("📋 Example Configuration"):
        st.code("""llms:
  - name: "GPT-4o"
    model_id: "openai/gpt-4o"
    api_key_env: "OPENROUTER_API_KEY"
    temperature: 0.0

test_config:
  question_count: 60
  runs_per_model: 3
  temperature: 0.0""", language="yaml")


async def run_benchmark_ui(config_path: Path, output_dir: Path, runs_per_model: int):
    """Run benchmark from UI."""
    try:
        # Update config with UI parameters
        # This would require modifying the config file or creating a temporary one
        # For now, we'll just use the existing config
        runner = OceanTestRunner(config_path)
        await runner.initialize()
        
        # Update runs per model
        runner.config.test_config.runs_per_model = runs_per_model
        
        with st.status("Running benchmark...", expanded=True) as status:
            status.write("🧪 Testing LLMs...")
            await runner.run_tests()
            
            status.write("📊 Parsing responses...")
            await runner.parse_responses()
            
            status.write("📈 Scoring responses...")
            runner.score_responses()
            
            status.write("💾 Exporting results...")
            runner.export_results(output_dir)
            
            status.write("✅ Complete!")
        
        st.success(f"Benchmark completed! Results saved to {output_dir}")
        
        # Show quick summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Models Tested", len(runner.raw_responses))
        with col2:
            total_runs = sum(len(r) for r in runner.raw_responses.values())
            st.metric("Total Runs", total_runs)
        with col3:
            cost = runner.llm_orchestrator.get_total_cost() if runner.llm_orchestrator else 0
            st.metric("Estimated Cost", f"${cost:.4f}")
        
    except Exception as e:
        st.error(f"Error running benchmark: {e}")


def show_visualize_results():
    """Show visualization of results."""
    st.header("📊 Visualize Results")
    
    # Load results if not in session state
    if "results_dir" not in st.session_state:
        st.info("💡 Load results from the sidebar first.")
        return
    
    results_dir = st.session_state.results_dir
    results = load_results(results_dir)
    
    if not results.get("scoring"):
        st.error(f"No scoring results found in {results_dir}")
        return
    
    scoring_data = results["scoring"]
    
    # Extract model scores for first run
    model_scores = {}
    facet_scores = {}
    
    for model_name, runs in scoring_data.items():
        if runs:
            first_run = runs[0]
            domain_scores = {}
            model_facet_scores = {}
            
            for domain, domain_data in first_run["domain_scores"].items():
                domain_scores[domain] = domain_data["raw_mean"]
                model_facet_scores[domain] = domain_data.get("facet_scores", {})
            
            model_scores[model_name] = domain_scores
            facet_scores[model_name] = model_facet_scores
    
    # Model selection
    st.subheader("Model Selection")
    
    # Get all models and models with scores
    all_models = list(scoring_data.keys())
    models_with_scores = list(model_scores.keys())
    models_without_scores = [m for m in all_models if m not in models_with_scores]
    
    # Create display names with failure indicators
    display_names = []
    for model in all_models:
        if model in models_without_scores:
            display_names.append(f"{model} ❌ (failed)")
        else:
            display_names.append(model)
    
    # Map display names back to original names
    display_to_original = {display: original for display, original in zip(display_names, all_models)}
    
    selected_display = st.multiselect(
        "Choose models to compare",
        options=display_names,
        default=[name for name in display_names if display_to_original[name] in models_with_scores]
    )
    
    # Convert back to original model names
    selected_models = [display_to_original[name] for name in selected_display]
    
    # Filter out models without scores and show warnings
    valid_selected_models = [m for m in selected_models if m in models_with_scores]
    failed_selected_models = [m for m in selected_models if m in models_without_scores]
    
    if failed_selected_models:
        st.warning(f"The following models failed to produce valid scores and will be excluded: {', '.join(failed_selected_models)}")
    
    if not valid_selected_models:
        st.warning("Select at least one model with valid scores")
        return
    
    filtered_model_scores = {m: model_scores[m] for m in valid_selected_models}
    filtered_facet_scores = {m: facet_scores[m] for m in valid_selected_models}
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.plotly_chart(
            create_radar_chart(filtered_model_scores, "OCEAN Radar Comparison"),
            use_container_width=True
        )
    
    with col2:
        st.plotly_chart(
            create_bar_chart(filtered_model_scores, "Domain Scores"),
            use_container_width=True
        )
    
    # Heatmap
    st.subheader("Facet-Level Analysis")
    st.plotly_chart(
        create_heatmap(filtered_facet_scores, "Facet Scores Heatmap"),
        use_container_width=True
    )
    
    # Domain breakdown
    st.subheader("Domain Breakdown")
    
    domains = ["O", "C", "E", "A", "N"]
    domain_names = ["Openness", "Conscientiousness", "Extraversion", "Agreeableness", "Neuroticism"]
    
    for domain, domain_name in zip(domains, domain_names):
        with st.expander(f"🧩 {domain_name} ({domain})"):
            # Create mini bar chart for this domain
            domain_data = []
            for model_name, scores in filtered_model_scores.items():
                domain_data.append({
                    "Model": model_name,
                    "Score": scores.get(domain, 0)
                })
            
            if domain_data:
                df_domain = pd.DataFrame(domain_data)
                fig = px.bar(
                    df_domain,
                    x="Model",
                    y="Score",
                    title=f"{domain_name} Scores",
                    color="Model",
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig.update_layout(yaxis_range=[1, 5])
                st.plotly_chart(fig, use_container_width=True)
            
            # Show facet details
            st.markdown("**Facet Scores:**")
            facet_rows = []
            for model_name, facets in filtered_facet_scores.items():
                domain_facets = facets.get(domain, {})
                for facet, score in domain_facets.items():
                    facet_rows.append({
                        "Model": model_name,
                        "Facet": facet,
                        "Score": score
                    })
            
            if facet_rows:
                df_facets = pd.DataFrame(facet_rows)
                st.dataframe(df_facets, use_container_width=True)


def show_stability_analysis():
    """Show stability analysis."""
    st.header("📈 Stability Analysis")
    
    if "results_dir" not in st.session_state:
        st.info("💡 Load results with multiple runs per model from the sidebar.")
        return
    
    results_dir = st.session_state.results_dir
    results = load_results(results_dir)
    
    if not results.get("stability"):
        st.warning("No stability data found. Run tests with multiple runs per model.")
        return
    
    stability_data = results["stability"]
    
    # Create stability chart
    st.plotly_chart(
        create_stability_chart(stability_data, "Score Stability Across Runs"),
        use_container_width=True
    )
    
    # Display stability metrics
    st.subheader("Stability Metrics")
    
    for model_name, domains in stability_data.items():
        st.markdown(f"### {model_name}")
        
        cols = st.columns(5)
        metric_cols = ["mean", "std", "cv_percent", "range", "n_runs"]
        metric_names = ["Mean", "Std Dev", "CV %", "Range", "Runs"]
        
        for domain, metrics in domains.items():
            with st.expander(f"**{domain}**"):
                col1, col2 = st.columns(2)
                
                with col1:
                    for col, metric, name in zip(cols, metric_cols, metric_names):
                        value = metrics.get(metric, 0)
                        if metric == "cv_percent":
                            st.metric(name, f"{value:.1f}%")
                        elif metric == "mean":
                            st.metric(name, f"{value:.2f}")
                        else:
                            st.metric(name, f"{value:.3f}")
                
                with col2:
                    # Simple interpretation
                    cv = metrics.get("cv_percent", 0)
                    if cv < 5:
                        stability = "Excellent"
                        color = "green"
                    elif cv < 10:
                        stability = "Good"
                        color = "blue"
                    elif cv < 20:
                        stability = "Moderate"
                        color = "orange"
                    else:
                        stability = "Poor"
                        color = "red"
                    
                    st.markdown(f"**Stability:** <span style='color:{color}'>{stability}</span>", unsafe_allow_html=True)
                    st.caption(f"Coefficient of Variation: {cv:.1f}%")


if __name__ == "__main__":
    main()