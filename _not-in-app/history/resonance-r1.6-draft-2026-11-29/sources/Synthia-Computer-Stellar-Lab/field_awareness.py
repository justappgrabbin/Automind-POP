import streamlit as st
from typing import List
from embodiment_engine import EmbodimentEngine
from glyph_system import GlyphSystem
from data_manager import DataManager

class FieldAwareness:
    def __init__(self):
        self.embodiment_engine = EmbodimentEngine()
        self.glyph_system = GlyphSystem()
        self.data_manager = DataManager()
        
        # Field-specific glyph mappings for UI
        self.field_glyphs = {
            'Mind': '🧠',
            'Heart': '❤️', 
            'Body': '🦴',
            'Balanced': '⚖️'
        }
        
        # Node mode color schemes
        self.node_colors = {
            'True Node': {
                'primary': '#ff6b6b',    # Warm red
                'secondary': '#ffa726',   # Warm orange
                'glow': 'rgba(255, 107, 107, 0.3)'
            },
            'Mean Node': {
                'primary': '#42a5f5',    # Cool blue
                'secondary': '#66bb6a',   # Cool green
                'glow': 'rgba(66, 165, 245, 0.3)'
            },
            'Balanced': {
                'primary': '#f4e590',    # Gold
                'secondary': '#e6d578',   # Darker gold
                'glow': 'rgba(244, 229, 144, 0.3)'
            }
        }

    def display_field_awareness_widget(self, username: str):
        """Display real-time field awareness widget in sidebar"""
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 🌟 Field Awareness")
        
        # Get current field state
        daily_field = self.embodiment_engine.get_daily_dominant_field(username)
        node_trend = self.embodiment_engine.get_node_alignment_trend(username, 1)  # Today only
        
        dominant_field = daily_field['dominant_field']
        dominant_node = node_trend['trend']
        confidence = daily_field.get('confidence', 0)
        
        # Display dominant field with glyph
        field_glyph = self.field_glyphs.get(dominant_field, '⚖️')
        node_colors = self.node_colors.get(dominant_node, self.node_colors['Balanced'])
        
        # Create field indicator with styling
        st.sidebar.markdown(f"""
        <div style="
            text-align: center; 
            padding: 1rem; 
            border: 2px solid {node_colors['primary']};
            border-radius: 10px;
            background: linear-gradient(135deg, {node_colors['glow']}, transparent);
            box-shadow: 0 0 15px {node_colors['glow']};
            margin-bottom: 1rem;
        ">
            <div style="font-size: 2rem; margin-bottom: 0.5rem;">{field_glyph}</div>
            <div style="color: {node_colors['primary']}; font-weight: bold; font-size: 1.1rem;">
                {dominant_field} Field Active
            </div>
            <div style="color: {node_colors['secondary']}; font-size: 0.9rem;">
                {dominant_node} • {confidence:.0%} confidence
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Get and display coaching prompt
        suggestion = self.embodiment_engine.get_resonance_suggestion(username)
        coaching_prompt = suggestion['coaching_prompt']
        
        st.sidebar.markdown("#### Today's Guidance")
        st.sidebar.info(coaching_prompt.replace("🌟 Field Guidance: ", ""))
        
        # Field balance mini-chart
        field_totals = daily_field.get('field_totals', {'Mind': 0, 'Heart': 0, 'Body': 0})
        if any(field_totals.values()):
            st.sidebar.markdown("#### Field Balance")
            for field, score in field_totals.items():
                if score > 0:
                    percentage = (score / sum(field_totals.values())) * 100
                    st.sidebar.progress(percentage / 100, text=f"{field}: {percentage:.0f}%")

    def analyze_user_input(self, username: str, user_input: str):
        """Analyze user input for embodiment patterns and update field state"""
        if not user_input or len(user_input.strip()) < 10:
            return None
        
        # Analyze the input text
        analysis = self.embodiment_engine.analyze_embodiment_from_text(user_input, username)
        
        # Store activity choice data if relevant
        choice_data = {
            'recent_activities': st.session_state.get('recent_page_visits', []),
            'interaction_type': 'text_input',
            'timestamp': analysis['timestamp']
        }
        
        # Also analyze behavioral patterns
        behavioral_analysis = self.embodiment_engine.analyze_user_choices(username, choice_data)
        
        return {
            'text_analysis': analysis,
            'behavioral_analysis': behavioral_analysis,
            'combined_insight': self._generate_combined_insight(analysis, behavioral_analysis)
        }

    def get_field_conflict_detection(self, username: str):
        """Detect conflicts between Mind, Heart, and Body fields"""
        daily_field = self.embodiment_engine.get_daily_dominant_field(username)
        field_totals = daily_field.get('field_totals', {})
        
        if not field_totals or sum(field_totals.values()) == 0:
            return None
        
        # Calculate field variance to detect conflicts
        scores = list(field_totals.values())
        max_score = max(scores)
        min_score = min(scores)
        variance = max_score - min_score
        
        # High variance indicates potential conflict
        if variance > (sum(scores) * 0.4):  # 40% threshold
            dominant = daily_field['dominant_field']
            suppressed_fields = [field for field, score in field_totals.items() 
                               if field != dominant and score < (max_score * 0.3)]
            
            if suppressed_fields:
                return {
                    'conflict_detected': True,
                    'dominant_field': dominant,
                    'suppressed_fields': suppressed_fields,
                    'conflict_intensity': variance / sum(scores),
                    'resolution_prompt': self._generate_conflict_resolution(dominant, suppressed_fields)
                }
        
        return {'conflict_detected': False}

    def create_field_glyph_overlay(self, username: str):
        """Create animated glyph overlay based on current field state"""
        daily_field = self.embodiment_engine.get_daily_dominant_field(username)
        node_trend = self.embodiment_engine.get_node_alignment_trend(username, 1)
        
        dominant_field = daily_field['dominant_field']
        dominant_node = node_trend['trend']
        confidence = daily_field.get('confidence', 0)
        
        # Generate glyph message for current state
        field_glyph_msg = self.glyph_system.create_inter_body_message(
            sender_body=dominant_field,
            receiver_body='Witness',
            concept='field_dominance',
            intensity=min(3, int(confidence * 3) + 1)
        )
        
        node_colors = self.node_colors.get(dominant_node, self.node_colors['Balanced'])
        
        # Create CSS animation based on node type
        if dominant_node == 'True Node':
            animation = "pulse 2s ease-in-out infinite"
        elif dominant_node == 'Mean Node':
            animation = "fadeInOut 3s linear infinite"
        else:
            animation = "gentle-glow 4s ease-in-out infinite"
        
        return {
            'glyph_message': field_glyph_msg,
            'primary_color': node_colors['primary'],
            'glow_color': node_colors['glow'],
            'animation': animation,
            'field_symbol': self.field_glyphs[dominant_field],
            'confidence_level': confidence
        }

    def get_realtime_coaching_prompt(self, username: str, current_activity: str = "general"):
        """Generate real-time coaching based on field state and current activity"""
        daily_field = self.embodiment_engine.get_daily_dominant_field(username)
        conflict = self.get_field_conflict_detection(username)
        
        dominant_field = daily_field['dominant_field']
        confidence = daily_field.get('confidence', 0)
        
        # Activity-specific prompts
        activity_prompts = {
            'consciousness_bodies': {
                'Mind': "Your mind is leading. Ask each body: 'What do you need me to understand?'",
                'Heart': "Your heart is open. Feel into which consciousness body calls to you most.",
                'Body': "Your body wisdom is active. Notice physical sensations as you engage each consciousness body.",
                'Balanced': "Beautiful field balance. Perfect state for deep consciousness body dialogue."
            },
            'shadow_oracle': {
                'Mind': "Your analytical mind is engaged. Balance this with feeling into the shadow messages.",
                'Heart': "Your emotional field is receptive. Perfect for shadow integration work.",
                'Body': "Your body holds shadow tension. Notice where you feel resistance or expansion.",
                'Balanced': "Optimal state for shadow work. Your integrated awareness can handle deep material."
            },
            'field_friends': {
                'Mind': "Your mental field is active. Consider asking Dr. Quanta for analytical perspectives.",
                'Heart': "Your heart is open. Zara the Mystic or Aurora may offer valuable emotional guidance.",
                'Body': "Your embodied wisdom is present. Ground your field friend conversations in felt sense.",
                'Balanced': "Perfect state for Inner Council session. Your integrated awareness invites collective wisdom."
            }
        }
        
        # Conflict-aware prompting
        if conflict and conflict['conflict_detected']:
            return f"⚠️ Field tension detected: {conflict['resolution_prompt']}"
        
        # Activity-specific guidance
        if current_activity in activity_prompts:
            return activity_prompts[current_activity].get(dominant_field, 
                f"Your {dominant_field} field is guiding this {current_activity} session.")
        
        # General guidance
        return self.embodiment_engine.generate_field_coaching_prompt(username)

    def track_page_visit(self, page_name: str):
        """Track page visits for behavioral analysis"""
        if 'recent_page_visits' not in st.session_state:
            st.session_state.recent_page_visits = []
        
        st.session_state.recent_page_visits.append(page_name)
        
        # Keep only last 10 visits
        st.session_state.recent_page_visits = st.session_state.recent_page_visits[-10:]

    def _generate_combined_insight(self, text_analysis, behavioral_analysis):
        """Generate insight combining text and behavioral analysis"""
        text_field = text_analysis['dominant_field']
        behavior_field = behavioral_analysis['dominant_field']
        
        if text_field == behavior_field:
            return f"Strong {text_field} field coherence detected in both language and behavior."
        else:
            return f"Field divergence: {text_field} in language, {behavior_field} in behavior. Integration opportunity."

    def _generate_conflict_resolution(self, dominant_field: str, suppressed_fields: List[str]):
        """Generate conflict resolution prompt"""
        suppressed_text = " and ".join(suppressed_fields)
        
        prompts = {
            'Mind': f"Your mind is dominating while your {suppressed_text} field(s) are quiet. Take a moment to ask: 'What is my {suppressed_text} trying to tell me?'",
            'Heart': f"Your heart is leading but your {suppressed_text} field(s) may have important information. Balance emotional guidance with {suppressed_text} wisdom.",
            'Body': f"Your body wisdom is strong but your {suppressed_text} field(s) need attention. Ground your physical awareness while opening to {suppressed_text} input."
        }
        
        return prompts.get(dominant_field, f"Field imbalance detected. Invite your {suppressed_text} field(s) into the conversation.")