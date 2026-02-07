<div align="center">

# ⚡ CompeteIQ

**AI-Powered Competitive Feature Intelligence for Product Managers**

Know exactly what your competitors have, what you're missing, and what to build next.

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.54+-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-000000?logo=ollama)](https://ollama.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

[Getting Started](#-getting-started) &bull; [How It Works](#-how-it-works) &bull; [Architecture](#-architecture) &bull; [Configuration](#%EF%B8%8F-configuration) &bull; [Contributing](#-contributing)

</div>

---

## What is CompeteIQ?

CompeteIQ is an open-source competitive intelligence tool built for **Product Managers**. Enter your product and up to 3 competitors, and CompeteIQ's AI agents will:

1. **Research** each product's features via live web search
2. **Compare** them in a structured feature matrix
3. **Identify gaps** your product is missing (Critical / Important / Nice-to-Have)
4. **Recommend** what to build next with a prioritized roadmap

All powered by **local LLMs** (via Ollama) so your competitive research stays private.

---

## Key Features

| Feature | Description |
|---------|-------------|
| **Multi-Product Analysis** | Compare your product against 1-3 competitors simultaneously |
| **Live Web Research** | Uses SerpAPI to pull real-time feature data from the web |
| **Feature Extraction** | AI agent extracts and categorizes features from search results |
| **Comparison Matrix** | Side-by-side feature table with Yes/No/Partial ratings |
| **Gap Analysis** | Identifies what competitors have that you don't, ranked by severity |
| **Advantage Detection** | Finds your unique strengths and rates their defensibility |
| **Strategic Roadmap** | Prioritized Build Now / Build Next / Build Later recommendations |
| **Local LLM** | Runs on Ollama - your data never leaves your machine |
| **Streaming UI** | Watch AI responses generate in real-time |

---

## Screenshots

> **Note**: Screenshots coming soon. Run the app locally to see the full UI.

**Sidebar** - Configure your product, competitors, API keys, and model

**Feature Discovery** - Extracted features for each product in expandable sections

**Comparison Matrix** - Feature-by-feature comparison table

**Gap Analysis** - Categorized gaps and unique advantages

**Strategic Recommendations** - Prioritized roadmap with effort/impact ratings

---

## Getting Started

### Prerequisites

- **Python 3.9+**
- **Ollama** installed and running ([Download Ollama](https://ollama.com/download))
- **SerpAPI key** (free tier: 100 searches/month at [serpapi.com](https://serpapi.com))

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/jaytech3/competeiq.git
cd competeiq

# 2. Install dependencies
pip install -r requirements.txt

# 3. Pull an Ollama model (if you haven't already)
ollama pull llama3

# 4. Set up your API key
cp .env.example .env
# Edit .env and add your SERP_API_KEY

# 5. Run the app
streamlit run competeiq.py
```

The app will open at `http://localhost:8501`.

### Quick Start

1. Enter your **SerpAPI key** in the sidebar (or set it in `.env`)
2. Type your **product name** (e.g., "Notion")
3. Add **1-3 competitors** (e.g., "Obsidian", "Roam Research", "Coda")
4. Click **Run Full Analysis**
5. Watch as 4 AI agents research, compare, and strategize

---

## How It Works

CompeteIQ runs a **sequential 5-phase pipeline** where each stage builds on the previous:

```
Phase 1: Web Search
   Search 3 queries per product via SerpAPI
   (features, comparisons, pricing/integrations)
         │
         ▼
Phase 2: Feature Discovery
   AI extracts categorized feature lists per product
         │
         ▼
Phase 3: Comparison Matrix
   AI builds unified feature comparison table
         │
         ▼
Phase 4: Gap Analysis
   AI identifies gaps (Critical/Important/Nice-to-Have)
   and unique advantages (Strong/Moderate/Weak moat)
         │
         ▼
Phase 5: Strategic Recommendations
   AI generates prioritized roadmap
   (Build Now / Build Next / Build Later)
```

### The 4 AI Agents

| Agent | Role | Input | Output |
|-------|------|-------|--------|
| **Feature Researcher** | Extracts features from search data | Web search results | Categorized feature list per product |
| **Comparison Analyst** | Creates unified comparison | All feature lists | Feature matrix (Yes/No/Partial) |
| **Gap Analyst** | Finds gaps & advantages | Matrix + features | Gaps by severity + advantages by moat |
| **Strategy Advisor** | Prioritizes what to build | Gap analysis + matrix | Roadmap: Now/Next/Later |

### Search Strategy

Each product gets **3 targeted searches** (5 results each, deduplicated):

| Query | What It Finds |
|-------|---------------|
| `{product} features list capabilities 2025 2026` | Official feature docs, listicles |
| `{product} vs competitors comparison review` | Comparison articles with feature context |
| `{product} pricing plans integrations platform` | Pricing tiers, integrations, platform support |

**SerpAPI usage**: 3 queries x number of products (max 4) = up to **12 API calls** per analysis.

---

## Architecture

```
competeiq/
├── competeiq.py        # Single-file Streamlit app (all UI, agents, pipeline)
├── requirements.txt    # Python dependencies
├── .env.example        # Template for API keys
├── .env                # Your API keys (git-ignored)
├── .gitignore          # Git ignore rules
├── LICENSE             # MIT License
├── README.md           # This file
└── CONTRIBUTING.md     # Contribution guide
```

### Tech Stack

| Layer | Technology | Why |
|-------|-----------|-----|
| **UI** | [Streamlit](https://streamlit.io) | Rapid Python web apps with streaming support |
| **AI Agents** | [Agno](https://github.com/agno-agi/agno) | Lightweight framework for building AI agents |
| **LLM** | [Ollama](https://ollama.com) | Local LLM inference - private, free, fast on GPU |
| **Web Search** | [SerpAPI](https://serpapi.com) | Reliable Google Search API |
| **Config** | [python-dotenv](https://pypi.org/project/python-dotenv/) | Environment variable management |

### Data Flow

```
User Input (sidebar)
    │
    ├─── my_product: str
    └─── competitors: list[str]  (max 3)
              │
              ▼
    search_product_features()     ← SerpAPI (3 queries per product)
              │
              ▼
    session_state.search_contexts: dict[product → search_text]
              │
              ▼
    Feature Researcher Agent      ← Ollama (runs per product)
              │
              ▼
    session_state.feature_responses: dict[product → markdown]
              │
              ▼
    Comparison Analyst Agent      ← Ollama
              │
              ▼
    session_state.matrix_response: str (markdown table)
              │
              ▼
    Gap Analyst Agent             ← Ollama
              │
              ▼
    session_state.gap_response: str
              │
              ▼
    Strategy Advisor Agent        ← Ollama
              │
              ▼
    session_state.strategy_response: str
```

---

## Configuration

### Environment Variables

Create a `.env` file in the project root (or copy from `.env.example`):

```env
SERP_API_KEY=your_serpapi_key_here
```

### Runtime Configuration (Sidebar)

| Setting | Default | Description |
|---------|---------|-------------|
| SerpAPI Key | from `.env` | Can be overridden in the UI at runtime |
| Ollama Model | `llama3` | Any model you've pulled with `ollama pull` |

### Recommended Models

| Model | Speed | Quality | VRAM |
|-------|-------|---------|------|
| `llama3` | Fast | Good | ~5 GB |
| `llama3.1` | Fast | Better | ~5 GB |
| `mistral` | Fast | Good | ~4 GB |
| `llama3:70b` | Slow | Excellent | ~40 GB |
| `qwen2.5` | Fast | Good | ~5 GB |

---

## Usage Tips

- **First run?** Start with just 1 competitor to test your setup, then scale up
- **Better results?** Use a larger model like `llama3:70b` if you have the VRAM
- **Save SerpAPI calls?** Results are cached in session state - switch tabs freely without re-running
- **CPU-only?** Expect 3-8 minutes for a full analysis. GPU cuts this to under 2 minutes
- **Free SerpAPI tier** gives you 100 searches/month - that's ~8 full analyses (12 searches each)

---

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

Built with Ollama, Streamlit, Agno, and SerpAPI

**If CompeteIQ helps your PM workflow, give it a star!**

</div>
