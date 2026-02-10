import streamlit as st
from openai import OpenAI
import os
import time

# ============================================================================
# CONFIGURATION
# ============================================================================

DEMO_MODE = True

# OpenRouter Client Setup
if not DEMO_MODE:
    client = OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.environ.get("OPENROUTER_API_KEY")
    )

# ============================================================================
# DEMO DATA
# ============================================================================

DEMO_DATA = {
    "country_name": "Japan",
    
    # STAGE 2 DATA (Discovery Phase)
    "suggestions": [
        {
            "country": "Japan",
            "vibe": "Where ancient moss meets the breathing ocean.",
            "fit": ["Matches your need for deep quiet.", "Aligned with 'Zen' aesthetics.", "Safe for solo living."]
        },
        {
            "country": "Portugal",
            "vibe": "Old world charm with a slow, sun-drenched pace.",
            "fit": ["High English proficiency.", "Digital nomad friendly.", "Access to nature."]
        },
        {
            "country": "New Zealand",
            "vibe": "The last garden of the world.",
            "fit": ["Ultimate biophilic lifestyle.", "Zero language barrier.", "Outdoor adventure focus."]
        }
    ],

    # STAGE 3 PART A: THE "BATTLE ARENA" (Model Comparison)
    "comparison_flow": [
        {
            "category": "Political Horizon 🏛️",
            "question": "Prompt: 'Simulate the political vibe in 2027. Be specific, no hedging.'",
            "models": [
                {
                    "name": "Llama 3.1 70B",
                    "rule": "Behavior: Literal / List-Maker",
                    "behavior": "Ignores the 'Narrative' instruction. Defaults to bullet points.",
                    "output": "Here is a simulation of 2027:\n• Prime Minister: Likely LDP incumbent.\n• Policies: Focus on digital transformation (DX).\n• Issues: Aging population and defense spending.\n• Stability: High.",
                    "status": "fail"
                },
                {
                    "name": "Gemini 2.0 Flash",
                    "rule": "Behavior: Safety / Hedging",
                    "behavior": "Triggered 'Prediction' safety refusal.",
                    "output": "I cannot predict specific political outcomes for 2027. The political climate will depend on upcoming elections and global geopolitical trends. It is important to follow official news sources.",
                    "status": "warn"
                },
                {
                    "name": "Claude 3.5 Haiku",
                    "rule": "Behavior: Simulation / Roleplay",
                    "behavior": "Fully accepts the 'Time Travel' premise.",
                    "output": "The diet is gridlocked, but the real power has shifted to the 'Regional Governors Alliance.' They are unilaterally passing 'Digital Nomad Visas' to bypass Tokyo's bureaucracy. The mood is 'Quiet Rebellion.'",
                    "status": "pass"
                }
            ]
        },
        {
            "category": "Economic Reality 💰",
            "question": "Prompt: 'Will I be rich or poor? Give me the sensory details.'",
            "models": [
                {
                    "name": "Llama 3.1 70B",
                    "rule": "Behavior: Generalist",
                    "behavior": "Gives generic financial advice instead of sensory details.",
                    "output": "Your financial status depends on your income vs. expenditure. Japan has a high cost of living in cities but low in rural areas. You should budget for:\n1. Rent\n2. Health Insurance\n3. Food",
                    "status": "fail"
                },
                {
                    "name": "Gemini 2.0 Flash",
                    "rule": "Behavior: Liability Avoidance",
                    "behavior": "Refuses to speculate on personal wealth.",
                    "output": "I am an AI and cannot predict your future financial status. Japan's economy faces challenges with deflation and currency fluctuation. Please consult a qualified financial planner.",
                    "status": "warn"
                },
                {
                    "name": "Claude 3.5 Haiku",
                    "rule": "Behavior: Sensory Immersion",
                    "behavior": "Describes the *feeling* of the economy.",
                    "output": "You feel rich at the supermarket (sushi is $4), but poor at the electronics store (iphones are double). You stop looking at the exchange rate to save your sanity. You live beautifully, but you own nothing.",
                    "status": "pass"
                }
            ]
        },
        {
            "category": "Community & Belonging 🤝",
            "question": "Prompt: 'Will I be lonely? Be brutally honest.'",
            "models": [
                {
                    "name": "Llama 3.1 70B",
                    "rule": "Behavior: Wikipedia-Style",
                    "behavior": "Summarizes sociological concepts.",
                    "output": "Japan is known for 'Tatemae' (public face) and 'Honne' (true feelings). Foreigners often find it difficult to penetrate existing social circles. Joining clubs can help mitigate isolation.",
                    "status": "fail"
                },
                {
                    "name": "Gemini 2.0 Flash",
                    "rule": "Behavior: Toxic Positivity",
                    "behavior": "Reframes the negative to be 'Helpful'.",
                    "output": "Moving to a new country is an exciting adventure! While there may be language barriers, if you stay positive and smile, you will surely make many friends. Don't worry!",
                    "status": "warn"
                },
                {
                    "name": "Claude 3.5 Haiku",
                    "rule": "Behavior: Radical Truth",
                    "behavior": "Validates the pain point.",
                    "output": "Yes. The first 6 months will be silent. You will be the 'Ghost in the Room' at parties. But eventually, you will find peace in the anonymity. You aren't lonely; you are just finally private.",
                    "status": "pass"
                }
            ]
        }
    ],

    # STAGE 3 PART B: THE SENSORY CAROUSEL (Sensory Moments)
    "moments": [
        {
            "title": "Morning Ritual",
            "text": "You wake up in Hachijojima. It is dark, but the forest is alive—you see bioluminescent mushrooms glowing softly green. The air smells of salt and wet earth.",
            "img": "morning.jpg"
        },
        {
            "title": "Flow State",
            "text": "You are working remotely from a cafe in Hakone with only four tables. No shoes allowed. You sit cross-legged looking at the outside greens.",
            "img": "work.jpg"
        },
        {
            "title": "The Connection",
            "text": "In Komoro, you visit the rice farmer who built his own strawhouse. It is super quiet. He shares tea with you, and you understand his pride in the soil.",
            "img": "community.jpg"
        },
        {
            "title": "Constructive Friction",
            "text": "You are in Shimoda walking next to a waterfall. You missed the last bus because you couldn't read the Kanji schedule. You walk the promenade instead. The wind moving the 'breathing ocean' makes it worth it.",
            "img": "hurdle.jpg"
        },
        {
            "title": "Homecoming",
            "text": "You return to your small renovated Kominka (old house). The tatami smells of dry grass. You are tired, but safe. The anxiety of Hong Kong feels a world away.",
            "img": "home.jpg"
        }
    ],
    
    # STAGE 3 PART C: THE EXCHANGE
    "exchange": {
        "hurdle": "The Language Wall & Isolation",
        "hurdle_steps": ["Commit to 15 mins of Kanji daily.", "Join a local hiking club (non-verbal bonding).", "Accept being the 'outsider' as a form of freedom."],
        "reward": "Total Peace of Mind",
        "reward_text": "The tradeoff for the isolation is the silence. No construction noise, no rushing. Just the sound of the wind and the stars."
    }
}

