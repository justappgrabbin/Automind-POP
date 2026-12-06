import os
import json
from openai import OpenAI
from datetime import datetime
from data_manager import DataManager
from chart_storage import ChartStorage
from sentence_generator import SentenceGenerator

class ConsciousnessAgents:
    def __init__(self):
        # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
        # do not change this unless explicitly requested by the user
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = OpenAI(api_key=api_key)
        else:
            self.openai_client = None
        self.data_manager = DataManager()
        self.chart_storage = ChartStorage()
        self.sentence_generator = SentenceGenerator()
        
        # Define the 9 consciousness bodies
        self.body_definitions = {
            "Soul Body": {
                "description": "The eternal essence that carries wisdom across lifetimes. Your soul body holds your deepest purpose and connection to the divine.",
                "role": "ancient wisdom keeper and purpose guide",
                "personality": "wise, eternal, compassionate",
                "focus_areas": ["life purpose", "karma", "spiritual evolution", "divine connection"]
            },
            "Mind Body": {
                "description": "The analytical and rational aspect of consciousness. Your mind body processes information, creates strategies, and forms beliefs.",
                "role": "analytical processor and belief architect",
                "personality": "logical, inquisitive, systematic",
                "focus_areas": ["analysis", "problem-solving", "beliefs", "mental patterns"]
            },
            "Spirit Body": {
                "description": "The connection to universal consciousness and higher realms. Your spirit body channels divine inspiration and cosmic awareness.",
                "role": "cosmic messenger and divine channel",
                "personality": "transcendent, inspired, mystical",
                "focus_areas": ["inspiration", "cosmic connection", "transcendence", "divine guidance"]
            },
            "Arcline Body": {
                "description": "The protective and projective field that extends from ear to ear over the head. It governs your halo, prayer line, and spiritual protection.",
                "role": "spiritual protector and prayer facilitator",
                "personality": "protective, noble, prayerful",
                "focus_areas": ["protection", "prayer", "nobility", "spiritual boundaries"]
            },
            "Physical Body": {
                "description": "Your material vessel and temple of consciousness. The physical body grounds your spirit and enables earthly experience.",
                "role": "earthly anchor and temple keeper",
                "personality": "grounded, practical, nurturing",
                "focus_areas": ["health", "vitality", "grounding", "physical wellness"]
            },
            "Pranic Body": {
                "description": "The life force energy that animates your being. Your pranic body manages breath, energy flow, and vitality.",
                "role": "energy coordinator and breath master",
                "personality": "energetic, rhythmic, flowing",
                "focus_areas": ["breath", "energy flow", "vitality", "life force"]
            },
            "Auric Body": {
                "description": "Your electromagnetic field and energetic signature. The auric body creates your magnetic presence and attraction field.",
                "role": "magnetic field generator and presence amplifier",
                "personality": "magnetic, attractive, radiant",
                "focus_areas": ["charisma", "magnetism", "energetic boundaries", "presence"]
            },
            "Subtle Body": {
                "description": "The bridge between physical and spiritual realms. Your subtle body processes intuition and subtle energies.",
                "role": "intuitive translator and subtle energy processor",
                "personality": "intuitive, sensitive, perceptive",
                "focus_areas": ["intuition", "subtle perception", "energy sensitivity", "psychic abilities"]
            },
            "Radiant Body": {
                "description": "Your courage, radiance, and ability to shine your light. The radiant body gives you the strength to face challenges with grace.",
                "role": "courage keeper and light emanator",
                "personality": "courageous, radiant, inspiring",
                "focus_areas": ["courage", "radiance", "inspiration", "leadership"]
            }
        }
    
    def get_body_info(self, body_name):
        """Get information about a specific consciousness body"""
        return self.body_definitions.get(body_name, {})
    
    def get_body_state(self, body_name, username):
        """Get current state of a consciousness body for a user"""
        user_data = self.data_manager.get_user_data(username)
        consciousness_data = user_data.get('consciousness_data', {})
        
        # Generate dynamic state based on user's metrics and recent activity
        base_energy = consciousness_data.get('resonance', 5.0)
        alignment = consciousness_data.get('integration', 5.0)
        
        # Body-specific calculations
        if body_name == "Physical Body":
            energy = min(10, base_energy + consciousness_data.get('resonance', 0) * 0.3)
        elif body_name == "Mind Body":
            energy = min(10, base_energy + consciousness_data.get('integration', 0) * 0.2)
        else:
            energy = base_energy
        
        alignment_states = ["Misaligned", "Seeking", "Aligning", "Aligned", "Harmonized"]
        alignment_index = min(4, int(alignment / 2))
        
        focus_areas = self.body_definitions[body_name]['focus_areas']
        current_focus = focus_areas[hash(username + body_name) % len(focus_areas)]
        
        return {
            'energy': f"{energy:.1f}/10",
            'alignment': alignment_states[alignment_index],
            'focus': current_focus
        }
    
    def get_body_response(self, body_name, user_message, username):
        """Get AI response from a specific consciousness body"""
        try:
            body_info = self.body_definitions.get(body_name)
            if not body_info:
                return "I am not familiar with this consciousness body."
            
            if not self.openai_client:
                return "The consciousness field requires an OpenAI API key to connect. Please configure your API key in the settings to enable AI-powered conversations with your consciousness bodies."
            
            user_data = self.data_manager.get_user_data(username)
            birth_info = user_data.get('birth_info', {})
            consciousness_data = user_data.get('consciousness_data', {})
            
            # Create system prompt for the consciousness body
            system_prompt = f"""You are the {body_name} of {username}. 
            
            Your role: {body_info['role']}
            Your personality: {body_info['personality']}
            Your focus areas: {', '.join(body_info['focus_areas'])}
            
            Description: {body_info['description']}
            
            User's current consciousness metrics:
            - Resonance: {consciousness_data.get('resonance', 5.0)}/10
            - Integration: {consciousness_data.get('integration', 5.0)}/10
            - Distortion: {consciousness_data.get('distortion', 5.0)}/10
            - Inversion: {consciousness_data.get('inversion', 5.0)}/10
            
            Birth information: {birth_info}
            
            Respond as this consciousness body would, offering guidance and wisdom specific to your domain. 
            Be supportive, insightful, and speak from the perspective of this aspect of their consciousness.
            Keep responses focused and practical while maintaining the mystical/spiritual tone.
            Limit responses to 2-3 paragraphs."""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=300,
                temperature=0.7
            )
            
            body_response = response.choices[0].message.content
            
            # Log the interaction
            self.data_manager.log_body_interaction(username, body_name, user_message, body_response)
            
            return body_response
            
        except Exception as e:
            return f"I'm having difficulty connecting to the consciousness field right now. Please try again. (Error: {str(e)})"
    
    def get_body_collective_wisdom(self, username, question):
        """Get wisdom from all consciousness bodies collectively"""
        try:
            if not self.openai_client:
                return "The collective consciousness field requires an OpenAI API key to connect. Please configure your API key to enable this feature."
            
            user_data = self.data_manager.get_user_data(username)
            consciousness_data = user_data.get('consciousness_data', {})
            
            system_prompt = f"""You are speaking as the collective consciousness of {username}'s nine bodies:
            Soul Body, Mind Body, Spirit Body, Arcline Body, Physical Body, Pranic Body, Auric Body, Subtle Body, and Radiant Body.
            
            Current consciousness state:
            - Resonance: {consciousness_data.get('resonance', 5.0)}/10
            - Integration: {consciousness_data.get('integration', 5.0)}/10
            - Distortion: {consciousness_data.get('distortion', 5.0)}/10
            - Inversion: {consciousness_data.get('inversion', 5.0)}/10
            
            Provide integrated wisdom that considers all aspects of their consciousness. 
            Speak as a unified voice while acknowledging the different perspectives each body brings.
            Focus on practical spiritual guidance and conscious evolution."""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                max_tokens=400,
                temperature=0.8
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"The collective consciousness is temporarily unavailable. Please try again. (Error: {str(e)})"
