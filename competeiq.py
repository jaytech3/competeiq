import json
import streamlit as st
from agno.agent import Agent
from agno.models.ollama import Ollama
from dotenv import load_dotenv
from textwrap import dedent
import os

try:
    import serpapi
except ImportError:
    st.error("Please install google-search-results: pip install google-search-results")
    st.stop()

# Page Configuration
st.set_page_config(
    page_title="CompeteIQ - Competitive Intelligence",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load Environment Variables
load_dotenv()

# ============ API KEY MANAGEMENT ============
st.sidebar.header("🔑 API Configuration")
with st.sidebar.container():
    serpapi_key = st.text_input(
        "SerpAPI Key",
        type="password",
        value=os.getenv("SERP_API_KEY", ""),
        help="Required for web search (free at serpapi.com)",
    )

if serpapi_key:
    os.environ["SERP_API_KEY"] = serpapi_key

# ============ OLLAMA MODEL CONFIG ============
st.sidebar.header("🤖 Model Configuration")
ollama_model = st.sidebar.text_input(
    "Ollama Model",
    value="llama3",
    help="The Ollama model to use (must be pulled already)",
)

# ============ PRODUCT INPUTS ============
st.sidebar.header("📦 Products to Analyze")
my_product = st.sidebar.text_input(
    "Your Product",
    placeholder="e.g., Notion",
    help="The product you want to analyze",
)
competitors_text = st.sidebar.text_area(
    "Competitor Products",
    placeholder="Enter 1-3 competitor names, one per line\ne.g.,\nObsidian\nRoam Research\nCoda",
    help="One competitor per line (max 3)",
)

# Parse competitors
competitors = [c.strip() for c in competitors_text.strip().split("\n") if c.strip()]
competitors = competitors[:3]  # Cap at 3

all_products = [my_product] + competitors if my_product else []

run_analysis = st.sidebar.button(
    "🚀 Run Full Analysis",
    type="primary",
    use_container_width=True,
    disabled=not my_product,
)


# ============ SEARCH HELPERS ============
def search_google(query: str, api_key: str, num_results: int = 5) -> list:
    """Search Google via SerpAPI and return list of result dicts."""
    try:
        params = {"q": query, "api_key": api_key, "num": num_results}
        search = serpapi.GoogleSearch(params)
        results = search.get_dict()
        organic = results.get("organic_results", [])
        return [
            {
                "title": r.get("title", ""),
                "snippet": r.get("snippet", ""),
                "link": r.get("link", ""),
            }
            for r in organic[:num_results]
        ]
    except Exception as e:
        return [{"title": "Error", "snippet": str(e), "link": ""}]


def format_results(results: list) -> str:
    """Format search results into compact text for the LLM."""
    parts = []
    for i, r in enumerate(results, 1):
        parts.append(f"{i}. {r['title']}: {r['snippet']} ({r['link']})")
    return "\n".join(parts)


def get_feature_search_queries(product_name: str) -> list:
    """Return 3 targeted search queries for extracting product features."""
    return [
        f"{product_name} features list capabilities 2025 2026",
        f"{product_name} vs competitors comparison review",
        f"{product_name} pricing plans integrations platform",
    ]


def search_product_features(product_name: str, api_key: str) -> str:
    """Run 3 searches per product, deduplicate by URL, return formatted context."""
    all_results = []
    for query in get_feature_search_queries(product_name):
        results = search_google(query, api_key, num_results=5)
        all_results.extend(results)
    # Deduplicate by link
    seen_links = set()
    unique_results = []
    for r in all_results:
        if r["link"] and r["link"] not in seen_links:
            seen_links.add(r["link"])
            unique_results.append(r)
    return format_results(unique_results)


# ============ AGENT FACTORY ============
def make_agent(name: str, instructions: str) -> Agent:
    return Agent(
        name=name,
        instructions=instructions,
        model=Ollama(id=ollama_model),
        markdown=True,
    )


# ============ STREAMING HELPER ============
def stream_agent_response(agent: Agent, prompt: str, container) -> str:
    """Stream an agent's response into a Streamlit container. Returns full text."""
    full_response = ""
    for chunk in agent.run(prompt, stream=True):
        if hasattr(chunk, "content") and chunk.content:
            full_response += chunk.content
            container.markdown(full_response + "▌")
    container.markdown(full_response)
    return full_response


# ============ SESSION STATE INIT ============
if "stored_my_product" not in st.session_state:
    st.session_state.stored_my_product = ""
if "stored_competitors" not in st.session_state:
    st.session_state.stored_competitors = []
if "search_contexts" not in st.session_state:
    st.session_state.search_contexts = {}
if "feature_responses" not in st.session_state:
    st.session_state.feature_responses = {}
if "matrix_response" not in st.session_state:
    st.session_state.matrix_response = None
if "gap_response" not in st.session_state:
    st.session_state.gap_response = None
if "strategy_response" not in st.session_state:
    st.session_state.strategy_response = None
if "analysis_phase" not in st.session_state:
    st.session_state.analysis_phase = "idle"


def clear_analysis_state():
    """Reset all analysis data when inputs change."""
    st.session_state.search_contexts = {}
    st.session_state.feature_responses = {}
    st.session_state.matrix_response = None
    st.session_state.gap_response = None
    st.session_state.strategy_response = None
    st.session_state.analysis_phase = "idle"


# ============ UI HEADER ============
st.title("⚡ CompeteIQ")
st.markdown("*AI-powered competitive feature intelligence for Product Managers*")
st.markdown("*Powered by Ollama (local LLM) + SerpAPI (web search)*")
st.divider()

# ============ PRODUCT SUMMARY BAR ============
if all_products:
    cols = st.columns(len(all_products))
    for i, product in enumerate(all_products):
        with cols[i]:
            label = "Your Product" if i == 0 else f"Competitor {i}"
            phase = st.session_state.analysis_phase
            if product in st.session_state.feature_responses:
                st.success(f"**{label}**: {product} ✓")
            elif phase != "idle":
                st.info(f"**{label}**: {product} ⏳")
            else:
                st.info(f"**{label}**: {product}")

# ============ ANALYSIS TABS ============
analysis_tabs = st.tabs([
    "🔎 Feature Discovery",
    "📊 Comparison Matrix",
    "🎯 Gap Analysis & Advantages",
    "🗺️ Strategic Recommendations",
])

# ============ AGENT PROMPTS ============
FEATURE_RESEARCHER_INSTRUCTIONS = dedent("""\
    You are a product feature extraction specialist. Your job is to analyze web search
    data about a software product and extract a comprehensive, structured list of its features.

    Rules:
    - Base your analysis ONLY on the provided search data. Do not fabricate features.
    - Extract concrete, specific features (not vague marketing claims).
    - Categorize features into logical groups (e.g., Core Functionality, Integrations,
      AI/ML Capabilities, Security, Pricing, Platform Support, Collaboration, Analytics).
    - For each feature, note if search evidence is strong (explicitly mentioned) or inferred.
    - Be thorough -- extract every distinct feature mentioned, even minor ones.
""")

COMPARISON_ANALYST_INSTRUCTIONS = dedent("""\
    You are a product comparison matrix specialist for Product Managers. Your job is to take
    feature lists from multiple products and create a clear, comprehensive comparison matrix.

    Rules:
    - Base your analysis ONLY on the feature data provided. Do not add features not in the data.
    - Create a unified feature taxonomy that normalizes feature names across products.
    - Use a Markdown table with products as columns and features as rows.
    - Mark each cell as: Yes, Partial, No, or Unknown.
    - Group rows by feature category.
    - Highlight rows where products differ -- these are the interesting gaps.
    - Be precise and factual.
""")

GAP_ANALYST_INSTRUCTIONS = dedent("""\
    You are a competitive gap analysis expert for Product Managers. Your job is to analyze
    a feature comparison and identify: (1) feature gaps where competitors have capabilities
    the target product lacks, and (2) unique advantages the target product has.

    Rules:
    - Base your analysis ONLY on the comparison data provided.
    - Clearly separate GAPS from ADVANTAGES.
    - For each gap, assess severity: Critical (all competitors have it), Important (most have it),
      Nice-to-Have (only one has it).
    - For each advantage, assess defensibility: Strong Moat, Moderate, or Weak.
    - Be specific about which competitors have which features.
    - Quantify where possible (e.g., "3 out of 3 competitors offer this").
""")

STRATEGY_ADVISOR_INSTRUCTIONS = dedent("""\
    You are a product strategy advisor who helps Product Managers decide what to build next.
    You take gap analysis data and produce a prioritized, actionable roadmap.

    Rules:
    - Base recommendations ONLY on the provided gap and advantage data.
    - Prioritize using Impact vs. Effort framework.
    - For each recommendation: what to build, why it matters, effort (Low/Medium/High),
      and timeline (Now/Next/Later).
    - "Now" = critical gaps, table stakes. "Next" = important, improves competitiveness.
      "Later" = nice-to-haves, long-term bets.
    - Also recommend which existing advantages to double down on.
    - Limit to 8-12 total recommendations to keep it actionable.
""")

# ============ PIPELINE EXECUTION ============
if run_analysis:
    if not serpapi_key:
        st.sidebar.error("⚠️ Please enter your SerpAPI key first.")
    elif not my_product:
        st.sidebar.error("⚠️ Please enter your product name.")
    else:
        # Check if inputs changed, clear old results
        if (my_product != st.session_state.stored_my_product or
                competitors != st.session_state.stored_competitors):
            clear_analysis_state()
        st.session_state.stored_my_product = my_product
        st.session_state.stored_competitors = competitors

        total_searches = len(all_products) * 3

        # ---- PHASE 1: SEARCH ----
        st.session_state.analysis_phase = "searching"
        with st.status(f"🔍 Searching for feature data across {len(all_products)} products...", expanded=True) as status:
            for i, product in enumerate(all_products):
                st.write(f"Searching: **{product}** ({i+1}/{len(all_products)})")
                context = search_product_features(product, serpapi_key)
                st.session_state.search_contexts[product] = context
            status.update(label=f"✅ Search complete. Used {total_searches} SerpAPI queries.", state="complete")

        # ---- PHASE 2: FEATURE DISCOVERY ----
        st.session_state.analysis_phase = "features"
        with analysis_tabs[0]:
            st.subheader("Extracting features for each product...")
            feature_agent = make_agent("Feature Researcher", FEATURE_RESEARCHER_INSTRUCTIONS)

            for product in all_products:
                is_mine = (product == my_product)
                label = f"{product} {'(Your Product)' if is_mine else '(Competitor)'}"
                with st.expander(label, expanded=is_mine):
                    context = st.session_state.search_contexts.get(product, "")
                    prompt = (
                        f"Extract all features of {product} from the following search data.\n\n"
                        f"SEARCH DATA:\n{context}\n\n"
                        f"Output format:\n"
                        f"# {product} - Feature List\n\n"
                        f"## [Category Name]\n"
                        f"- **[Feature Name]**: [Brief description] (Evidence: strong/inferred)\n\n"
                        f"[Continue for all categories]\n\n"
                        f"End with:\n"
                        f"## Summary\n"
                        f"- Total features identified: [count]\n"
                        f"- Strongest feature areas: [list top 3 categories]"
                    )
                    output_container = st.empty()
                    response = stream_agent_response(feature_agent, prompt, output_container)
                    st.session_state.feature_responses[product] = response

        # ---- PHASE 3: COMPARISON MATRIX ----
        if competitors:
            st.session_state.analysis_phase = "matrix"
            with analysis_tabs[1]:
                st.subheader("Building comparison matrix...")
                comparison_agent = make_agent("Comparison Analyst", COMPARISON_ANALYST_INSTRUCTIONS)

                # Build combined feature data
                feature_data_parts = []
                for product in all_products:
                    feature_data_parts.append(
                        f"--- {product} ---\n{st.session_state.feature_responses.get(product, 'No data')}"
                    )
                combined_features = "\n\n".join(feature_data_parts)
                competitor_list = ", ".join(competitors)

                prompt = (
                    f"Create a feature comparison matrix for these products.\n\n"
                    f"YOUR PRODUCT: {my_product}\n"
                    f"COMPETITORS: {competitor_list}\n\n"
                    f"FEATURE DATA:\n{combined_features}\n\n"
                    f"Output a comprehensive Markdown comparison table:\n"
                    f"# Feature Comparison Matrix\n\n"
                    f"## [Category]\n"
                    f"| Feature | {my_product} | {' | '.join(competitors)} |\n"
                    f"|---------|{'|'.join([':---:'] * (1 + len(competitors)))}|\n"
                    f"| [Feature] | Yes/No/Partial | ... |\n\n"
                    f"[Repeat for each category]\n\n"
                    f"## Key Differences Summary\n"
                    f"- List the top 5-7 most significant differentiators."
                )
                output_container = st.empty()
                matrix_result = stream_agent_response(comparison_agent, prompt, output_container)
                st.session_state.matrix_response = matrix_result

            # ---- PHASE 4: GAP ANALYSIS ----
            st.session_state.analysis_phase = "gaps"
            with analysis_tabs[2]:
                st.subheader("Analyzing gaps and advantages...")
                gap_agent = make_agent("Gap Analyst", GAP_ANALYST_INSTRUCTIONS)

                prompt = (
                    f"Analyze feature gaps and advantages for {my_product} versus its competitors.\n\n"
                    f"COMPARISON MATRIX:\n{st.session_state.matrix_response}\n\n"
                    f"FEATURE DATA FOR CONTEXT:\n{combined_features}\n\n"
                    f"Output:\n"
                    f"# Gap Analysis: {my_product}\n\n"
                    f"## Feature Gaps (What Competitors Have That You Don't)\n\n"
                    f"### Critical Gaps\n"
                    f"| Gap | Who Has It | Impact | Notes |\n"
                    f"|-----|-----------|--------|-------|\n\n"
                    f"### Important Gaps\n"
                    f"| Gap | Who Has It | Impact | Notes |\n"
                    f"|-----|-----------|--------|-------|\n\n"
                    f"### Nice-to-Have Gaps\n"
                    f"| Gap | Who Has It | Impact | Notes |\n"
                    f"|-----|-----------|--------|-------|\n\n"
                    f"## Your Unique Advantages\n"
                    f"| Advantage | Defensibility | Competitors Lacking It | Strategic Value |\n"
                    f"|-----------|--------------|----------------------|------------------|\n\n"
                    f"## Competitive Position Summary\n"
                    f"[2-3 sentence assessment of overall competitive standing]"
                )
                output_container = st.empty()
                gap_result = stream_agent_response(gap_agent, prompt, output_container)
                st.session_state.gap_response = gap_result

            # ---- PHASE 5: STRATEGIC RECOMMENDATIONS ----
            st.session_state.analysis_phase = "strategy"
            with analysis_tabs[3]:
                st.subheader("Generating strategic recommendations...")
                strategy_agent = make_agent("Strategy Advisor", STRATEGY_ADVISOR_INSTRUCTIONS)

                prompt = (
                    f"Based on the competitive gap analysis, provide strategic recommendations for {my_product}.\n\n"
                    f"GAP ANALYSIS:\n{st.session_state.gap_response}\n\n"
                    f"COMPARISON MATRIX:\n{st.session_state.matrix_response}\n\n"
                    f"Output:\n"
                    f"# Strategic Recommendations: {my_product}\n\n"
                    f"## Priority Roadmap\n\n"
                    f"### 🔴 Build Now (Critical - Next 1-3 Months)\n"
                    f"| # | Recommendation | Why | Effort | Expected Impact |\n"
                    f"|---|---------------|-----|--------|------------------|\n\n"
                    f"### 🟡 Build Next (Important - 3-6 Months)\n"
                    f"| # | Recommendation | Why | Effort | Expected Impact |\n"
                    f"|---|---------------|-----|--------|------------------|\n\n"
                    f"### 🟢 Build Later (Nice-to-Have - 6-12 Months)\n"
                    f"| # | Recommendation | Why | Effort | Expected Impact |\n"
                    f"|---|---------------|-----|--------|------------------|\n\n"
                    f"## Advantages to Protect & Extend\n"
                    f"[2-4 bullets on which current advantages to invest in further]\n\n"
                    f"## Strategic Summary\n"
                    f"[3-4 sentence executive summary a PM can paste into a roadmap document]"
                )
                output_container = st.empty()
                strategy_result = stream_agent_response(strategy_agent, prompt, output_container)
                st.session_state.strategy_response = strategy_result

        st.session_state.analysis_phase = "complete"

# ============ TAB DISPLAY (CACHED RESULTS) ============
# Show cached results when not actively running the pipeline
if not run_analysis:
    with analysis_tabs[0]:
        if st.session_state.feature_responses:
            for product in ([st.session_state.stored_my_product] + st.session_state.stored_competitors):
                if product and product in st.session_state.feature_responses:
                    is_mine = (product == st.session_state.stored_my_product)
                    label = f"{product} {'(Your Product)' if is_mine else '(Competitor)'}"
                    with st.expander(label, expanded=is_mine):
                        st.markdown(st.session_state.feature_responses[product])
        else:
            st.info("👈 Configure products in the sidebar and click **Run Full Analysis** to begin.")

    with analysis_tabs[1]:
        if st.session_state.matrix_response:
            st.markdown(st.session_state.matrix_response)
        elif st.session_state.feature_responses and not st.session_state.stored_competitors:
            st.warning("Add at least one competitor to generate a comparison matrix.")
        elif not st.session_state.feature_responses:
            st.info("Waiting for feature discovery to complete first.")

    with analysis_tabs[2]:
        if st.session_state.gap_response:
            st.markdown(st.session_state.gap_response)
        elif not st.session_state.matrix_response:
            st.info("Waiting for comparison matrix to complete first.")

    with analysis_tabs[3]:
        if st.session_state.strategy_response:
            st.markdown(st.session_state.strategy_response)
        elif not st.session_state.gap_response:
            st.info("Waiting for gap analysis to complete first.")

# ============ SIDEBAR STATUS ============
with st.sidebar.container():
    st.markdown("---")
    st.markdown("### 🤖 System Status")
    if serpapi_key:
        st.success(f"✅ Agents ready (model: {ollama_model})")
    else:
        st.error("❌ SerpAPI key required")

    st.markdown("---")
    st.markdown("**💡 Tips:**")
    st.markdown("- Make sure Ollama is running")
    st.markdown(f"- Using model: `{ollama_model}`")
    if all_products:
        st.markdown(f"- This analysis will use **{len(all_products) * 3}** SerpAPI searches")
    st.markdown("- 3 searches per product (features, comparisons, pricing)")
    st.markdown("- Response streams live as it generates")
    st.markdown("- ~3-8 min for full analysis on CPU")

if st.session_state.analysis_phase != "idle":
    with st.sidebar.container():
        st.markdown("### 📊 Analysis Progress")
        st.markdown(f"**Your Product:** {st.session_state.stored_my_product}")
        if st.session_state.stored_competitors:
            st.markdown(f"**Competitors:** {', '.join(st.session_state.stored_competitors)}")

        phase = st.session_state.analysis_phase
        phases = [
            ("🔍", "Web Search", "searching"),
            ("🔎", "Feature Discovery", "features"),
            ("📊", "Comparison Matrix", "matrix"),
            ("🎯", "Gap Analysis", "gaps"),
            ("🗺️", "Strategic Recommendations", "strategy"),
        ]
        phase_order = ["searching", "features", "matrix", "gaps", "strategy", "complete"]
        current_idx = phase_order.index(phase) if phase in phase_order else -1

        for icon, name, p in phases:
            p_idx = phase_order.index(p)
            if current_idx > p_idx:
                st.success(f"{icon} {name} ✓")
            elif current_idx == p_idx:
                st.info(f"{icon} {name} ⏳ In progress...")
            else:
                st.caption(f"{icon} {name}")
