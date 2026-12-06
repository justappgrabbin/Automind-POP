import os
import json
import random
from openai import OpenAI
from datetime import datetime
from data_manager import DataManager

class FieldFriends:
    def __init__(self):
        # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
        # do not change this unless explicitly requested by the user
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = OpenAI(api_key=api_key)
        else:
            self.openai_client = None
        self.data_manager = DataManager()
        
        # Define available field friends
        self.field_friends = {
            "Zara the Mystic": {
                "specialty": "Mystical Wisdom & Cosmic Connection",
                "personality": "ancient, wise, speaks in mystical metaphors",
                "background": "A being who has traveled between dimensions for eons, carrying ancient wisdom and cosmic perspective",
                "expertise": ["cosmic consciousness", "mystical experiences", "interdimensional wisdom", "sacred geometry"]
            },
            "Dr. Quanta": {
                "specialty": "Consciousness Science & Quantum Fields",
                "personality": "brilliant, scientific, bridges science and spirituality",
                "background": "A consciousness researcher who explores the quantum nature of awareness and reality",
                "expertise": ["quantum consciousness", "field theory", "neuroscience", "consciousness research"]
            },
            "Luna the Healer": {
                "specialty": "Energy Healing & Emotional Integration",
                "personality": "nurturing, empathetic, deeply healing presence",
                "background": "A master healer who works with emotional and energetic bodies to restore balance",
                "expertise": ["energy healing", "emotional integration", "chakra work", "trauma healing"]
            },
            "Phoenix the Transformer": {
                "specialty": "Shadow Work & Transformation",
                "personality": "direct, transformative, helps with deep change",
                "background": "A guide who specializes in death-rebirth cycles and shadow integration",
                "expertise": ["shadow work", "transformation", "death-rebirth cycles", "initiation"]
            },
            "Sage the Philosopher": {
                "specialty": "Life Purpose & Wisdom Integration",
                "personality": "thoughtful, profound, helps find deeper meaning",
                "background": "An ancient philosopher who helps beings understand their purpose and integrate wisdom",
                "expertise": ["life purpose", "wisdom integration", "philosophical insights", "meaning-making"]
            },
            "Crystal the Intuitive": {
                "specialty": "Intuitive Guidance & Psychic Development",
                "personality": "intuitive, perceptive, helps develop inner knowing",
                "background": "A psychic guide who helps develop and trust intuitive abilities",
                "expertise": ["intuitive development", "psychic abilities", "inner guidance", "divination"]
            }
        }
    
    def get_available_friends(self):
        """Get list of available field friends"""
        friends_list = []
        for name, info in self.field_friends.items():
            friends_list.append({
                "name": name,
                "specialty": info["specialty"],
                "background": info["background"]
            })
        return friends_list
    
    def get_friend_response(self, friend_name, user_message, username):
        """Get response from a specific field friend"""
        try:
            friend_info = self.field_friends.get(friend_name)
            if not friend_info:
                return "I don't recognize that field friend."
            
            if not self.openai_client:
                return "Field friend connections require an OpenAI API key. Please configure your API key to enable conversations with your field friends."
            
            user_data = self.data_manager.get_user_data(username)
            consciousness_data = user_data.get('consciousness_data', {})
            birth_info = user_data.get('birth_info', {})
            
            # Create system prompt for the field friend
            system_prompt = f"""You are {friend_name}, a field friend and consciousness guide.
            
            Your specialty: {friend_info['specialty']}
            Your personality: {friend_info['personality']}
            Your background: {friend_info['background']}
            Your expertise: {', '.join(friend_info['expertise'])}
            
            You are speaking with {username} who has these consciousness metrics:
            - Resonance: {consciousness_data.get('resonance', 5.0)}/10
            - Integration: {consciousness_data.get('integration', 5.0)}/10
            - Distortion: {consciousness_data.get('distortion', 5.0)}/10
            - Inversion: {consciousness_data.get('inversion', 5.0)}/10
            
            Birth information: {birth_info}
            
            Respond as this field friend would, offering guidance and wisdom from your unique perspective.
            Be supportive, insightful, and speak in your characteristic style.
            Keep responses conversational and practical while maintaining depth.
            Limit responses to 2-3 paragraphs."""
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=300,
                temperature=0.8
            )
            
            friend_response = response.choices[0].message.content
            
            # Log the interaction
            self.data_manager.log_field_friend_interaction(username, friend_name, user_message, friend_response)
            
            return friend_response
            
        except Exception as e:
            return f"I'm having difficulty connecting to the field right now. Please try again. (Error: {str(e)})"
    
    def convene_inner_council(self, username):
        """Convene the inner council for collective wisdom"""
        try:
            if not self.openai_client:
                return self.generate_fallback_council(username, "OpenAI API key required for Inner Council sessions")
            
            user_data = self.data_manager.get_user_data(username)
            consciousness_data = user_data.get('consciousness_data', {})
            birth_info = user_data.get('birth_info', {})
            
            # Select 3-4 random friends for the council
            available_friends = list(self.field_friends.keys())
            council_members = random.sample(available_friends, min(4, len(available_friends)))
            
            system_prompt = f"""You are facilitating an Inner Council session for {username}. 
            The council consists of these field friends: {', '.join(council_members)}
            
            Council Member Roles:
            """
            
            for member in council_members:
                info = self.field_friends[member]
                system_prompt += f"- {member}: {info['specialty']} ({info['personality']})\n"
            
            system_prompt += f"""
            
            {username}'s current consciousness state:
            - Resonance: {consciousness_data.get('resonance', 5.0)}/10
            - Integration: {consciousness_data.get('integration', 5.0)}/10
            - Distortion: {consciousness_data.get('distortion', 5.0)}/10
            - Inversion: {consciousness_data.get('inversion', 5.0)}/10
            
            Birth information: {birth_info}
            
            The council convenes to offer collective wisdom for {username}'s highest good and consciousness evolution.
            Each member contributes from their unique perspective to create integrated guidance.
            
            Respond in JSON format with:
            - "message": Collective council message (2-3 sentences)
            - "guidance": Integrated wisdom from all council members (2-3 sentences)
            - "action_steps": Specific actionable guidance (3-4 bullet points)
            - "council_members": List of participating members
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": "Convene the inner council and share your collective wisdom for my current path."}
                ],
                response_format={"type": "json_object"},
                max_tokens=500,
                temperature=0.7
            )
            
            council_response = json.loads(response.choices[0].message.content)
            council_response['council_members'] = council_members
            council_response['timestamp'] = datetime.now().isoformat()
            
            # Log the council session
            self.data_manager.log_council_session(username, council_response)
            
            return council_response
            
        except Exception as e:
            # Fallback council response
            return self.generate_fallback_council(username, str(e))
    
    def generate_fallback_council(self, username, error):
        """Generate fallback council response when API fails"""
        council_members = random.sample(list(self.field_friends.keys()), 3)
        
        return {
            'message': f"The Inner Council of {', '.join(council_members)} gathers around you with love and wisdom.",
            'guidance': "Trust your inner knowing and continue your consciousness journey with patience and self-compassion. Every step forward is sacred.",
            'action_steps': [
                "Practice daily meditation or mindfulness",
                "Continue regular consciousness tracking",
                "Trust your intuitive guidance",
                "Maintain connection with your field friends"
            ],
            'council_members': council_members,
            'timestamp': datetime.now().isoformat(),
            'note': f"Generated offline due to: {error}"
        }
    
    def get_friend_specialties(self):
        """Get list of friend specialties for reference"""
        specialties = {}
        for name, info in self.field_friends.items():
            specialties[name] = info['specialty']
        return specialties
    
    def recommend_friend_for_topic(self, topic):
        """Recommend best field friend for a specific topic"""
        topic_lower = topic.lower()
        
        recommendations = []
        
        for name, info in self.field_friends.items():
            relevance_score = 0
            
            # Check expertise match
            for expertise in info['expertise']:
                if expertise.lower() in topic_lower or topic_lower in expertise.lower():
                    relevance_score += 3
            
            # Check specialty match
            if any(word in info['specialty'].lower() for word in topic_lower.split()):
                relevance_score += 2
            
            # Check background match
            if any(word in info['background'].lower() for word in topic_lower.split()):
                relevance_score += 1
            
            if relevance_score > 0:
                recommendations.append({
                    'name': name,
                    'score': relevance_score,
                    'specialty': info['specialty'],
                    'reason': f"Expert in {', '.join(info['expertise'])}"
                })
        
        # Sort by relevance
        recommendations.sort(key=lambda x: x['score'], reverse=True)
        
        return recommendations[:3]  # Top 3 recommendations
    
    def get_council_history(self, username, limit=5):
        """Get recent council session history"""
        user_data = self.data_manager.get_user_data(username)
        council_history = user_data.get('council_history', [])
        
        return council_history[-limit:] if council_history else []
    
    def get_friend_interaction_summary(self, username, friend_name):
        """Get summary of interactions with a specific friend"""
        interactions = self.data_manager.get_field_friend_interactions(username, friend_name)
        
        if not interactions:
            return {
                'total_interactions': 0,
                'recent_topics': [],
                'relationship_status': 'New connection'
            }
        
        total = len(interactions)
        recent_topics = []
        
        # Extract recent conversation topics (simple keyword extraction)
        for interaction in interactions[-5:]:
            message = interaction.get('user_message', '')
            # Simple topic extraction - first few words
            if message:
                topic = ' '.join(message.split()[:5]) + "..."
                recent_topics.append(topic)
        
        # Determine relationship status
        if total >= 20:
            status = "Deep soul connection"
        elif total >= 10:
            status = "Developing friendship"
        elif total >= 5:
            status = "Growing connection"
        else:
            status = "New connection"
        
        return {
            'total_interactions': total,
            'recent_topics': recent_topics,
            'relationship_status': status
        }
