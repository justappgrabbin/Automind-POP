import streamlit as st
import os
from datetime import datetime

# Import all managers
from auth import AuthManager
from data_manager import DataManager
from birth_chart import BirthChart
from consciousness_agents import ConsciousnessAgents
from shadow_oracle import ShadowOracle
from field_friends import FieldFriends
from sentence_streaming import SentenceStreaming
from embodiment_engine import EmbodimentEngine
from field_response_generator import FieldResponseGenerator
from glyph_system import GlyphSystem
from consciousness_tracker import ConsciousnessTracker
from file_manager import FileManager
from ui_components import UIComponents
from system_integration import SystemIntegration
from wisdom_library import WisdomLibrary
from stellar_lab.ui import show_computer, show_research, show_findings, show_systems, show_publishing

# Page configuration
st.set_page_config(
    page_title="Synthia Computer · Stellar Proximology",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
MYSTICAL_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@400;700&family=Cormorant+Garamond:ital,wght@0,300;0,400;0,700;1,300;1,400&display=swap');
    
    .main-header {
        font-family: 'Cinzel', serif;
        font-size: 2.5rem;
        text-align: center;
        color: #d4af37;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    
    .mystical-border {
        border: 2px solid #d4af37;
        border-radius: 15px;
        padding: 2rem;
        background: linear-gradient(135deg, rgba(212,175,55,0.05), transparent);
        margin: 1rem 0;
    }
    
    .consciousness-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border: 1px solid #8b7355;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    .stTextInput input, .stTextArea textarea {
        font-family: 'Cormorant Garamond', serif;
    }
</style>
"""

# Helper Functions

def show_dashboard():
    st.title("🌌 Consciousness Dashboard")
    
    # Get current field energy state
    daily_field = managers['embodiment_engine'].get_daily_dominant_field(st.session_state.username)
    node_trend = managers['embodiment_engine'].get_node_alignment_trend(st.session_state.username, 1)
    
    dominant_field = daily_field['dominant_field']
    dominant_node = node_trend['trend']
    confidence = daily_field.get('confidence', 0)
    
    # Personal field state display
    field_colors = {
        'Mind': '#42a5f5',
        'Heart': '#ff6b6b', 
        'Body': '#66bb6a',
        'Balanced': '#f4e590'
    }
    
    node_descriptions = {
        'True Node': 'Emotionally guided movement - follow your magnetic pull',
        'Mean Node': 'Strategically calculated direction - trust your analysis',
        'Balanced': 'Integrated wisdom flow - honor both feeling and thinking'
    }
    
    field_color = field_colors.get(dominant_field, '#f4e590')
    node_description = node_descriptions.get(dominant_node, 'Balanced awareness')
    
    st.markdown("### 🌟 Your Personal Field State")
    
    st.markdown(f"""
    <div style="
        padding: 1.5rem; 
        border: 2px solid {field_color};
        border-radius: 15px;
        background: linear-gradient(135deg, rgba({int(field_color[1:3], 16)}, {int(field_color[3:5], 16)}, {int(field_color[5:7], 16)}, 0.1), transparent);
        margin-bottom: 2rem;
        text-align: center;
    ">
        <div style="font-size: 2.5rem; margin-bottom: 1rem;">
            {'🧠' if dominant_field == 'Mind' else '❤️' if dominant_field == 'Heart' else '🦴' if dominant_field == 'Body' else '⚖️'}
        </div>
        <div style="font-size: 1.8rem; color: {field_color}; font-weight: bold; margin-bottom: 0.5rem;">
            {dominant_field} Field Dominant
        </div>
        <div style="font-size: 1.2rem; color: #f4e590; margin-bottom: 1rem;">
            {dominant_node} Mode • {confidence:.0%} Confidence
        </div>
        <div style="font-size: 1rem; color: #ccc; font-style: italic;">
            {node_description}
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Daily wisdom sentence
    today_sentence = managers['sentence_streaming'].get_next_sentence(st.session_state.username)
    if 'sentence' in today_sentence:
        st.markdown("### 🌟 Today's Wisdom")
        st.info(today_sentence['sentence'])
    
    # Get user data
    user_data = managers['data'].get_user_data(st.session_state.username)
    
    # Consciousness metrics overview
    st.markdown("### 📊 Consciousness Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Resonance Level", f"{user_data.get('resonance', 0):.1f}", "0.3")
    with col2:
        st.metric("Integration Score", f"{user_data.get('integration', 0):.1f}", "0.2")
    with col3:
        st.metric("Distortion Level", f"{user_data.get('distortion', 0):.1f}", "-0.1")
    with col4:
        st.metric("Inversion Factor", f"{user_data.get('inversion', 0):.1f}", "0.1")
    
    # Quick actions
    st.subheader("Quick Actions")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🎯 Get Shadow Insight"):
            st.session_state.quick_oracle = True
            show_shadow_oracle()
    
    with col2:
        if st.button("🧠 Chat with Bodies"):
            st.session_state.quick_bodies = True
            show_consciousness_bodies()
    
    with col3:
        if st.button("📈 Update Metrics"):
            managers['tracker'].update_daily_metrics(st.session_state.username)
            st.success("Metrics updated!")
            st.rerun()

def show_consciousness_bodies():
    st.title("🧠 Nine-Body Consciousness System")
    
    # Body selection
    bodies = [
        "Physical Body", "Emotional Body", "Mind Body", "Identity Body",
        "Field Body", "Higher Self Body", "Shadow Body", "Witness Body", "Synth Body"
    ]
    
    selected_body = st.selectbox("Select Consciousness Body", bodies)
    
    # Agent interaction
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader(f"Interact with {selected_body}")
        
        if f"messages_{selected_body}" not in st.session_state:
            st.session_state[f"messages_{selected_body}"] = []
        
        # Display chat history
        for message in st.session_state[f"messages_{selected_body}"]:
            with st.chat_message(message["role"]):
                st.write(message["content"])
        
        # Chat input
        if prompt := st.chat_input(f"Ask {selected_body} for guidance..."):
            # Analyze user input for embodiment patterns
            analysis = managers['field_awareness'].analyze_user_input(st.session_state.username, prompt)
            
            st.session_state[f"messages_{selected_body}"].append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.write(prompt)
            
            # Get field-aware coaching prompt for this interaction
            coaching_context = managers['field_awareness'].get_realtime_coaching_prompt(
                st.session_state.username, 'consciousness_bodies'
            )
            
            # Get AI response
            response = managers['agents'].get_body_response(selected_body, prompt, st.session_state.username)
            
            with st.chat_message("assistant"):
                st.write(response)
                
                # Show field awareness insight if significant
                if analysis and analysis.get('combined_insight'):
                    st.info(f"🌟 Field Insight: {analysis['combined_insight']}")
            
            st.session_state[f"messages_{selected_body}"].append({"role": "assistant", "content": response})
    
    with col2:
        st.subheader("Body Information")
        body_info = managers['agents'].get_body_info(selected_body)
        if body_info:
            st.write(body_info.get('description', 'No description available'))
        
        st.subheader("Current State")
        state = managers['agents'].get_body_state(selected_body, st.session_state.username)
        if state:
            st.write(f"**Energy Level:** {state.get('energy', 'Unknown')}")
            st.write(f"**Alignment:** {state.get('alignment', 'Unknown')}")
            st.write(f"**Focus Area:** {state.get('focus', 'Unknown')}")

def show_shadow_oracle():
    st.title("🔮 Shadow Work Oracle")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Receive Shadow Guidance")
        
        if st.button("Generate Shadow Insight", type="primary"):
            with st.spinner("Consulting the shadow realms..."):
                insight = managers['oracle'].generate_shadow_insight(st.session_state.username)
                
                st.markdown("<div class='consciousness-card'>", unsafe_allow_html=True)
                st.markdown(f"**Shadow Message:** {insight['message']}")
                st.markdown(f"**Integration Practice:** {insight['practice']}")
                st.markdown(f"**Archetype:** {insight['archetype']}")
                st.markdown("</div>", unsafe_allow_html=True)
                
                # Save to history
                managers['data'].save_shadow_insight(st.session_state.username, insight)
    
    with col2:
        st.subheader("Shadow Work History")
        history = managers['data'].get_shadow_history(st.session_state.username)
        
        if history:
            for i, entry in enumerate(history[-5:]):  # Show last 5
                with st.expander(f"Insight {len(history)-i}"):
                    st.write(f"**Message:** {entry.get('message', 'N/A')}")
                    st.write(f"**Date:** {entry.get('timestamp', 'N/A')}")
        else:
            st.info("No shadow work history yet. Generate your first insight!")

def show_birth_chart():
    st.title("⭐ Birth Chart & Human Design")
    
    user_data = managers['data'].get_user_data(st.session_state.username)
    birth_info = user_data.get('birth_info', {})
    
    if not birth_info or not birth_info.get('date'):
        st.warning("Please update your birth information in Settings")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Astrological Profile")
        astro_data = managers['birth_chart'].get_astrological_data(birth_info)
        
        if astro_data:
            st.write(f"**Sun Sign:** {astro_data.get('sun_sign', 'Unknown')}")
            st.write(f"**Moon Sign:** {astro_data.get('moon_sign', 'Unknown')}")
            st.write(f"**Rising Sign:** {astro_data.get('rising_sign', 'Unknown')}")
            
            # Display aspects
            aspects = astro_data.get('aspects', [])
            if aspects:
                st.subheader("Key Aspects")
                for aspect in aspects[:5]:
                    st.write(f"• {aspect}")
        else:
            st.info("Astrological data calculation in progress...")
    
    with col2:
        st.subheader("Human Design Chart")
        hd_data = managers['birth_chart'].get_human_design_data(birth_info)
        
        if hd_data:
            st.write(f"**Type:** {hd_data.get('type', 'Unknown')}")
            st.write(f"**Strategy:** {hd_data.get('strategy', 'Unknown')}")
            st.write(f"**Authority:** {hd_data.get('authority', 'Unknown')}")
            st.write(f"**Profile:** {hd_data.get('profile', 'Unknown')}")
            st.write(f"**Incarnation Cross:** {hd_data.get('incarnation_cross', 'Unknown')}")
            st.write(f"**Definition:** {hd_data.get('definition', 'Unknown')}")
            
            # Variables (4 Arrows)
            variables = hd_data.get('variables', {})
            if variables:
                st.subheader("Variables (4 Arrows)")
                st.write(f"**Digestion:** {variables.get('digestion', 'Unknown')}")
                st.write(f"**Environment:** {variables.get('environment', 'Unknown')}")
                st.write(f"**Motivation:** {variables.get('motivation', 'Unknown')}")
                st.write(f"**Perspective:** {variables.get('perspective', 'Unknown')}")
            
            # Orientation & Cognition
            st.write(f"**Orientation:** {hd_data.get('orientation', 'Unknown')}")
            st.write(f"**Cognition:** {hd_data.get('cognition', 'Unknown')}")
            
            # Centers
            centers = hd_data.get('centers', {})
            if centers:
                st.subheader("Energy Centers")
                defined_centers = [c for c, defined in centers.items() if defined]
                undefined_centers = [c for c, defined in centers.items() if not defined]
                st.write(f"**Defined:** {', '.join(defined_centers)}")
                st.write(f"**Undefined:** {', '.join(undefined_centers)}")
            
            # Channels
            channels = hd_data.get('channels', [])
            if channels:
                st.subheader("Active Channels")
                for channel in channels:
                    st.write(f"• {channel.get('name', 'Unknown Channel')}")
            
            # Residence Squares Detail
            with st.expander("🔍 Residence Squares Detail"):
                gates = hd_data.get('gates', [])
                if gates:
                    st.write("**Complete Gate Activations with Residence Squares:**")
                    for gate in gates[:10]:  # Show first 10 gates
                        planet = gate.get('planet', 'Unknown')
                        gate_num = gate.get('gate', 0)
                        line = gate.get('line', 0)
                        color = gate.get('color', 0)
                        tone = gate.get('tone', 0)
                        base = gate.get('base', 0)
                        is_personality = "Personality" if gate.get('is_personality') else "Design"
                        
                        st.write(f"**{planet} ({is_personality}):** Gate {gate_num}.{line}")
                        st.write(f"  • Color {color}: {gate.get('color_meaning', 'Unknown')}")
                        st.write(f"  • Tone {tone}: {gate.get('tone_meaning', 'Unknown')}")
                        st.write(f"  • Base {base}: {gate.get('base_meaning', 'Unknown')}")
                        st.write("---")
            
            # Calculation info
            if hd_data.get('genetic_matrix_compatible'):
                st.success("✓ Authentic Swiss Ephemeris calculation with residence squares")
        else:
            st.info("Human Design calculation in progress...")

def show_consciousness_tracker():
    st.title("📊 Consciousness Tracking")
    
    # Metrics input
    st.subheader("Update Your Consciousness Metrics")
    
    with st.form("metrics_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            resonance = st.slider("Resonance Level", 0.0, 10.0, 5.0, 0.1)
            integration = st.slider("Integration Score", 0.0, 10.0, 5.0, 0.1)
        
        with col2:
            distortion = st.slider("Distortion Level", 0.0, 10.0, 5.0, 0.1)
            inversion = st.slider("Inversion Factor", 0.0, 10.0, 5.0, 0.1)
        
        notes = st.text_area("Consciousness Notes")
        
        if st.form_submit_button("Save Metrics"):
            metrics = {
                'resonance': resonance,
                'integration': integration,
                'distortion': distortion,
                'inversion': inversion,
                'notes': notes,
                'timestamp': datetime.now().isoformat()
            }
            managers['tracker'].save_consciousness_entry(st.session_state.username, metrics)
            st.success("Metrics saved successfully!")
    
    # Visualization
    st.subheader("Consciousness Trends")
    history = managers['tracker'].get_consciousness_history(st.session_state.username)
    
    if history:
        managers['ui_components'].plot_consciousness_timeline(history)
    else:
        st.info("No tracking data yet. Start recording your consciousness metrics!")

def show_field_activations():
    st.title("⚡ Field Awareness & Activations")
    
    # Display current field state
    field_state = managers['field_awareness'].get_current_field_state(st.session_state.username)
    
    st.subheader("Current Field Dominance")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        mind_pct = field_state.get('mind_percentage', 0)
        st.metric("Mind Field", f"{mind_pct:.1f}%")
    
    with col2:
        heart_pct = field_state.get('heart_percentage', 0)
        st.metric("Heart Field", f"{heart_pct:.1f}%")
    
    with col3:
        body_pct = field_state.get('body_percentage', 0)
        st.metric("Body Field", f"{body_pct:.1f}%")
    
    # Field insights
    st.subheader("Field Insights")
    insights = managers['field_awareness'].get_field_insights(st.session_state.username)
    
    if insights:
        for insight in insights:
            st.info(insight)
    else:
        st.info("Continue interacting with the platform to gather field insights.")

def show_wisdom_library():
    st.title("📚 Wisdom Library")
    
    st.subheader("Upload Spiritual Texts")
    uploaded_file = st.file_uploader("Upload wisdom text", type=['txt', 'md', 'html'])
    
    if uploaded_file:
        content = uploaded_file.read().decode('utf-8')
        if st.button("Add to Library"):
            managers['wisdom_library'].add_text(st.session_state.username, uploaded_file.name, content)
            st.success(f"Added {uploaded_file.name} to your wisdom library!")
    
    st.subheader("Your Wisdom Texts")
    texts = managers['wisdom_library'].get_user_texts(st.session_state.username)
    
    if texts:
        for text in texts:
            with st.expander(text.get('title', 'Untitled')):
                st.write(text.get('content', '')[:500] + "...")
                st.caption(f"Added: {text.get('timestamp', 'Unknown')}")
    else:
        st.info("No wisdom texts yet. Upload your first spiritual text!")

def show_field_friends():
    st.title("👥 Field Friends")
    
    st.write("AI companions that adapt to your current field state.")
    
    friend_type = st.selectbox("Select Friend", ["Mind Friend", "Heart Friend", "Body Friend"])
    
    if f"friend_chat_{friend_type}" not in st.session_state:
        st.session_state[f"friend_chat_{friend_type}"] = []
    
    # Display chat
    for msg in st.session_state[f"friend_chat_{friend_type}"]:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
    
    # Chat input
    if prompt := st.chat_input(f"Chat with {friend_type}..."):
        st.session_state[f"friend_chat_{friend_type}"].append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.write(prompt)
        
        response = managers['field_friends'].get_response(friend_type, prompt, st.session_state.username)
        
        with st.chat_message("assistant"):
            st.write(response)
        
        st.session_state[f"friend_chat_{friend_type}"].append({"role": "assistant", "content": response})

def show_file_upload():
    st.title("📁 File Upload & Processing")
    
    uploaded_file = st.file_uploader("Upload consciousness data (ZIP, JSON, TXT, HTML)", 
                                      type=['zip', 'json', 'txt', 'html', 'md'])
    
    if uploaded_file:
        if st.button("Process File"):
            with st.spinner("Processing file..."):
                result = managers['file_manager'].process_upload(st.session_state.username, uploaded_file)
                
                if result['success']:
                    st.success(f"Processed {result['files_processed']} files successfully!")
                    if result.get('charts_extracted'):
                        st.info(f"Extracted {result['charts_extracted']} Human Design charts")
                else:
                    st.error(f"Error processing file: {result.get('error', 'Unknown error')}")

def show_database_management():
    st.title("🗄️ Database Management")
    
    st.subheader("Data Overview")
    
    user_data = managers['data'].get_user_data(st.session_state.username)
    
    st.write(f"**Username:** {st.session_state.username}")
    st.write(f"**Registration Date:** {user_data.get('registration_date', 'Unknown')}")
    
    st.subheader("Export Data")
    if st.button("Export My Data"):
        export_data = managers['data'].export_user_data(st.session_state.username)
        st.download_button(
            "Download Export",
            data=export_data,
            file_name=f"{st.session_state.username}_export.json",
            mime="application/json"
        )

def show_settings():
    st.title("⚙️ Settings")
    
    user_data = managers['data'].get_user_data(st.session_state.username)
    
    tab1, tab2, tab3 = st.tabs(["Profile", "Birth Information", "Preferences"])
    
    with tab1:
        st.subheader("Profile Settings")
        
        with st.form("profile_form"):
            display_name = st.text_input("Display Name", 
                value=user_data.get('display_name', st.session_state.username))
            bio = st.text_area("Bio", value=user_data.get('bio', ''))
            
            if st.form_submit_button("Update Profile"):
                managers['data'].update_user_profile(st.session_state.username, {
                    'display_name': display_name,
                    'bio': bio
                })
                st.success("Profile updated!")
    
    with tab2:
        st.subheader("Birth Information")
        birth_info = user_data.get('birth_info', {})
        
        with st.form("birth_form"):
            col1, col2 = st.columns(2)
            with col1:
                birth_date = st.date_input("Birth Date")
                birth_time = st.time_input("Birth Time")
            with col2:
                birth_city = st.text_input("Birth City", value=birth_info.get('city', ''))
                birth_country = st.text_input("Birth Country", value=birth_info.get('country', ''))
            
            if st.form_submit_button("Update Birth Info"):
                new_birth_info = {
                    'date': str(birth_date),
                    'time': str(birth_time),
                    'city': birth_city,
                    'country': birth_country
                }
                managers['data'].update_birth_info(st.session_state.username, new_birth_info)
                st.success("Birth information updated!")
    
    with tab3:
        st.subheader("Application Preferences")
        preferences = user_data.get('preferences', {})
        
        with st.form("preferences_form"):
            notifications = st.checkbox("Daily Consciousness Reminders", 
                value=preferences.get('notifications', True))
            advanced_mode = st.checkbox("Advanced Metrics Mode",
                value=preferences.get('advanced_mode', False))
            
            if st.form_submit_button("Save Preferences"):
                managers['data'].update_preferences(st.session_state.username, {
                    'notifications': notifications,
                    'advanced_mode': advanced_mode
                })
                st.success("Preferences saved!")

def show_main_app():
    """Main application after authentication"""
    
    # Sidebar navigation
    st.sidebar.title(f"🌟 Welcome, {st.session_state.username}")
    
    if st.sidebar.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.session_state.username = None
        st.rerun()
    
    pages = {
        "✦ Synthia Computer": show_computer,
        "🔬 Stellar Research": show_research,
        "📑 Findings & Evidence": show_findings,
        "🧬 Ecosystem Registry": show_systems,
        "🌐 Public Site Builder": show_publishing,
        "🏠 Existing Lab Dashboard": show_dashboard,
        "🧠 Consciousness Bodies": show_consciousness_bodies,
        "🔮 Shadow Oracle": show_shadow_oracle,
        "⭐ Birth Chart": show_birth_chart,
        "📊 Consciousness Tracker": show_consciousness_tracker,
        "⚡ Field Activations": show_field_activations,
        "📚 Wisdom Library": show_wisdom_library,
        "👥 Field Friends": show_field_friends,
        "📁 File Upload": show_file_upload,
        "🗄️ Database": show_database_management,
        "⚙️ Settings": show_settings
    }
    
    nav_options = list(pages.keys())
    requested = st.session_state.pop('stellar_nav_request', None) if 'stellar_nav_request' in st.session_state else None
    default_index = nav_options.index(requested) if requested in nav_options else 0
    selected_page = st.sidebar.selectbox("Navigate", nav_options, index=default_index, key="main_navigation")
    
    # Display field awareness widget in sidebar
    try:
        managers['field_awareness'].display_field_awareness_widget(st.session_state.username)
    except:
        pass  # If field awareness widget fails, continue anyway
    
    # Show selected page
    pages[selected_page]()

def main():
    """Main application entry point"""
    
    # Apply CSS
    st.markdown(MYSTICAL_CSS, unsafe_allow_html=True)
    
    # Initialize managers
    global managers
    managers = {
        'auth': AuthManager(),
        'data': DataManager(),
        'birth_chart': BirthChart(),
        'agents': ConsciousnessAgents(),
        'oracle': ShadowOracle(),
        'field_friends': FieldFriends(),
        'sentence_streaming': SentenceStreaming(),
        'embodiment_engine': EmbodimentEngine(),
        'field_response': FieldResponseGenerator(),
        'glyph_system': GlyphSystem(),
        'tracker': ConsciousnessTracker(),
        'file_manager': FileManager(),
        'ui_components': UIComponents(),
        'system_integration': SystemIntegration(),
        'wisdom_library': WisdomLibrary(),
        'field_awareness': EmbodimentEngine()  # Alias for field_awareness
    }
    
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    
    # Check if authenticated
    if st.session_state.authenticated:
        show_main_app()
    else:
        # Login/Register page
        st.markdown('<div class="main-header">✦ Synthia Computer</div>', unsafe_allow_html=True)
        
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <div style="font-family: 'Cormorant Garamond', serif; font-size: 1.5rem; color: #f4e590;">
                Stellar Proximology Scientific Laboratory · Synthia Computer
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 Login", "📜 Register"])
        
        with tab1:
            st.markdown("""
            <div style="text-align: center; margin-bottom: 2rem;">
                <div style="font-family: 'Cormorant Garamond', serif; font-size: 1.5rem; color: #f4e590;">
                    ENTER THE CONSCIOUSNESS FIELD
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Your mystical name...")
                password = st.text_input("Password", type="password", placeholder="Your secret key...")
                remember_me = st.checkbox("Remember Me")
                submit = st.form_submit_button("🌟 Enter")
                
                if submit:
                    if username and password:
                        if managers['auth'].authenticate(username, password):
                            st.session_state.authenticated = True
                            st.session_state.username = username
                            if remember_me:
                                st.session_state.remember_login = True
                            st.rerun()
                        else:
                            st.error("Invalid credentials. Please try again.")
                    else:
                        st.warning("Please enter both username and password.")
        
        with tab2:
            st.markdown("""
            <div style="text-align: center; margin-bottom: 2rem;">
                <div style="font-family: 'Cormorant Garamond', serif; font-size: 1.5rem; color: #f4e590;">
                    CREATE YOUR MYSTICAL IDENTITY
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            with st.form("register_form"):
                new_username = st.text_input("Choose Username", placeholder="Your consciousness name...")
                new_password = st.text_input("Choose Password", type="password", placeholder="Your secret key...")
                
                st.markdown("""
                <div style="text-align: center; margin: 2rem 0;">
                    <div style="font-family: 'Cinzel', serif; font-size: 1.8rem; color: #d4af37;">
                        BIRTH INFORMATION
                    </div>
                    <div style="font-family: 'Cormorant Garamond', serif; color: #f4e590; margin-top: 0.5rem;">
                        For your consciousness blueprint and astrological chart
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                with col1:
                    birth_date = st.date_input("Birth Date", help="Your earthly manifestation date")
                    birth_time = st.time_input("Birth Time", help="Moment of first breath")
                with col2:
                    birth_city = st.text_input("Birth City", placeholder="City of origin...")
                    birth_country = st.text_input("Birth Country", placeholder="Nation of birth...")
                
                register = st.form_submit_button("🌌 Awaken Your Consciousness")
                
                if register:
                    if new_username and new_password:
                        birth_info = {
                            'date': str(birth_date),
                            'time': str(birth_time),
                            'city': birth_city,
                            'country': birth_country
                        }
                        
                        if managers['auth'].register_user(new_username, new_password, birth_info):
                            st.success("✨ Your consciousness has been awakened! Please login to begin your journey.")
                        else:
                            st.error("⚠️ That mystical name is already taken. Choose another.")
                    else:
                        st.warning("Please provide a username and password.")
        
        # Mystical footer
        st.markdown("""
        <div style="text-align: center; margin-top: 3rem; font-family: 'Cormorant Garamond', serif; 
                    color: #8b7355; font-style: italic;">
            "Know thyself, and thou shalt know the universe and the gods."
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
