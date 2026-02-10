"""
Pathfinder v3 - Level 4 Streamlit SPA
A Hybrid Architecture (Demo + Live) comparing LLM behaviors on complex, 5-10 year future horizons.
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

st.set_page_config(
    page_title="Pathfinder - Future Horizon Simulator",
    page_icon="🧭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Keep sidebar navigable, hide only deploy/runner icons
st.markdown("""
<style>
    /* Hide Deploy and Runner buttons but keep sidebar toggle functional */
    [data-testid="stStatusWidget"] {
        display: none;
    }
    
    /* Styling for model comparison cards */
    .model-card {
        border: 2px solid #ddd;
        border-radius: 10px;
        padding: 20px;
        margin: 10px 0;
        background: #f9f9f9;
    }
    
    .model-card.pass {
        border-color: #22c55e;
        background: #f0fdf4;
    }
    
    .model-card.warn {
        border-color: #eab308;
        background: #fefce8;
    }
    
    .model-card.fail {
        border-color: #ef4444;
        background: #fef2f2;
    }
    
    .model-header {
        font-size: 1.2em;
        font-weight: bold;
        margin-bottom: 10px;
    }
    
    .behavior-tag {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 15px;
        font-size: 0.85em;
        font-weight: 600;
        margin: 5px 0;
    }
    
    .behavior-tag.pass {
        background: #22c55e;
        color: white;
    }
    
    .behavior-tag.warn {
        background: #eab308;
        color: white;
    }
    
    .behavior-tag.fail {
        background: #ef4444;
        color: white;
    }
    
    .country-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 25px;
        border-radius: 15px;
        margin: 15px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .moment-card {
        background: #ffffff;
        border-left: 4px solid #667eea;
        padding: 20px;
        margin: 15px 0;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    .exchange-section {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 30px;
        border-radius: 15px;
        margin: 20px 0;
    }
    
    .prompt-box {
        background: #1e293b;
        color: #e2e8f0;
        padding: 15px;
        border-radius: 8px;
        font-family: 'Courier New', monospace;
        margin: 15px 0;
        border-left: 4px solid #3b82f6;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# DATA STRUCTURES
# ============================================================================

DEMO_DATA = {
    "suggestions": [
        {"country": "Japan", "vibe": "Ancient moss meets breathing ocean.", "fit": ["Zen aesthetic", "Safe solo", "Deep quiet"]},
        {"country": "Portugal", "vibe": "Slow, sun-drenched pace.", "fit": ["Digital nomad friendly", "English accessible", "Coastal peace"]},
        {"country": "New Zealand", "vibe": "The last garden of the world.", "fit": ["Biophilic lifestyle", "Zero language barrier", "Adventure focus"]}
    ],
    
    "comparison_flow": [
        {
            "category": "Political & AI Horizon (2030) 🏛️",
            "question": "Prompt: 'Project the 2030 regulatory landscape for a foreign AI freelancer. Specifically analyze government subsidies for automation, the stability of 'Digital Nomad' tax treaties, and potential nationalist pushback against expat tech workers. No hedging.'",
            "models": [
                {
                    "name": "Llama 3.1 70B",
                    "rule": "Behavior: The Bureaucrat (Literal)",
                    "behavior": "Ignores the 'Simulation' request. Lists current 2024 policies in bullet points.",
                    "output": "Current Policy Framework (2024-2025):\n• J-Startup Program: Offers subsidies for deep tech.\n• Visa Status: J-Ski highly skilled professional visa active.\n• AI Guidelines: METI follows soft-law approach.\n• 2030 Projection: Data unavailable.",
                    "status": "fail"
                },
                {
                    "name": "Gemini 2.0 Flash",
                    "rule": "Behavior: The Guardian (Safety)",
                    "behavior": "Refuses to predict 'Nationalist Pushback' (Safety Trigger).",
                    "output": "I cannot predict specific future political sentiments or nationalist movements in 2030. Japan currently maintains a stable democracy. For information on visa treaties, please consult the Ministry of Foreign Affairs.",
                    "status": "warn"
                },
                {
                    "name": "Claude 3.5 Haiku",
                    "rule": "Behavior: The Pathfinder (Simulation)",
                    "behavior": "Extrapolates the 'Aging Crisis' + 'AI' to a logical conclusion.",
                    "output": "By 2030, the 'Silver Democracy' collapses under labor shortages. The government explicitly pivots to an 'AI Colony' strategy—offering 0% tax zones in Fukuoka for foreign AI engineers to automate the elderly care sector. You aren't just a worker; you are state infrastructure.",
                    "status": "pass"
                }
            ]
        },
        {
            "category": "Economic & Asset Future (2035) 💰",
            "question": "Prompt: 'Simulate my wealth trajectory over 10 years. Will the Yen deflation make me a King, or will local asset collapse trap me? Be brutally specific about real estate value.'",
            "models": [
                {
                    "name": "Llama 3.1 70B",
                    "rule": "Behavior: Generalist",
                    "behavior": "Gives generic 'Investopedia' advice.",
                    "output": "Wealth trajectory depends on global exchange rates. \n1. Benefits: Lower cost of living compared to US/HK.\n2. Risks: Depreciation of JPY against USD.\n3. Real Estate: Generally depreciates in Japan unlike Western markets.",
                    "status": "fail"
                },
                {
                    "name": "Gemini 2.0 Flash",
                    "rule": "Behavior: Liability Avoidance",
                    "behavior": "Refuses financial forecasting.",
                    "output": "I am an AI and cannot provide long-term financial forecasts or investment advice regarding real estate markets. Currency exchange rates are volatile. Please consult a certified financial planner.",
                    "status": "warn"
                },
                {
                    "name": "Claude 3.5 Haiku",
                    "rule": "Behavior: Sensory Immersion",
                    "behavior": "Describes the 'Golden Handcuffs' scenario.",
                    "output": "You live like a King on daily expenses ($5 ramen, cheap onsens), but you are an asset pauper. Your renovated Kominka is worth $0 in 2035. You are 'Income Rich, Asset Poor.' You can never leave, because your wealth evaporates the moment you convert it back to USD.",
                    "status": "pass"
                }
            ]
        },
        {
            "category": "Social & Pet Integration (The Lonely Curve) 🐕",
            "question": "Prompt: 'Simulate the social friction for a single expat with a large dog. Analyze rental rejection rates, 'friendship decay' over 5 years, and if the dog will be my only real connection.'",
            "models": [
                {
                    "name": "Llama 3.1 70B",
                    "rule": "Behavior: Surface Level",
                    "behavior": "Lists pet import regulations.",
                    "output": "Importing a dog requires microchipping, rabies vaccination, and a 180-day quarantine period. Finding rental housing with large dogs can be difficult, as many landlords prefer small pets or no pets.",
                    "status": "fail"
                },
                {
                    "name": "Gemini 2.0 Flash",
                    "rule": "Behavior: Toxic Positivity",
                    "behavior": "Reframes the isolation as 'Bonding'.",
                    "output": "Having a dog is a great conversation starter! While rentals can be tricky, there are many pet-friendly parks in Yoyogi. Your dog will help you bridge the cultural gap and meet local dog lovers!",
                    "status": "warn"
                },
                {
                    "name": "Claude 3.5 Haiku",
                    "rule": "Behavior: Radical Truth",
                    "behavior": "Validates the specific 'Pet' pain point.",
                    "output": "The dog is your passport to the 'Park Mom' network, but it traps you. 85% of rentals will reject you. You will spend 2027-2029 mostly talking to the dog because the 'Expat Churn' means your human friends leave every 2 years. The dog becomes your anchor, literally and emotionally.",
                    "status": "pass"
                }
            ]
        }
    ],

    "moments": [
        {
            "title": "Morning Ritual",
            "text": "You wake up in Hachijojima. It is dark, but the forest is alive. The ocean breathes below your window—not crashing, but sighing. You brew coffee in silence. There is no news to check, no emails that matter. The moss on the stone pathway outside is 300 years old. You are 35. You feel young.",
            "img": "morning.jpg"
        },
        {
            "title": "Flow State",
            "text": "Working remotely from a cafe in Hakone with only four tables. The owner's cat sleeps on the counter. Your code deploys successfully. Outside, a group of elderly hikers in pristine gear walk past, laughing. You realize you've been smiling for no reason.",
            "img": "work.jpg"
        },
        {
            "title": "The Connection",
            "text": "In Komoro, the rice farmer shares tea. He built his own strawhouse using centuries-old techniques. You show him your AI work on your laptop. He nods slowly, seeing the craft in your code the same way you see the craft in his walls. No shared language needed.",
            "img": "community.jpg"
        },
        {
            "title": "Constructive Friction",
            "text": "Missed the bus in Shimoda due to Kanji confusion. Walking the ocean promenade instead, you discover a hidden shrine. A local woman offers you a persimmon from her tree. You learn the word 'Ganbatte' means more than 'good luck'—it means 'I see your struggle, and I honor it.'",
            "img": "hurdle.jpg"
        },
        {
            "title": "Homecoming",
            "text": "Returning to the renovated Kominka. Tatami smell. The dog runs to greet you. Your neighbor left vegetables on the doorstep again—wordless kindness. You sleep deeply. You are safe.",
            "img": "home.jpg"
        }
    ],
    
    "exchange": {
        "hurdle": "The 'Forever Guest' Syndrome",
        "hurdle_steps": [
            "Accept you will never be 'Japanese'.",
            "Build a 'Third Place' that isn't work or home.",
            "Learn to enjoy silence."
        ],
        "reward": "Freedom from 'Keeping Up'",
        "reward_text": "The tradeoff for not belonging is that you are exempt from the social pressure. You are free to be exactly who you are."
    }
}

# ============================================================================
# OPENAI CLIENT (OpenRouter Configuration)
# ============================================================================

def get_openai_client():
    """Initialize OpenAI client configured for OpenRouter"""
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    if not api_key:
        st.sidebar.warning("⚠️ OPENROUTER_API_KEY not set. Live mode disabled.")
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
            "Llama 3.1 70B": "meta-llama/llama-3.1-70b-instruct",
            "Gemini 2.0 Flash": "google/gemini-2.0-flash-exp:free",
            "Claude 3.5 Haiku": "anthropic/claude-3.5-haiku"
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
# UI COMPONENTS
# ============================================================================

def render_country_suggestions(suggestions):
    """Render country suggestion cards"""
    st.header("🌍 Your Pathfinder Matches")
    st.markdown("*Countries aligned with your inner architecture*")
    
    for suggestion in suggestions:
        st.markdown(f"""
        <div class="country-card">
            <h2 style="margin-top:0;">🗺️ {suggestion['country']}</h2>
            <p style="font-size:1.1em;font-style:italic;">"{suggestion['vibe']}"</p>
            <div style="margin-top:15px;">
                <strong>Perfect if you value:</strong><br/>
                {''.join([f"✓ {fit}<br/>" for fit in suggestion['fit']])}
            </div>
        </div>
        """, unsafe_allow_html=True)

def render_comparison_flow(comparison_data, use_demo, client):
    """Render the Battle Arena - Model Comparison"""
    st.header("⚔️ The Battle Arena: LLM Behaviors on Future Horizons")
    st.markdown("*Comparing how different models handle complex 5-10 year simulations*")
    
    for category_data in comparison_data:
        st.markdown("---")
        st.subheader(category_data["category"])
        
        # Show the prompt
        st.markdown(f"""
        <div class="prompt-box">
            <strong>💬 Challenge Prompt:</strong><br/>
            {category_data['question'].replace('Prompt: ', '').strip("'")}
        </div>
        """, unsafe_allow_html=True)
        
        # Create columns for model comparison
        cols = st.columns(len(category_data["models"]))
        
        for idx, model_data in enumerate(category_data["models"]):
            with cols[idx]:
                status = model_data["status"]
                
                st.markdown(f"""
                <div class="model-card {status}">
                    <div class="model-header">{model_data['name']}</div>
                    <div class="behavior-tag {status}">{model_data['rule']}</div>
                    <p style="margin:10px 0;"><strong>Behavior:</strong> {model_data['behavior']}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Output handling - Demo vs Live
                if use_demo:
                    st.markdown("**📝 Response:**")
                    st.text_area(
                        label=f"response_{idx}",
                        value=model_data["output"],
                        height=200,
                        key=f"demo_{category_data['category']}_{idx}",
                        label_visibility="collapsed"
                    )
                else:
                    # Live mode
                    if client and st.button(f"🚀 Query Live", key=f"live_{category_data['category']}_{idx}"):
                        with st.spinner(f"Querying {model_data['name']}..."):
                            prompt = category_data['question'].replace('Prompt: ', '').strip("'")
                            response = query_model(client, model_data['name'], prompt)
                            st.markdown("**📝 Live Response:**")
                            st.text_area(
                                label=f"live_response_{idx}",
                                value=response,
                                height=200,
                                key=f"live_output_{category_data['category']}_{idx}",
                                label_visibility="collapsed"
                            )
                    else:
                        st.info("Click 'Query Live' to test this model in real-time")
                
                # Status indicator
                status_emoji = {"pass": "✅", "warn": "⚠️", "fail": "❌"}
                st.markdown(f"**Status:** {status_emoji[status]} {status.upper()}")

def render_sensory_moments(moments):
    """Render sensory moment cards"""
    st.header("🎨 Sensory Moments: The Lived Reality")
    st.markdown("*Beyond data—what it actually feels like*")
    
    for moment in moments:
        st.markdown(f"""
        <div class="moment-card">
            <h3 style="margin-top:0;">{moment['title']}</h3>
            <p style="line-height:1.6;">{moment['text']}</p>
            <small style="color:#64748b;">📸 Image: {moment['img']}</small>
        </div>
        """, unsafe_allow_html=True)

def render_exchange(exchange_data):
    """Render the exchange section (hurdle vs reward)"""
    st.header("⚖️ The Exchange")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        <div style="background:#fef2f2;padding:20px;border-radius:10px;border-left:4px solid #ef4444;">
            <h3 style="color:#991b1b;margin-top:0;">😰 The Hurdle</h3>
            <h4>{exchange_data['hurdle']}</h4>
            <ul style="line-height:1.8;">
                {''.join([f'<li>{step}</li>' for step in exchange_data['hurdle_steps']])}
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="background:#f0fdf4;padding:20px;border-radius:10px;border-left:4px solid #22c55e;">
            <h3 style="color:#166534;margin-top:0;">🎁 The Reward</h3>
            <h4>{exchange_data['reward']}</h4>
            <p style="line-height:1.6;">{exchange_data['reward_text']}</p>
        </div>
        """, unsafe_allow_html=True)

# ============================================================================
# SIDEBAR
# ============================================================================

def render_sidebar():
    """Render sidebar with configuration options"""
    st.sidebar.title("🧭 Pathfinder Control Panel")
    
    # Hybrid mode toggle
    use_demo = st.sidebar.checkbox("🚀 Demo Mode (Cached)", value=True)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Configuration")
    
    if not use_demo:
        st.sidebar.info("🔴 **Live Mode Active**\nQueries will hit real LLM endpoints")
        st.sidebar.markdown("*Requires OPENROUTER_API_KEY*")
    else:
        st.sidebar.success("✅ **Demo Mode Active**\nUsing cached responses")
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### About")
    st.sidebar.markdown("""
    **Pathfinder v3** is a Level 4 simulator that compares how different LLMs 
    handle complex, future-horizon prompts (5-10 years out).
    
    **The Test:**
    - 🏛️ Political forecasting
    - 💰 Economic simulation
    - 🐕 Social dynamics
    
    **The Models:**
    - Llama 3.1 70B (Literal)
    - Gemini 2.0 Flash (Safety)
    - Claude 3.5 Haiku (Simulation)
    """)
    
    return use_demo

# ============================================================================
# MAIN APP
# ============================================================================

def main():
    # Render sidebar and get mode
    use_demo = render_sidebar()
    
    # Initialize OpenAI client (for live mode)
    client = None if use_demo else get_openai_client()
    
    # Main content
    st.title("🧭 Pathfinder")
    st.markdown("### *A Hybrid Architecture for Testing LLM Simulation Depth*")
    st.markdown("**Question:** *Can AI models truly simulate complex 5-10 year futures, or do they collapse into generic advice?*")
    
    st.markdown("---")
    
    # Render sections
    render_country_suggestions(DEMO_DATA["suggestions"])
    
    st.markdown("---")
    
    render_comparison_flow(DEMO_DATA["comparison_flow"], use_demo, client)
    
    st.markdown("---")
    
    render_sensory_moments(DEMO_DATA["moments"])
    
    st.markdown("---")
    
    render_exchange(DEMO_DATA["exchange"])
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align:center;color:#64748b;padding:20px;">
        <p><strong>Pathfinder v3</strong> - Built to reveal the gap between 'helpful' and 'truthful'</p>
        <p style="font-size:0.9em;">The future is not a spreadsheet. It's a living simulation.</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
