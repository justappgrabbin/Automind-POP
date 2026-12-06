import os
import json
import random
from openai import OpenAI
from datetime import datetime
from data_manager import DataManager

class ShadowOracle:
    def __init__(self):
        # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
        # do not change this unless explicitly requested by the user
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = OpenAI(api_key=api_key)
        else:
            self.openai_client = None
        self.data_manager = DataManager()
        
        # Shadow archetypes for deeper work
        self.shadow_archetypes = [
            "The Victim", "The Saboteur", "The Perfectionist", "The Critic",
            "The Rebel", "The Martyr", "The Controller", "The Destroyer",
            "The Abandoner", "The Betrayer", "The Addict", "The Wounded Child"
        ]
        
        # Integration practices
        self.integration_practices = [
            "breath work and body awareness",
            "journaling and self-reflection",
            "creative expression and art",
            "meditation and mindfulness",
            "somatic experiencing",
            "dialogue with the shadow aspect",
            "energy healing and clearing",
            "movement and dance therapy"
        ]
    
    def generate_shadow_insight(self, username):
        """Generate personalized shadow work insight"""
        try:
            if not self.openai_client:
                return self.generate_fallback_insight(username, "OpenAI API key required for AI-powered shadow insights")
            
            user_data = self.data_manager.get_user_data(username)
            consciousness_data = user_data.get('consciousness_data', {})
            birth_info = user_data.get('birth_info', {})
            shadow_history = user_data.get('shadow_history', [])
            
            # Analyze patterns from previous shadow work
            recent_themes = []
            if shadow_history:
                recent_themes = [entry.get('archetype', '') for entry in shadow_history[-3:]]
            
            # Select archetype (avoid recent repeats)
            available_archetypes = [arch for arch in self.shadow_archetypes if arch not in recent_themes]
            if not available_archetypes:
                available_archetypes = self.shadow_archetypes
            
            selected_archetype = random.choice(available_archetypes)
            
            system_prompt = f"""You are an Oracle of Shadow Work, offering profound insights into the unconscious patterns and hidden aspects of the psyche.
            
            User: {username}
            Birth Information: {birth_info}
            Current Consciousness Metrics:
            - Resonance: {consciousness_data.get('resonance', 5.0)}/10
            - Integration: {consciousness_data.get('integration', 5.0)}/10
            - Distortion: {consciousness_data.get('distortion', 5.0)}/10
            - Inversion: {consciousness_data.get('inversion', 5.0)}/10
            
            Focus on the shadow archetype: {selected_archetype}
            
            Previous shadow work themes: {recent_themes}
            
            Generate a personalized shadow work insight that includes:
            1. A profound message about how this archetype manifests in their consciousness
            2. An integration practice specific to their current state
            3. A deeper understanding of the gift hidden within this shadow
            
            Respond in JSON format with these fields:
            - "message": A deep, personalized shadow insight (2-3 sentences)
            - "practice": A specific integration practice (1-2 sentences)  
            - "hidden_gift": The transformational gift within this shadow (1 sentence)
            - "archetype": The shadow archetype name
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": "Reveal my shadow wisdom for this moment."}
                ],
                response_format={"type": "json_object"},
                max_tokens=400,
                temperature=0.8
            )
            
            shadow_data = json.loads(response.choices[0].message.content)
            
            # Add timestamp and save to history
            shadow_data['timestamp'] = datetime.now().isoformat()
            shadow_data['archetype'] = selected_archetype
            
            return shadow_data
            
        except Exception as e:
            # Fallback shadow insight
            return self.generate_fallback_insight(username, str(e))
    
    def generate_fallback_insight(self, username, error):
        """Generate fallback insight when API fails"""
        archetype = random.choice(self.shadow_archetypes)
        practice = random.choice(self.integration_practices)
        
        return {
            'message': f"The shadow archetype of {archetype} is seeking your attention. This aspect of your unconscious holds both challenge and wisdom, inviting you to embrace wholeness through conscious integration.",
            'practice': f"Engage in {practice} to dialogue with this shadow aspect. Allow yourself to explore what this pattern has been trying to protect or achieve in your life.",
            'hidden_gift': f"Within {archetype} lies the gift of authentic power and self-awareness.",
            'archetype': archetype,
            'timestamp': datetime.now().isoformat(),
            'note': f"Generated offline due to: {error}"
        }
    
    def analyze_shadow_patterns(self, username):
        """Analyze recurring shadow patterns for deeper insight"""
        try:
            user_data = self.data_manager.get_user_data(username)
            shadow_history = user_data.get('shadow_history', [])
            
            if len(shadow_history) < 3:
                return {
                    'pattern': 'Beginning shadow work journey',
                    'insight': 'You are just beginning to explore your shadow. Trust the process.',
                    'recommendation': 'Continue regular shadow work sessions to identify patterns.'
                }
            
            # Analyze archetype frequency
            archetype_count = {}
            for entry in shadow_history:
                arch = entry.get('archetype', 'Unknown')
                archetype_count[arch] = archetype_count.get(arch, 0) + 1
            
            most_common = max(archetype_count, key=archetype_count.get)
            
            system_prompt = f"""Analyze this shadow work pattern for {username}:
            
            Shadow history: {shadow_history[-10:]}  # Last 10 entries
            Most recurring archetype: {most_common}
            
            Provide deep insight into this pattern and what it reveals about their consciousness evolution.
            Respond in JSON format with:
            - "pattern": Description of the recurring pattern
            - "insight": Deep psychological/spiritual insight
            - "recommendation": Specific guidance for evolution
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": "Analyze my shadow patterns."}
                ],
                response_format={"type": "json_object"},
                max_tokens=300
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            return {
                'pattern': 'Pattern analysis unavailable',
                'insight': 'Continue your shadow work practice with patience and self-compassion.',
                'recommendation': 'Focus on integration of current insights before seeking new ones.',
                'error': str(e)
            }
    
    def get_shadow_integration_guidance(self, username, archetype):
        """Get specific integration guidance for a shadow archetype"""
        try:
            user_data = self.data_manager.get_user_data(username)
            consciousness_data = user_data.get('consciousness_data', {})
            
            system_prompt = f"""Provide specific integration guidance for {username} working with the {archetype} shadow archetype.
            
            Current consciousness state:
            - Resonance: {consciousness_data.get('resonance', 5.0)}/10
            - Integration: {consciousness_data.get('integration', 5.0)}/10
            - Distortion: {consciousness_data.get('distortion', 5.0)}/10
            - Inversion: {consciousness_data.get('inversion', 5.0)}/10
            
            Provide practical, actionable guidance for integrating this shadow aspect.
            Include both inner work and outer expression methods.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"How do I integrate {archetype}?"}
                ],
                max_tokens=250
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Integration guidance temporarily unavailable. Focus on self-compassion and gentle awareness of the {archetype} pattern. (Error: {str(e)})"
