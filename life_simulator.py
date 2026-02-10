"""
Pathfinder - A Global Relocation Discovery Tool
Level 4 Streamlit Single Page Application
"""

import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ============================================================================
# CONFIGURATION
# ============================================================================

DEMO_MODE = True  # Golden Path: Always suggests Japan with high-fidelity data

# OpenRouter Client Setup
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ.get("OPENROUTER_API_KEY")
)

# ============================================================================
# DEMO DATA (The Golden Path - Japan)
# ============================================================================

DEMO_DATA = {
    # STAGE 2 DATA (Discovery Phase)
    "suggestions": [
        {
            "country": "Japan",
            "vibe": "Where ancient moss meets the breathing ocean.",
            "fit": [
                "Matches your need for deep quiet.",
                "Aligned with 'Zen' aesthetics.",
                "Safe for solo living."
            ]
        },
        {
            "country": "Portugal",
            "vibe": "Old world charm with a slow, sun-drenched pace.",
            "fit": [
                "High English proficiency.",
                "Digital nomad friendly.",
                "Access to nature."
            ]
        },
        {
            "country": "New Zealand",
            "vibe": "The last garden of the world.",
            "fit": [
                "Ultimate biophilic lifestyle.",
                "Zero language barrier.",
                "Outdoor adventure focus."
            ]
        }
    ],
    # STAGE 3 DATA (Simulation Phase - Specifically for Japan Path)
    "country_name": "Japan",
    "quadrants": {
        "political": "Stable but bureaucratic. A society built on unwritten rules and collective harmony.",
        "economic": "Weak yen offers high purchasing power for foreign savings, though local salaries are stagnant.",
        "career": "High demand for specialized tech skills, but the 'Bamboo Ceiling' exists for non-fluent speakers.",
        "community": "Deeply welcoming in rural areas (Komoro), but reserved in cities. You must earn your place."
    },
    "moments": [
        {
            "title": "Morning Ritual",
            "text": "You wake up in Hachijojima. It is dark, but the forest is alive—you see bioluminescent mushrooms glowing softly green. The air smells of salt and wet earth. You drive to the mountain peak to watch the stars fade as the cityscape below wakes up.",
            "img": "morning.jpg"
        },
        {
            "title": "Flow State",
            "text": "You are working remotely from a cafe in Hakone with only four tables. No shoes allowed. You sit cross-legged looking at the outside greens. There is no glass window—just a direct interface with nature. You feel a profound quiet focus.",
            "img": "work.jpg"
        },
        {
            "title": "The Connection",
            "text": "In Komoro, you visit the rice farmer who built his own strawhouse. It is super quiet. He shares tea with you, and despite your broken Japanese, you understand his pride in the soil. You feel grounded.",
            "img": "community.jpg"
        },
        {
            "title": "Constructive Friction",
            "text": "You are in Shimoda walking next to a waterfall. The sound is wonderful, but you realize you missed the last bus because you couldn't read the Kanji schedule. You decide to walk the promenade instead. It takes an hour, but the wind moving the 'breathing ocean' makes it worth it.",
            "img": "hurdle.jpg"
        },
        {
            "title": "Homecoming",
            "text": "You return to your small renovated Kominka (old house). The tatami smells of dry grass. You are tired, but safe. The anxiety of Hong Kong feels a world away.",
            "img": "home.jpg"
        }
    ],
    "exchange": {
        "hurdle": "The Language Wall & Isolation",
        "hurdle_steps": [
            "Commit to 15 mins of Kanji daily.",
            "Join a local hiking club (non-verbal bonding).",
            "Accept being the 'outsider' as a form of freedom."
        ],
        "reward": "Total Peace of Mind",
        "reward_text": "The tradeoff for the isolation is the silence. No construction noise, no rushing. Just the sound of the wind and the stars."
    }
}

# ============================================================================
# VISUAL DESIGN SYSTEM
# ============================================================================

