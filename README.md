# Zen Simulator

A collection of Streamlit apps for life/relocation discovery and LLM benchmarking, powered by OpenRouter.

---

## Prerequisites

- **Python 3.8+**
- An **OpenRouter** API key ([openrouter.ai](https://openrouter.ai))

---

## Setup

### 1. Clone the repo (if needed)

```bash
git clone <your-repo-url>
cd Zen_Simulator
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate   # On Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment variables

Create a `.env` file in the project root with your OpenRouter API key:

```bash
OPENROUTER_API_KEY=your_api_key_here
```

> Get your key at [OpenRouter Keys](https://openrouter.ai/keys). Some apps work in demo mode without a key; others require it.

---

## How to run

All apps are Streamlit UIs. From the project root (with your venv active):

| App | Command | Description |
|-----|---------|-------------|
| **Life Simulator** | `streamlit run life_simulator.py` | Relocation discovery & "day in the life" simulation (Japan-focused demo) |
| **Life Simulator 2** | `streamlit run life_simulator2.py` | Alternate flow with model comparison arena |
| **LLM Colosseum** | `streamlit run llm_colosseum.py` | Benchmark multiple LLMs on the same prompts |
| **Pathfinder Radar** | `streamlit run pathfinder_radar_v3.py` | Radar-chart LLM benchmarking (recommended radar version) |
| **LLM OCEAN Benchmark** | `streamlit run llm_ocean/viz/dashboard.py` | Compare OCEAN personality traits across LLMs (new) |

**Example:**

```bash
streamlit run life_simulator.py
```

Your browser will open at `http://localhost:8501`. Use the Streamlit sidebar to switch pages (when available).

---

## LLM OCEAN Benchmark

A specialized benchmark for comparing OCEAN (Big Five) personality traits across language models. Uses 60 questions from IPIP-NEO inventory with strict prompt constraints to prevent refusals.

### Features

- **Multi-LLM Comparison**: Test up to 10 LLMs concurrently via OpenRouter
- **Strict Format Enforcement**: Delimiters and regex parsing prevent malformed responses
- **Custom Scoring**: Raw domain scores for 60 questions, library integration for 120/300 questions
- **Visualization**: Radar charts, bar charts, facet heatmaps, stability analysis
- **Cost Tracking**: Estimate token usage and API costs per model

### Quick Start

```bash
# Generate default configuration
python -m llm_ocean config generate

# Edit config.yaml with your preferred LLMs
# Set OpenRouter API key
export OPENROUTER_API_KEY=your_key_here

# Run benchmark
python -m llm_ocean run --config config.yaml --output results

# Launch visualization dashboard
streamlit run llm_ocean/viz/dashboard.py
```

### CLI Commands

```bash
# Generate a default configuration file
python -m llm_ocean config generate

# Run a benchmark with a configuration file
python -m llm_ocean run --config config.yaml --output results

# Reparse existing raw results with updated parser (e.g., after parser improvements)
python -m llm_ocean reparse --raw-file raw_responses.json --output results_reparsed

# View help for all commands
python -m llm_ocean --help
```

### 60-Question Selection Rationale

The benchmark uses 60 questions selected from the IPIP-NEO-120 inventory:
- **Balanced sampling**: 2 questions per facet × 30 facets = 60 questions
- **Domain coverage**: 12 questions per Big Five domain (O, C, E, A, N)
- **Reverse scoring**: Each facet pair includes one reverse-scored item
- **Representative**: Maintains psychometric properties while reducing test length

---



## Project structure

```
Zen_Simulator/
├── .env                    # Your API keys (create this; do not commit)
├── .streamlit/
│   └── config.toml        # Streamlit server/browser settings
├── config.yaml.example    # Example configuration for LLM OCEAN benchmark
├── requirements.txt       # Python dependencies
├── life_simulator.py      # Main life/relocation simulator
├── life_simulator2.py     # Simulator with model comparison
├── llm_colosseum.py       # LLM benchmark (table view)
├── pathfinder_radar*.py   # LLM benchmark (radar charts; v3 is latest)
├── llm_ocean/             # LLM OCEAN benchmark module
│   ├── config/           # Configuration models and loading
│   ├── llm_client/       # Async LLM API client with retry logic
│   ├── prompts/          # Question inventory and template management
│   ├── parsers/          # Response parsing and validation
│   ├── scoring/          # OCEAN scoring algorithms
│   ├── viz/              # Streamlit dashboard and visualizations
│   ├── __init__.py
│   ├── __main__.py       # CLI entry point
│   └── runner.py         # Main orchestration logic
└── README.md              # This file
```

---

## Troubleshooting

- **“OPENROUTER_API_KEY not found”**  
  Add `OPENROUTER_API_KEY=...` to a `.env` file in the project root, or export it in your shell.

- **Port already in use**  
  Run with a different port:  
  `streamlit run life_simulator.py --server.port 8502`

- **Missing dependencies**  
  Ensure the venv is activated and run:  
  `pip install -r requirements.txt`