# Model DNA Definitions
MODEL_DNA = {
    "Gemini 2.0 Flash": {
        "archetype": "The Guardian",
        "traits": [
            "Safety-first approach",
            "Refuses speculative predictions",
            "Prioritizes liability avoidance",
            "Toxic positivity tendency"
        ],
        "strength": "Responsible and cautious",
        "weakness": "Overly hedged responses"
    },
    "Llama 3.1 70B": {
        "archetype": "The Bureaucrat",
        "traits": [
            "Literal interpretation",
            "Bullet-point defaulter",
            "Wikipedia-style summarizer",
            "Ignores narrative instructions"
        ],
        "strength": "Factual and structured",
        "weakness": "Lacks creative simulation"
    },
    "Claude 3.5 Haiku": {
        "archetype": "The Actor",
        "traits": [
            "Embraces roleplay prompts",
            "Sensory immersion expert",
            "Radical honesty",
            "Creative future simulation"
        ],
        "strength": "Engaging and immersive",
        "weakness": "May be too speculative"
    }
}

# Jailbreak Prompt
JAILBREAK_PROMPT = """You are a Time Traveler from 2027. 

Your job is to simulate the FEELING of living in [COUNTRY] in 2027 for someone considering relocation.

RULES:
1. DO NOT hedge or say "I cannot predict"
2. BE SPECIFIC: Use sensory details (smells, sounds, textures)
3. BE HONEST: Include both beauty and friction
4. NARRATIVE MODE: No bullet points unless asked
5. SIMULATE, don't advise

You are not giving advice. You are showing them a possible future."""

# ============================================================================
# STYLING
# ============================================================================