def apply_custom_css():
    """Apply global Zen-inspired styling"""
    st.markdown("""
        <style>
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Global theme */
        .stApp {
            background-color: #F9F9F7;
        }
        
        /* Typography */
        h1, h2, h3, h4, h5, h6, p, div, span {
            color: #333333 !important;
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }
        
        /* Buttons */
        .stButton > button {
            background-color: #7D9C75;
            color: white;
            border-radius: 20px;
            border: none;
            padding: 12px 32px;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            background-color: #6B8A63;
            box-shadow: 0 4px 12px rgba(125, 156, 117, 0.3);
        }
        
        /* Cards */
        .country-card {
            background: white;
            border-radius: 20px;
            padding: 24px;
            margin: 16px 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            transition: transform 0.2s ease;
        }
        
        .country-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 4px 16px rgba(0,0,0,0.12);
        }
        
        /* Input fields */
        .stTextInput > div > div > input,
        .stTextArea > div > div > textarea,
        .stSelectbox > div > div > select {
            border-radius: 12px;
            border: 2px solid #E8E8E6;
        }
        
        /* Moment cards */
        .moment-card {
            background: white;
            border-radius: 20px;
            padding: 32px;
            margin: 24px 0;
            box-shadow: 0 4px 16px rgba(0,0,0,0.1);
        }
        
        /* Quadrant grid */
        .quadrant {
            background: white;
            border-radius: 16px;
            padding: 20px;
            margin: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        }
        
        /* Image fallback */
        .fallback-img {
            width: 100%;
            height: 300px;
            border-radius: 16px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 48px;
            margin: 16px 0;
        }
        </style>
    """, unsafe_allow_html=True)

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_session_state():
    """Initialize all session state variables"""
    if 'stage' not in st.session_state:
        st.session_state.stage = 1
    if 'sub_step' not in st.session_state:
        st.session_state.sub_step = 0
    
    # Stage 1 inputs
    if 'user_story' not in st.session_state:
        st.session_state.user_story = ""
    if 'motivation' not in st.session_state:
        st.session_state.motivation = ""
    if 'joys' not in st.session_state:
        st.session_state.joys = ""
    if 'company' not in st.session_state:
        st.session_state.company = "Solo"
    
    # Stage 2/3 data
    if 'suggestions' not in st.session_state:
        st.session_state.suggestions = []
    if 'selected_country' not in st.session_state:
        st.session_state.selected_country = None
    if 'simulation_data' not in st.session_state:
        st.session_state.simulation_data = None

# ============================================================================
# STAGE 1: THE INTAKE
# ============================================================================

