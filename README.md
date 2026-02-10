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
| **Life Simulator** | `streamlit run life_simulator.py` | Relocation discovery & “day in the life” simulation (Japan-focused demo) |
| **Life Simulator 2** | `streamlit run life_simulator2.py` | Alternate flow with model comparison arena |
| **LLM Colosseum** | `streamlit run llm_colosseum.py` | Benchmark multiple LLMs on the same prompts |
| **Pathfinder Radar** | `streamlit run pathfinder_radar_v3.py` | Radar-chart LLM benchmarking (recommended radar version) |

**Example:**

```bash
streamlit run life_simulator.py
```

Your browser will open at `http://localhost:8501`. Use the Streamlit sidebar to switch pages (when available).

---

## Project structure

```
Zen_Simulator/
├── .env                    # Your API keys (create this; do not commit)
├── .streamlit/
│   └── config.toml        # Streamlit server/browser settings
├── requirements.txt       # Python dependencies
├── life_simulator.py      # Main life/relocation simulator
├── life_simulator2.py     # Simulator with model comparison
├── llm_colosseum.py       # LLM benchmark (table view)
├── pathfinder_radar*.py   # LLM benchmark (radar charts; v3 is latest)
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
