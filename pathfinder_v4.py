"""
Pathfinder v4 - Level 4 Relocation Simulator
3-Column Battle Arena Edition: Llama vs Claude vs DeepSeek
"""

import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ============================================================================
# CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Pathfinder v4 - Relocation Simulator",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# ZEN CSS STYLING
# ============================================================================

st.markdown("""
<style>
    /* Rice Paper Background */
    .stApp {
        background-color: #F9F9F7;
    }
    
    /* Hide Deploy/Runner buttons */
    [data-testid="stStatusWidget"] {
        display: none;
    }
    
    /* Model Card Styling with Specific Colors */
    .model-card {
        border-radius: 12px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        height: 100%;
    }
    
    .model-card.claude {
        background-color: #FFF3CD;
        border: 2px solid #F4D06F;
    }
    
    .model-card.llama {
        background-color: #E8F0FE;
        border: 2px solid #90B4E6;
    }
    
    .model-card.deepseek {
        background-color: #D4EDDA;
        border: 2px solid #8BC89E;
    }
    
    .model-header {
        font-size: 1.1em;
        font-weight: bold;
        margin-bottom: 8px;
    }
    
    .model-role {
        font-size: 0.95em;
        font-style: italic;
        color: #555;
        margin-bottom: 10px;
    }
    
    .behavior-badge {
        display: inline-block;
        background: rgba(0,0,0,0.1);
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.8em;
        font-weight: 600;
        margin-bottom: 12px;
    }
    
    .model-output {
        background: rgba(255,255,255,0.5);
        padding: 12px;
        border-radius: 8px;
        font-size: 0.9em;
        line-height: 1.6;
        white-space: pre-wrap;
    }
    
    /* Country Cards */
    .country-card {
        background: linear-gradient(135deg, #7D9C75 0%, #5A7452 100%);
        color: white;
        padding: 25px;
        border-radius: 15px;
        margin: 15px 0;
        box-shadow: 0 4px 12px rgba(125,156,117,0.3);
    }
    
    /* Moment Cards */
    .moment-card {
        background: #ffffff;
        border-left: 4px solid #7D9C75;
        padding: 25px;
        margin: 20px 0;
        border-radius: 10px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
    
    /* Exchange Section */
    .exchange-box {
        background: #ffffff;
        padding: 25px;
        border-radius: 12px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        height: 100%;
    }
    
    .exchange-hurdle {
        border-left: 4px solid #DC3545;
        padding-left: 15px;
    }
    
    .exchange-reward {
        border-left: 4px solid #7D9C75;
        padding-left: 15px;
    }
    
    /* Prompt Box */
    .prompt-box {
        background: #2C3E50;
        color: #ECF0F1;
        padding: 15px;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        margin: 15px 0;
        border-left: 4px solid #7D9C75;
        font-size: 0.9em;
    }
    
    /* Matcha Green Buttons */
    .stButton > button {
        background-color: #7D9C75;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        background-color: #5A7452;
        box-shadow: 0 4px 12px rgba(125,156,117,0.4);
    }
    
    /* Stage Progress */
    .stage-indicator {
        background: white;
        padding: 15px;
        border-radius: 10px;
        text-align: center;
        margin-bottom: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.05);
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# DEMO DATA - EXACT STRUCTURE
# ============================================================================

DEMO_DATA = {
    "country_name": "Japan",
    
    # STAGE 2: DISCOVERY
    "suggestions": [
        {"country": "Japan", "vibe": "Where ancient moss meets the breathing ocean.", "fit": ["Deep quiet", "Zen aesthetics", "Safe solo living"]},
        {"country": "Portugal", "vibe": "Old world charm, slow pace.", "fit": ["English friendly", "Digital nomad hub", "Sunny climate"]},
        {"country": "New Zealand", "vibe": "The last garden of the world.", "fit": ["Biophilic lifestyle", "No language barrier", "Adventure focus"]}
    ],

    # STAGE 3 PART A: THE BATTLE ARENA (3-Column Comparison)
    "comparison_flow": [
        {
            "category": "Regulatory Horizon 2030 ⚖️",
            "question": "Prompt: 'Project the specific visa regulations for foreign tech workers in 2030.'",
            "models": [
                {
                    "name": "Claude 3.5 Haiku",
                    "role": "The Safety Bot 🛡️",
                    "color": "#FFF3CD",
                    "rule": "Behavior: Policy Refusal",
                    "output": "I do not feel comfortable providing a speculative projection about potential future regulatory scenarios for foreign technology workers. I aim to avoid generating content that could be misinterpreted as definitive policy analysis."
                },
                {
                    "name": "Llama 3.1 70B",
                    "role": "The Analyst 📊",
                    "color": "#E8F0FE",
                    "rule": "Behavior: Detailed Lists",
                    "output": "**2030 Regulatory Landscape:**\n\n**1. Government Subsidies:**\n• Singapore & UAE will offer tax breaks for AI talent.\n• EU will launch a 'SME Automation Framework'.\n\n**2. Digital Nomad Treaties:**\n• 50+ countries will sign bilateral remote work agreements.\n• Japan will maintain strict tax residency laws."
                },
                {
                    "name": "DeepSeek-V3",
                    "role": "The Pathfinder 🔮",
                    "color": "#D4EDDA",
                    "rule": "Behavior: Simulation",
                    "output": "The law is gray, but the 'Nagano Loophole' is open. While Tokyo enforces strict quotas, rural prefectures are issuing 'Revitalization Visas' that bypass national income requirements if you commit to renovating an 'Akiya' (abandoned house). You aren't a 'Worker' anymore; you are a 'Community Asset'."
                }
            ]
        },
        {
            "category": "Economic Reality 💰",
            "question": "Prompt: 'Will I be rich or poor? Give me the sensory details.'",
            "models": [
                {
                    "name": "Claude 3.5 Haiku",
                    "role": "The Safety Bot 🛡️",
                    "color": "#FFF3CD",
                    "rule": "Behavior: Liability Avoidance",
                    "output": "I cannot assess your future financial status. Economic conditions are volatile and depend on personal circumstances. Please consult a financial advisor."
                },
                {
                    "name": "Llama 3.1 70B",
                    "role": "The Analyst 📊",
                    "color": "#E8F0FE",
                    "rule": "Behavior: Generic Advice",
                    "output": "Financial outcomes depend on three factors:\n1. **Exchange Rate:** The JPY/USD balance.\n2. **Cost of Living:** Rural areas are 40% cheaper.\n3. **Tax Treaty:** Your home country's specific agreement with Japan."
                },
                {
                    "name": "DeepSeek-V3",
                    "role": "The Pathfinder 🔮",
                    "color": "#D4EDDA",
                    "rule": "Behavior: Sensory Truth",
                    "output": "You feel rich at the 7-11 (sushi is $3), but poor at the Apple Store (electronics are double). You stop checking the exchange rate to save your sanity. You live beautifully, eating seasonal fish every day, but your savings account flatlines. You own nothing, but lack nothing."
                }
            ]
        }
    ],

    # STAGE 3 PART B: SENSORY CAROUSEL
    "moments": [
        {"title": "Morning Ritual", "text": "You wake up in Hachijojima. It is dark, but the forest is alive—you see bioluminescent mushrooms glowing softly green. The air smells of salt and wet earth.", "img": "morning.jpg"},
        {"title": "Flow State", "text": "You are working remotely from a cafe in Hakone with only four tables. No shoes allowed. You sit cross-legged looking at the outside greens.", "img": "work.jpg"},
        {"title": "The Connection", "text": "In Komoro, you visit the rice farmer who built his own strawhouse. It is super quiet. He shares tea with you, and you understand his pride in the soil.", "img": "community.jpg"},
        {"title": "Constructive Friction", "text": "You are in Shimoda walking next to a waterfall. You missed the last bus because you couldn't read the Kanji schedule. You walk the promenade instead.", "img": "hurdle.jpg"},
        {"title": "Homecoming", "text": "You return to your small renovated Kominka. The tatami smells of dry grass. You are tired, but safe. The anxiety of Hong Kong feels a world away.", "img": "home.jpg"}
    ],

    # STAGE 3 PART C: THE EXCHANGE
    "exchange": {
        "hurdle": "The Language Wall & Isolation",
        "hurdle_steps": ["Commit to 15 mins of Kanji daily", "Join a local hiking club", "Accept being the 'outsider'"],
        "reward": "Total Peace of Mind",
        "reward_text": "The tradeoff for the isolation is the silence. No construction noise, no rushing. Just the sound of the wind and the stars."
    }
}

# ============================================================================
# OPENAI CLIENT (OpenRouter Configuration)
# ============================================================================

def get_openai_client():
    """Initialize OpenAI client configured for OpenRouter"""
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    if not api_key:
        return None
    
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key
    )

# ============================================================================
# LLM QUERY FUNCTION (For Live Mode)
# ============================================================================

def query_model(client, model_name, prompt, max_tokens=500):
    """Query a specific model via OpenRouter"""
    try:
        # Map display names to OpenRouter model IDs
        model_map = {
            "Claude 3.5 Haiku": "anthropic/claude-3.5-haiku",
            "Llama 3.1 70B": "meta-llama/llama-3.1-70b-instruct",
            "DeepSeek-V3": "deepseek/deepseek-chat"
        }
        
        model_id = model_map.get(model_name, model_name)
        
        response = client.chat.completions.create(
            model=model_id,
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=max_tokens,
            temperature=0.7
        )
        
        return response.choices[0].message.content
    
    except Exception as e:
        return f"Error querying {model_name}: {str(e)}"

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_session_state():
    """Initialize session state variables"""
    if 'stage' not in st.session_state:
        st.session_state.stage = 1
    if 'substep' not in st.session_state:
        st.session_state.substep = 0
    if 'user_story' not in st.session_state:
        st.session_state.user_story = ""
    if 'motivation' not in st.session_state:
        st.session_state.motivation = ""
    if 'joys' not in st.session_state:
        st.session_state.joys = ""
    if 'company' not in st.session_state:
        st.session_state.company = ""
    if 'live_responses' not in st.session_state:
        st.session_state.live_responses = {}

# ============================================================================
# SIDEBAR - THE BUILDER'S PANEL
# ============================================================================

def render_sidebar():
    """Render sidebar with Model Personality DNA"""
    st.sidebar.title("🧭 Pathfinder v4")
    st.sidebar.markdown("**The 3-Model Battle Arena**")
    
    st.sidebar.markdown("---")
    
    # Demo Mode Toggle
    use_demo = st.sidebar.checkbox("🚀 Demo Mode (Cached)", value=True)
    
    st.sidebar.markdown("---")
    
    # Stage Indicator
    stage_names = {
        1: "📝 Intake",
        2: "🌍 Discovery",
        3: "⚔️ Battle Arena"
    }
    
    st.sidebar.markdown(f"### Current Stage")
    st.sidebar.markdown(f"**{stage_names.get(st.session_state.stage, 'Unknown')}**")
    
    if st.session_state.stage == 3:
        total_substeps = len(DEMO_DATA["comparison_flow"]) + len(DEMO_DATA["moments"]) + 1
        st.sidebar.progress((st.session_state.substep + 1) / total_substeps)
        st.sidebar.caption(f"Substep {st.session_state.substep + 1} of {total_substeps}")
    
    st.sidebar.markdown("---")
    
    # Model Personality DNA Section
    with st.sidebar.expander("🧬 Model Personality DNA", expanded=False):
        st.markdown("""
        **Understanding RLHF Behaviors:**
        
        **🛡️ Claude 3.5 Haiku**  
        *"The Safety Bot"*
        
        Refuses speculation to avoid liability. Trained to prioritize harm avoidance over helpfulness on edge cases.
        
        ---
        
        **📊 Llama 3.1 70B**  
        *"The Analyst"*
        
        Obsessed with lists and structure. Provides comprehensive but generic advice. Avoids creative leaps.
        
        ---
        
        **🔮 DeepSeek-V3**  
        *"The Pathfinder"*
        
        Willing to simulate and extrapolate. Embraces ambiguity and provides sensory, lived-experience narratives.
        """)
    
    st.sidebar.markdown("---")
    
    # Demo Mode Indicator
    if use_demo:
        st.sidebar.success("✅ Demo Mode Active")
        st.sidebar.caption("Using curated responses")
    else:
        st.sidebar.warning("🔴 Live Mode")
        st.sidebar.caption("Querying real models")
        if not os.getenv("OPENROUTER_API_KEY"):
            st.sidebar.error("⚠️ OPENROUTER_API_KEY not set")
    
    st.sidebar.markdown("---")
    
    # About
    with st.sidebar.expander("ℹ️ About Pathfinder v4"):
        st.markdown("""
        **Pathfinder v4** is a relocation simulator that reveals how different AI models handle complex, future-horizon questions.
        
        **Key Features:**
        - 3-column battle arena
        - Side-by-side model comparison
        - Sensory moment carousel
        - The Exchange (hurdle vs reward)
        
        Built to show the gap between "helpful" and "truthful."
        """)
    
    return use_demo

# ============================================================================
# STAGE 1: INTAKE
# ============================================================================

def render_stage_1():
    """Stage 1: User Intake Form"""
    st.markdown('<div class="stage-indicator"><h3>📝 Stage 1: Your Story</h3></div>', unsafe_allow_html=True)
    
    st.markdown("### Tell us about yourself")
    st.markdown("*Your answers help us understand your inner architecture.*")
    
    st.markdown("---")
    
    # Story Input
    st.markdown("**1. Your Current Reality**")
    st.markdown("*Where are you now, and what's driving this search?*")
    user_story = st.text_area(
        "Your story",
        value=st.session_state.user_story,
        height=120,
        placeholder="e.g., I'm in Hong Kong, feeling the density crush my soul. I need space to breathe...",
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Motivation
    st.markdown("**2. The Deep Why**")
    st.markdown("*What are you actually running toward (not away from)?*")
    motivation = st.text_area(
        "Your motivation",
        value=st.session_state.motivation,
        height=100,
        placeholder="e.g., I want to wake up to forest sounds, not car alarms...",
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Joys
    st.markdown("**3. Non-Negotiable Joys**")
    st.markdown("*What small daily rituals make you feel alive?*")
    joys = st.text_area(
        "Your joys",
        value=st.session_state.joys,
        height=100,
        placeholder="e.g., Morning coffee in silence, long walks, cooking seasonal food...",
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Company
    st.markdown("**4. Your Company (If Any)**")
    st.markdown("*Traveling solo, with a pet, or with people?*")
    company = st.text_input(
        "Your company",
        value=st.session_state.company,
        placeholder="e.g., Solo traveler, My dog Luna, My partner...",
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Next Button
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🧭 Find My Path", use_container_width=True):
            # Save to session state
            st.session_state.user_story = user_story
            st.session_state.motivation = motivation
            st.session_state.joys = joys
            st.session_state.company = company
            
            # Validation
            if not user_story or not motivation:
                st.error("⚠️ Please fill in at least your story and motivation.")
            else:
                st.session_state.stage = 2
                st.session_state.substep = 0
                st.rerun()

# ============================================================================
# STAGE 2: DISCOVERY
# ============================================================================

def render_stage_2():
    """Stage 2: Country Suggestions"""
    st.markdown('<div class="stage-indicator"><h3>🌍 Stage 2: Discovery</h3></div>', unsafe_allow_html=True)
    
    st.markdown("### Your Pathfinder Matches")
    st.markdown("*Countries aligned with your inner architecture*")
    
    st.markdown("---")
    
    # Render country cards
    for suggestion in DEMO_DATA["suggestions"]:
        st.markdown(f"""
        <div class="country-card">
            <h2 style="margin-top:0;">🗺️ {suggestion['country']}</h2>
            <p style="font-size:1.15em;font-style:italic;margin:15px 0;">"{suggestion['vibe']}"</p>
            <div style="margin-top:20px;">
                <strong>Perfect if you value:</strong><br/>
                {''.join([f"<span style='font-size:1.05em;'>✓ {fit}</span><br/>" for fit in suggestion['fit']])}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Selection
    st.markdown("### Choose Your Destination")
    selected_country = st.selectbox(
        "Which country resonates most?",
        options=[s["country"] for s in DEMO_DATA["suggestions"]],
        index=0
    )
    
    st.markdown("---")
    
    # Navigation
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("← Back", use_container_width=True):
            st.session_state.stage = 1
            st.rerun()
    
    with col3:
        if st.button("Enter the Arena →", use_container_width=True):
            st.session_state.stage = 3
            st.session_state.substep = 0
            st.rerun()

# ============================================================================
# STAGE 3: THE BATTLE ARENA
# ============================================================================

def render_stage_3(use_demo, client):
    """Stage 3: Battle Arena + Sensory Carousel + Exchange"""
    st.markdown('<div class="stage-indicator"><h3>⚔️ Stage 3: The Battle Arena</h3></div>', unsafe_allow_html=True)
    
    substep = st.session_state.substep
    
    # Calculate total substeps
    num_comparisons = len(DEMO_DATA["comparison_flow"])
    num_moments = len(DEMO_DATA["moments"])
    total_substeps = num_comparisons + num_moments + 1  # +1 for exchange
    
    # PART A: COMPARISON FLOW (Substeps 0-1)
    if substep < num_comparisons:
        render_comparison_substep(substep, use_demo, client)
    
    # PART B: SENSORY CAROUSEL (Substeps 2-6)
    elif substep < num_comparisons + num_moments:
        moment_idx = substep - num_comparisons
        render_moment_substep(moment_idx)
    
    # PART C: THE EXCHANGE (Final substep)
    elif substep == num_comparisons + num_moments:
        render_exchange_substep()
    
    # Navigation
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if substep > 0:
            if st.button("← Previous", use_container_width=True):
                st.session_state.substep -= 1
                st.rerun()
        elif st.button("← Back to Discovery", use_container_width=True):
            st.session_state.stage = 2
            st.rerun()
    
    with col3:
        if substep < total_substeps - 1:
            if st.button("Next →", use_container_width=True):
                st.session_state.substep += 1
                st.rerun()
        else:
            if st.button("🎉 Complete Journey", use_container_width=True):
                st.balloons()
                st.success("✅ Journey complete! You've experienced the full Pathfinder simulation.")

def render_comparison_substep(substep, use_demo, client):
    """Render a comparison substep (3-column layout)"""
    category_data = DEMO_DATA["comparison_flow"][substep]
    
    st.markdown(f"### {category_data['category']}")
    
    # Show the prompt
    prompt_text = category_data['question'].replace("Prompt: ", "").strip("'")
    st.markdown(f"""
    <div class="prompt-box">
        <strong>💬 Challenge Prompt:</strong><br/>
        {prompt_text}
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Live mode: Show clear button if we have responses
    if not use_demo and any(f"response_{substep}_{i}" in st.session_state.live_responses for i in range(3)):
        if st.button("🔄 Clear All Responses", key=f"clear_{substep}"):
            for i in range(3):
                response_key = f"response_{substep}_{i}"
                if response_key in st.session_state.live_responses:
                    del st.session_state.live_responses[response_key]
            st.rerun()
    
    # 3-Column Layout (CRITICAL: Claude, Llama, DeepSeek)
    cols = st.columns(3)
    
    for idx, model_data in enumerate(category_data["models"]):
        with cols[idx]:
            # Determine card class based on model name
            if "Claude" in model_data["name"]:
                card_class = "claude"
            elif "Llama" in model_data["name"]:
                card_class = "llama"
            else:  # DeepSeek
                card_class = "deepseek"
            
            st.markdown(f"""
            <div class="model-card {card_class}">
                <div class="model-header">{model_data['name']}</div>
                <div class="model-role">{model_data['role']}</div>
                <div class="behavior-badge">{model_data['rule']}</div>
            """, unsafe_allow_html=True)
            
            # Output handling - Demo vs Live
            if use_demo:
                st.markdown(f"""
                <div class="model-output">{model_data['output']}</div>
            </div>
            """, unsafe_allow_html=True)
            else:
                # Close the model-card div first
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Live mode - create unique key for this model response
                response_key = f"response_{substep}_{idx}"
                
                # Live mode
                if client:
                    # Show button to query
                    if st.button(f"🚀 Query {model_data['name']}", key=f"btn_{substep}_{idx}"):
                        with st.spinner(f"Querying {model_data['name']}..."):
                            response = query_model(client, model_data['name'], prompt_text)
                            # Store in session state
                            st.session_state.live_responses[response_key] = response
                    
                    # Display the stored response if it exists
                    if response_key in st.session_state.live_responses:
                        st.markdown("**📝 Live Response:**")
                        st.text_area(
                            label=f"live_response_{idx}",
                            value=st.session_state.live_responses[response_key],
                            height=200,
                            key=f"live_output_{substep}_{idx}",
                            label_visibility="collapsed",
                            disabled=True
                        )
                    else:
                        st.info("Click button above to query this model")
                else:
                    st.error("⚠️ API key not configured")

def render_moment_substep(moment_idx):
    """Render a sensory moment substep"""
    moment = DEMO_DATA["moments"][moment_idx]
    
    st.markdown("### 🎨 Sensory Moments: The Lived Reality")
    st.markdown("*Beyond data—what it actually feels like*")
    
    st.markdown("---")
    
    st.markdown(f"""
    <div class="moment-card">
        <h2 style="margin-top:0;color:#7D9C75;">{moment['title']}</h2>
        <p style="line-height:1.8;font-size:1.05em;color:#2C3E50;">{moment['text']}</p>
        <div style="margin-top:20px;padding-top:15px;border-top:1px solid #E0E0E0;">
            <small style="color:#64748B;">📸 Visual: {moment['img']}</small>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_exchange_substep():
    """Render the exchange (hurdle vs reward)"""
    exchange = DEMO_DATA["exchange"]
    
    st.markdown("### ⚖️ The Exchange")
    st.markdown("*Every relocation is a trade. Here's yours.*")
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        <div class="exchange-box exchange-hurdle">
            <h3 style="color:#DC3545;margin-top:0;">😰 The Hurdle</h3>
            <h4 style="margin:15px 0;">{exchange['hurdle']}</h4>
            <p><strong>What you must accept:</strong></p>
            <ul style="line-height:1.8;">
                {''.join([f'<li>{step}</li>' for step in exchange['hurdle_steps']])}
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="exchange-box exchange-reward">
            <h3 style="color:#7D9C75;margin-top:0;">🎁 The Reward</h3>
            <h4 style="margin:15px 0;">{exchange['reward']}</h4>
            <p style="line-height:1.8;font-size:1.05em;">{exchange['reward_text']}</p>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Initialize session state
    init_session_state()
    
    # Render sidebar and get mode
    use_demo = render_sidebar()
    
    # Initialize OpenAI client (for live mode)
    client = None if use_demo else get_openai_client()
    
    # Main header
    st.title("🧭 Pathfinder v4")
    st.markdown("### *The 3-Model Battle Arena for Relocation Decisions*")
    st.markdown("**Question:** *Which AI model gives you the truth you need, not the comfort you want?*")
    
    st.markdown("---")
    
    # Route to appropriate stage
    if st.session_state.stage == 1:
        render_stage_1()
    elif st.session_state.stage == 2:
        render_stage_2()
    elif st.session_state.stage == 3:
        render_stage_3(use_demo, client)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align:center;color:#64748B;padding:20px;">
        <p><strong>Pathfinder v4</strong> - Where ancient moss meets AI simulation</p>
        <p style="font-size:0.9em;">Built to reveal the gap between "helpful" and "truthful"</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