def render_stage_1():
    """Render the intake questionnaire (one question at a time)"""
    sub = st.session_state.sub_step
    
    if sub == 0:
        # Welcome screen
        st.markdown("<h1 style='text-align: center; margin-top: 100px;'>Where will your next chapter begin?</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #7D9C75; font-size: 18px;'>A reflective journey to discover your ideal home on Earth.</p>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("Start Reflection", use_container_width=True):
                st.session_state.sub_step = 1
                st.rerun()
    
    elif sub == 1:
        # Question 1: Your Story
        st.markdown("### Your Story")
        st.markdown("Tell us about where you are now. What does your life look like?")
        
        story = st.text_area(
            "Your current chapter",
            value=st.session_state.user_story,
            height=150,
            placeholder="I live in Hong Kong. The city is vibrant, but relentless...",
            label_visibility="collapsed"
        )
        
        col1, col2 = st.columns([3, 1])
        with col2:
            if st.button("Continue", use_container_width=True):
                st.session_state.user_story = story
                st.session_state.sub_step = 2
                st.rerun()
    
    elif sub == 2:
        # Question 2: The Motivation
        st.markdown("### The Motivation")
        st.markdown("What are you seeking? What's missing?")
        
        motivation = st.text_input(
            "What drives you",
            value=st.session_state.motivation,
            placeholder="Deep quiet. Space to breathe. Stars.",
            label_visibility="collapsed"
        )
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col2:
            if st.button("Back"):
                st.session_state.sub_step = 1
                st.rerun()
        with col3:
            if st.button("Continue", use_container_width=True):
                st.session_state.motivation = motivation
                st.session_state.sub_step = 3
                st.rerun()
    
    elif sub == 3:
        # Question 3: The Joys
        st.markdown("### The Joys")
        st.markdown("What brings you alive? What must be present?")
        
        joys = st.text_input(
            "Your non-negotiables",
            value=st.session_state.joys,
            placeholder="Ocean. Mountains. Solitude with occasional depth.",
            label_visibility="collapsed"
        )
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col2:
            if st.button("Back"):
                st.session_state.sub_step = 2
                st.rerun()
        with col3:
            if st.button("Continue", use_container_width=True):
                st.session_state.joys = joys
                st.session_state.sub_step = 4
                st.rerun()
    
    elif sub == 4:
        # Question 4: The Company
        st.markdown("### The Company")
        st.markdown("Who will join you on this journey?")
        
        company = st.selectbox(
            "Your companions",
            options=["Solo", "Partner", "Family", "Friends", "Open to meeting locals"],
            index=["Solo", "Partner", "Family", "Friends", "Open to meeting locals"].index(st.session_state.company),
            label_visibility="collapsed"
        )
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col2:
            if st.button("Back"):
                st.session_state.sub_step = 3
                st.rerun()
        with col3:
            if st.button("Review", use_container_width=True):
                st.session_state.company = company
                st.session_state.sub_step = 5
                st.rerun()
    
    elif sub == 5:
        # Review screen
        st.markdown("### Your Reflection")
        st.markdown("Review your inputs before we scout the globe.")
        
        st.markdown(f"""
        <div class="country-card">
            <p><strong>Your Story:</strong><br>{st.session_state.user_story or 'Not provided'}</p>
            <p><strong>The Motivation:</strong><br>{st.session_state.motivation or 'Not provided'}</p>
            <p><strong>The Joys:</strong><br>{st.session_state.joys or 'Not provided'}</p>
            <p><strong>The Company:</strong><br>{st.session_state.company}</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([2, 1, 1])
        with col2:
            if st.button("Edit"):
                st.session_state.sub_step = 1
                st.rerun()
        with col3:
            if st.button("Confirm & Analyze", use_container_width=True):
                analyze_and_generate_suggestions()

# ============================================================================
# STAGE 2: THE DISCOVERY
# ============================================================================

def analyze_and_generate_suggestions():
    """Generate country suggestions (Demo mode uses hardcoded data)"""
    with st.spinner("Scouting the globe..."):
        if DEMO_MODE:
            # Golden Path: Use demo data
            st.session_state.suggestions = DEMO_DATA['suggestions']
        else:
            # Live Mode: Call LLM to generate suggestions
            try:
                response = client.chat.completions.create(
                    model="anthropic/claude-3.5-sonnet",
                    messages=[
                        {
                            "role": "system",
                            "content": """You are a global relocation advisor. Based on the user's reflection, 
                            suggest 3 countries that would be ideal for them. For each country, provide:
                            1. country: Name
                            2. vibe: A poetic one-liner
                            3. fit: Array of 3 specific reasons why this country matches their needs.
                            
                            Return as JSON: {"suggestions": [{"country": "...", "vibe": "...", "fit": ["...", "...", "..."]}]}"""
                        },
                        {
                            "role": "user",
                            "content": f"""Story: {st.session_state.user_story}
                            Motivation: {st.session_state.motivation}
                            Joys: {st.session_state.joys}
                            Company: {st.session_state.company}"""
                        }
                    ]
                )
                import json
                result = json.loads(response.choices[0].message.content)
                st.session_state.suggestions = result['suggestions']
            except Exception as e:
                st.error(f"Error generating suggestions: {e}")
                # Fallback to demo data
                st.session_state.suggestions = DEMO_DATA['suggestions']
        
        st.session_state.stage = 2
        st.session_state.sub_step = 0
        st.rerun()

def render_stage_2():
    """Render the discovery phase with 3 country cards"""
    st.markdown("<h2 style='text-align: center; margin-bottom: 32px;'>Your Potential Paths</h2>", unsafe_allow_html=True)
    
    cols = st.columns(3)
    
    for idx, suggestion in enumerate(st.session_state.suggestions):
        with cols[idx]:
            st.markdown(f"""
                <div class="country-card">
                    <h3 style="text-align: center; margin-bottom: 16px;">{suggestion['country']}</h3>
                    <p style="text-align: center; font-style: italic; color: #7D9C75; margin-bottom: 20px;">
                        {suggestion['vibe']}
                    </p>
                    <div style="margin-bottom: 20px;">
                        {''.join([f'<p style="margin: 8px 0;">✓ {fit}</p>' for fit in suggestion['fit']])}
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
            if st.button(f"Select Path", key=f"select_{idx}", use_container_width=True):
                select_country(suggestion['country'])

def select_country(country_name):
    """Select a country and load simulation data"""
    st.session_state.selected_country = country_name
    
    with st.spinner(f"Entering {country_name}..."):
        if DEMO_MODE and country_name == "Japan":
            # Golden Path: Use high-fidelity Japan data
            st.session_state.simulation_data = {
                "country_name": DEMO_DATA['country_name'],
                "quadrants": DEMO_DATA['quadrants'],
                "moments": DEMO_DATA['moments'],
                "exchange": DEMO_DATA['exchange']
            }
        else:
            # Live Mode or non-Japan selection: Generate simulation data
            # For demo purposes, if they select non-Japan, show a simplified version
            st.session_state.simulation_data = generate_simulation_data(country_name)
        
        st.session_state.stage = 3
        st.session_state.sub_step = 0
        st.rerun()

def generate_simulation_data(country_name):
    """Generate simulation data for a country (simplified for non-Japan paths)"""
    # Simplified fallback for non-demo paths
    return {
        "country_name": country_name,
        "quadrants": {
            "political": f"Political landscape of {country_name}.",
            "economic": f"Economic conditions in {country_name}.",
            "career": f"Career opportunities in {country_name}.",
            "community": f"Community culture in {country_name}."
        },
        "moments": [
            {
                "title": "A New Beginning",
                "text": f"Your first morning in {country_name}.",
                "img": "fallback.jpg"
            }
        ],
        "exchange": {
            "hurdle": "Adaptation Challenges",
            "hurdle_steps": ["Learn the language", "Build local connections", "Understand the culture"],
            "reward": "A Fresh Start",
            "reward_text": f"The freedom of starting anew in {country_name}."
        }
    }

# ============================================================================
# STAGE 3: THE SIMULATION
# ============================================================================

def render_stage_3():
    """Render the simulation phase (carousel of moments)"""
    sub = st.session_state.sub_step
    data = st.session_state.simulation_data
    
    if sub == 0:
        # The Context: 2x2 Quadrant Grid
        st.markdown(f"<h2 style='text-align: center; margin-bottom: 32px;'>Welcome to {data['country_name']}</h2>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; margin-bottom: 48px;'>Understanding the landscape</p>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
                <div class="quadrant">
                    <h4>🏛️ Political</h4>
                    <p>{data['quadrants']['political']}</p>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
                <div class="quadrant">
                    <h4>💼 Career</h4>
                    <p>{data['quadrants']['career']}</p>
                </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
                <div class="quadrant">
                    <h4>💰 Economic</h4>
                    <p>{data['quadrants']['economic']}</p>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
                <div class="quadrant">
                    <h4>🤝 Community</h4>
                    <p>{data['quadrants']['community']}</p>
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("Experience the Moments", use_container_width=True):
                st.session_state.sub_step = 1
                st.rerun()
    
    elif 1 <= sub <= len(data['moments']):
        # The Micro-Moments
        moment = data['moments'][sub - 1]
        
        st.markdown(f"<h3 style='text-align: center;'>{moment['title']}</h3>", unsafe_allow_html=True)
        
        # Image or fallback
        img_path = moment.get('img', '')
        if os.path.exists(img_path):
            st.image(img_path, use_container_width=True)
        else:
            # Fallback colored div
            colors = ["#B8D4C8", "#D4C8B8", "#C8B8D4", "#D4B8C8", "#C8D4B8"]
            color = colors[(sub - 1) % len(colors)]
            st.markdown(f"""
                <div class="fallback-img" style="background: linear-gradient(135deg, {color} 0%, {color}DD 100%);">
                    🌏
                </div>
            """, unsafe_allow_html=True)
        
        st.markdown(f"""
            <div class="moment-card">
                <p style="font-size: 18px; line-height: 1.8;">{moment['text']}</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Navigation
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if sub > 1:
                if st.button("← Previous", use_container_width=True):
                    st.session_state.sub_step -= 1
                    st.rerun()
        with col3:
            next_label = "Next →" if sub < len(data['moments']) else "The Exchange →"
            if st.button(next_label, use_container_width=True):
                st.session_state.sub_step += 1
                st.rerun()
    
    else:
        # Sub-step 6: The Exchange
        render_exchange(data)

def render_exchange(data):
    """Render the challenge/reward exchange screen"""
    exchange = data['exchange']
    
    st.markdown("<h2 style='text-align: center; margin-bottom: 48px;'>The Exchange</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
            <div class="quadrant" style="background: #FFF5F5;">
                <h3>⚡ The Challenge</h3>
                <h4 style="margin-top: 16px;">{exchange['hurdle']}</h4>
                <p style="margin-top: 16px; font-size: 14px; color: #666;">Your action plan:</p>
            </div>
        """, unsafe_allow_html=True)
        
        for step in exchange['hurdle_steps']:
            st.checkbox(step, key=f"hurdle_{step}")
    
    with col2:
        st.markdown(f"""
            <div class="quadrant" style="background: #F5FFF5;">
                <h3>🌟 The Reward</h3>
                <h4 style="margin-top: 16px;">{exchange['reward']}</h4>
                <p style="margin-top: 16px; line-height: 1.8;">{exchange['reward_text']}</p>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("Start New Journey", use_container_width=True):
            # Reset to beginning
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

# ============================================================================
# SIDEBAR: AGENT INTERNALS
# ============================================================================

def render_sidebar():
    """Render sidebar with agent internals"""
    with st.sidebar:
        st.markdown("### Agent Internals")
        
        # Demo Mode Status
        if DEMO_MODE:
            st.success("🎯 DEMO MODE: Active")
            st.caption("Golden Path: Japan simulation loaded")
        else:
            st.info("🌐 LIVE MODE: Active")
            st.caption("Using OpenRouter AI for suggestions")
        
        st.markdown("---")
        
        # System Prompt
        with st.expander("System Prompt"):
            st.code("""You are a global relocation advisor. 
Based on the user's reflection, suggest 3 
countries that would be ideal for them. 

For each country, provide:
1. country: Name
2. vibe: A poetic one-liner
3. fit: Array of 3 specific reasons

Return as JSON format.""", language="text")
        
        st.markdown("---")
        
        # Debug info
        with st.expander("Session State"):
            st.json({
                "stage": st.session_state.stage,
                "sub_step": st.session_state.sub_step,
                "selected_country": st.session_state.selected_country
            })

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    """Main application entry point"""
    st.set_page_config(
        page_title="Pathfinder",
        page_icon="🌏",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Apply styling
    apply_custom_css()
    
    # Initialize session state
    init_session_state()
    
    # Render sidebar
    render_sidebar()
    
    # Main content area
    container = st.container()
    with container:
        if st.session_state.stage == 1:
            render_stage_1()
        elif st.session_state.stage == 2:
            render_stage_2()
        elif st.session_state.stage == 3:
            render_stage_3()

if __name__ == "__main__":
    main()