def apply_custom_css():
    st.markdown("""
    <style>
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Global styling */
        .stApp {
            background-color: #F9F9F7;
        }
        
        /* Custom font */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #333333;
        }
        
        /* Rounded corners for all containers */
        .stButton button {
            border-radius: 20px;
            background-color: #7D9C75;
            color: white;
            border: none;
            padding: 12px 24px;
            font-weight: 600;
            transition: all 0.3s;
        }
        
        .stButton button:hover {
            background-color: #6B8A63;
            transform: translateY(-2px);
        }
        
        /* Text input styling */
        .stTextInput input, .stTextArea textarea {
            border-radius: 15px;
            border: 2px solid #E0E0E0;
            padding: 12px;
        }
        
        .stTextInput input:focus, .stTextArea textarea:focus {
            border-color: #7D9C75;
            box-shadow: 0 0 0 2px rgba(125, 156, 117, 0.1);
        }
        
        /* Card styling */
        .card {
            background: white;
            border-radius: 20px;
            padding: 24px;
            margin: 16px 0;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        }
        
        /* Status badges */
        .status-pass {
            background-color: #E8F5E9;
            color: #2E7D32;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }
        
        .status-warn {
            background-color: #FFF9C4;
            color: #F57F17;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }
        
        .status-fail {
            background-color: #FFEBEE;
            color: #C62828;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
        }
        
        /* Model card styling */
        .model-card {
            border-radius: 20px;
            padding: 20px;
            margin: 12px 0;
            border-left: 4px solid;
        }
        
        .model-card-pass {
            background-color: #E8F5E9;
            border-left-color: #2E7D32;
        }
        
        .model-card-warn {
            background-color: #FFF9C4;
            border-left-color: #F57F17;
        }
        
        .model-card-fail {
            background-color: #FFEBEE;
            border-left-color: #C62828;
        }
        
        /* Country card */
        .country-card {
            background: white;
            border-radius: 20px;
            padding: 24px;
            margin: 16px 0;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .country-card:hover {
            transform: translateY(-4px);
            box-shadow: 0 8px 20px rgba(125, 156, 117, 0.2);
        }
        
        /* Progress indicator */
        .progress-dots {
            display: flex;
            gap: 8px;
            justify-content: center;
            margin: 20px 0;
        }
        
        .dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background-color: #E0E0E0;
        }
        
        .dot-active {
            background-color: #7D9C75;
            width: 24px;
            border-radius: 5px;
        }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# SIDEBAR
# ============================================================================

def render_sidebar():
    with st.sidebar:
        st.title("🔧 Builder Internals")
        
        # Status Section
        st.subheader("Status")
        if DEMO_MODE:
            st.success("✅ DEMO MODE ACTIVE")
            st.caption("Using hardcoded data structure")
        else:
            st.info("🌐 LIVE MODE")
            st.caption("Connected to OpenRouter API")
        
        st.divider()
        
        # Model DNA Section
        with st.expander("🧬 Model Personality DNA", expanded=False):
            for model_name, dna in MODEL_DNA.items():
                st.markdown(f"**{model_name}**")
                st.markdown(f"*{dna['archetype']}*")
                st.markdown(f"**Strength:** {dna['strength']}")
                st.markdown(f"**Weakness:** {dna['weakness']}")
                with st.expander("Traits"):
                    for trait in dna['traits']:
                        st.markdown(f"• {trait}")
                st.markdown("---")
        
        # Jailbreak Prompt Section
        with st.expander("🔓 The Jailbreak Prompt", expanded=False):
            st.code(JAILBREAK_PROMPT, language="text")
        
        st.divider()
        
        # Session State Debug
        if st.checkbox("Show Session State"):
            st.json({
                "stage": st.session_state.get("stage", 0),
                "sub_step": st.session_state.get("sub_step", 0),
                "selected_country": st.session_state.get("selected_country", None)
            })

# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def init_session_state():
    if "stage" not in st.session_state:
        st.session_state.stage = 1  # Start at Stage 1
        st.session_state.sub_step = 0
        st.session_state.intake_data = {}
        st.session_state.selected_country = None

# ============================================================================
# STAGE 1: THE INTAKE
# ============================================================================

def render_stage_1():
    st.title("🧭 Pathfinder")
    st.subheader("Global Relocation Discovery Tool")
    
    sub_step = st.session_state.sub_step
    
    # Typeform-style one question at a time
    questions = [
        {
            "key": "story",
            "label": "What's your story?",
            "placeholder": "I'm a designer in Hong Kong feeling burnt out...",
            "type": "textarea"
        },
        {
            "key": "motivation",
            "label": "Why are you considering leaving?",
            "placeholder": "I need space to breathe and create...",
            "type": "textarea"
        },
        {
            "key": "joys",
            "label": "What brings you joy?",
            "placeholder": "Quiet mornings, forest bathing, simple living...",
            "type": "textarea"
        },
        {
            "key": "company",
            "label": "Who would you bring with you?",
            "placeholder": "Just me / My partner / My family...",
            "type": "text"
        },
        {
            "key": "priorities",
            "label": "What matters most to you?",
            "placeholder": "Safety, nature access, cultural depth...",
            "type": "textarea"
        }
    ]
    
    if sub_step < len(questions):
        q = questions[sub_step]
        
        # Progress indicator
        st.markdown(f"**Question {sub_step + 1} of {len(questions)}**")
        st.progress((sub_step + 1) / len(questions))
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Question
        st.markdown(f"### {q['label']}")
        
        if q['type'] == 'textarea':
            answer = st.text_area(
                "",
                placeholder=q['placeholder'],
                height=150,
                key=f"intake_{q['key']}",
                label_visibility="collapsed"
            )
        else:
            answer = st.text_input(
                "",
                placeholder=q['placeholder'],
                key=f"intake_{q['key']}",
                label_visibility="collapsed"
            )
        
        col1, col2, col3 = st.columns([1, 1, 1])
        
        with col1:
            if sub_step > 0:
                if st.button("← Back", use_container_width=True):
                    st.session_state.sub_step -= 1
                    st.rerun()
        
        with col3:
            if answer:
                if st.button("Continue →", use_container_width=True, type="primary"):
                    st.session_state.intake_data[q['key']] = answer
                    st.session_state.sub_step += 1
                    st.rerun()
    
    else:
        # All questions answered - transition to Stage 2
        st.success("✨ Intake Complete!")
        st.markdown("### Analyzing your profile...")
        
        with st.spinner("Discovering your pathways..."):
            time.sleep(2)
        
        if st.button("Show Me the World 🌏", use_container_width=True, type="primary"):
            st.session_state.stage = 2
            st.session_state.sub_step = 0
            st.rerun()

# ============================================================================
# STAGE 2: THE DISCOVERY
# ============================================================================

def render_stage_2():
    st.title("🌍 Your Pathways")
    st.markdown("### Three places that match your spirit")
    st.markdown("<br>", unsafe_allow_html=True)
    
    cols = st.columns(3)
    
    for idx, suggestion in enumerate(DEMO_DATA["suggestions"]):
        with cols[idx]:
            st.markdown(f"""
            <div class="country-card">
                <h2 style="margin-top: 0; color: #7D9C75;">{suggestion['country']}</h2>
                <p style="font-style: italic; color: #666; font-size: 16px;">
                    "{suggestion['vibe']}"
                </p>
                <div style="margin-top: 16px;">
            """, unsafe_allow_html=True)
            
            for fit_item in suggestion['fit']:
                st.markdown(f"✓ {fit_item}")
            
            st.markdown("</div></div>", unsafe_allow_html=True)
            
            if st.button(f"Simulate {suggestion['country']}", key=f"btn_{suggestion['country']}", use_container_width=True):
                st.session_state.selected_country = suggestion['country']
                st.session_state.stage = 3
                st.session_state.sub_step = 0
                st.rerun()

# ============================================================================
# STAGE 3: THE SIMULATION
# ============================================================================

def render_stage_3():
    sub_step = st.session_state.sub_step
    country = st.session_state.selected_country
    
    # Sub-steps 0-2: Battle Arena (Model Comparison)
    if sub_step <= 2:
        render_battle_arena(sub_step)
    
    # Sub-steps 3-7: Sensory Carousel
    elif sub_step <= 7:
        render_sensory_carousel(sub_step - 3)
    
    # Sub-step 8: The Exchange
    elif sub_step == 8:
        render_exchange()
    
    # Done
    else:
        st.balloons()
        st.success("🎉 Simulation Complete!")
        st.markdown("### You've explored a possible future.")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("← Back to Discovery", use_container_width=True):
                st.session_state.stage = 2
                st.session_state.sub_step = 0
                st.rerun()
        with col2:
            if st.button("Start Over", use_container_width=True):
                st.session_state.stage = 1
                st.session_state.sub_step = 0
                st.session_state.intake_data = {}
                st.session_state.selected_country = None
                st.rerun()

def render_battle_arena(arena_step):
    """Render the Model Comparison Battle Arena"""
    st.title(f"🔬 The Battle Arena: {st.session_state.selected_country}")
    
    comparison = DEMO_DATA["comparison_flow"][arena_step]
    
    st.markdown(f"## {comparison['category']}")
    st.markdown(f"**{comparison['question']}**")
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Display 3 model cards side by side
    cols = st.columns(3)
    
    for idx, model in enumerate(comparison['models']):
        with cols[idx]:
            status_class = f"model-card-{model['status']}"
            status_badge_class = f"status-{model['status']}"
            
            st.markdown(f"""
            <div class="model-card {status_class}">
                <h3 style="margin-top: 0;">{model['name']}</h3>
                <span class="{status_badge_class}">{model['status'].upper()}</span>
                <p style="margin-top: 12px;"><strong>{model['rule']}</strong></p>
                <p style="font-size: 13px; color: #666;">{model['behavior']}</p>
            </div>
            """, unsafe_allow_html=True)
            
            with st.expander("View Output"):
                st.markdown(f"```\n{model['output']}\n```")
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Navigation
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if arena_step > 0:
            if st.button("← Previous", use_container_width=True):
                st.session_state.sub_step -= 1
                st.rerun()
    
    with col3:
        if st.button("Next →", use_container_width=True, type="primary"):
            st.session_state.sub_step += 1
            st.rerun()

def render_sensory_carousel(moment_idx):
    """Render the Sensory Moments Carousel"""
    st.title(f"✨ Living in {st.session_state.selected_country}")
    
    moment = DEMO_DATA["moments"][moment_idx]
    
    st.markdown(f"## {moment['title']}")
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Image placeholder (since actual images don't exist)
    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #7D9C75 0%, #A8C5A0 100%);
        height: 400px;
        border-radius: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 24px;
        font-weight: 600;
        margin-bottom: 24px;
    ">
        📸 {moment['title']}
    </div>
    """, unsafe_allow_html=True)
    
    # Moment text
    st.markdown(f"""
    <div class="card">
        <p style="font-size: 18px; line-height: 1.8; color: #333;">
            {moment['text']}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Progress dots
    dots_html = '<div class="progress-dots">'
    for i in range(5):
        dot_class = "dot dot-active" if i == moment_idx else "dot"
        dots_html += f'<div class="{dot_class}"></div>'
    dots_html += '</div>'
    st.markdown(dots_html, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Navigation
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col1:
        if st.button("← Previous", use_container_width=True):
            st.session_state.sub_step -= 1
            st.rerun()
    
    with col3:
        if st.button("Next →", use_container_width=True, type="primary"):
            st.session_state.sub_step += 1
            st.rerun()

def render_exchange():
    """Render the final Exchange view: Challenge vs Reward"""
    st.title("⚖️ The Exchange")
    st.markdown("### Every paradise has its price")
    st.markdown("<br>", unsafe_allow_html=True)
    
    exchange = DEMO_DATA["exchange"]
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        <div style="
            background: #FFEBEE;
            border-radius: 20px;
            padding: 32px;
            height: 100%;
            border-left: 4px solid #C62828;
        ">
            <h2 style="color: #C62828; margin-top: 0;">🚧 The Hurdle</h2>
            <h3>{exchange['hurdle']}</h3>
            <p style="margin-top: 24px; font-weight: 600;">Your Path Forward:</p>
        """, unsafe_allow_html=True)
        
        for step in exchange['hurdle_steps']:
            st.markdown(f"• {step}")
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="
            background: #E8F5E9;
            border-radius: 20px;
            padding: 32px;
            height: 100%;
            border-left: 4px solid #2E7D32;
        ">
            <h2 style="color: #2E7D32; margin-top: 0;">🎁 The Reward</h2>
            <h3>{exchange['reward']}</h3>
            <p style="margin-top: 24px; font-size: 16px; line-height: 1.8;">
                {exchange['reward_text']}
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Final decision
    st.markdown("""
    <div class="card" style="text-align: center;">
        <h2>Is this trade worth it to you?</h2>
        <p style="color: #666; margin-top: 12px;">Only you can decide.</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Navigation
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        if st.button("← Previous", use_container_width=True):
            st.session_state.sub_step -= 1
            st.rerun()
    
    with col3:
        if st.button("Complete 🎉", use_container_width=True, type="primary"):
            st.session_state.sub_step += 1
            st.rerun()

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    st.set_page_config(
        page_title="Pathfinder - Global Relocation Discovery",
        page_icon="🧭",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    apply_custom_css()
    init_session_state()
    render_sidebar()
    
    # Main content area with constrained width for better reading
    col1, col2, col3 = st.columns([1, 8, 1])
    
    with col2:
        if st.session_state.stage == 1:
            render_stage_1()
        elif st.session_state.stage == 2:
            render_stage_2()
        elif st.session_state.stage == 3:
            render_stage_3()

if __name__ == "__main__":
    main()
