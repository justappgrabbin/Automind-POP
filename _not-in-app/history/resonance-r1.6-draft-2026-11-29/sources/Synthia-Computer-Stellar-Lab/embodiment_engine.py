import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
import re

class EmbodimentEngine:
    def __init__(self):
        self.data_file = "data/embodiment_tracking.json"
        self.ensure_data_file()
        
        # Field keyword patterns for analysis
        self.field_keywords = {
            'Mind': {
                'keywords': ['think', 'analyze', 'logic', 'reason', 'understand', 'concept', 
                           'idea', 'mental', 'cognitive', 'rational', 'strategy', 'plan'],
                'weight_multiplier': 1.2
            },
            'Heart': {
                'keywords': ['feel', 'emotion', 'love', 'connection', 'intuition', 'sense',
                           'heart', 'feeling', 'emotional', 'compassion', 'empathy', 'care'],
                'weight_multiplier': 1.3
            },
            'Body': {
                'keywords': ['energy', 'physical', 'body', 'sensation', 'movement', 'grounding',
                           'vitality', 'health', 'tension', 'relaxed', 'embodied', 'presence'],
                'weight_multiplier': 1.1
            }
        }
        
        # Node alignment patterns
        self.node_patterns = {
            'True Node': {
                'indicators': ['pulled', 'emotional', 'guided', 'flowing', 'magnetic', 'drawn'],
                'description': 'Heart-guided, emotionally driven movement'
            },
            'Mean Node': {
                'indicators': ['detached', 'mental', 'calculated', 'strategic', 'observing', 'analytical'],
                'description': 'Mind-guided, mentally calculated movement'
            }
        }

    def ensure_data_file(self):
        """Ensure embodiment tracking data file exists"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        if not os.path.exists(self.data_file):
            with open(self.data_file, 'w') as f:
                json.dump({}, f)

    def analyze_embodiment_from_text(self, text: str, username: str) -> Dict:
        """Analyze text to determine dominant embodied field"""
        text_lower = text.lower()
        
        field_scores = {
            'Mind': 0,
            'Heart': 0,
            'Body': 0
        }
        
        # Count keyword matches and apply weights
        for field, config in self.field_keywords.items():
            keyword_count = sum(1 for keyword in config['keywords'] if keyword in text_lower)
            field_scores[field] = keyword_count * config['weight_multiplier']
        
        # Determine dominant field
        dominant_field = 'Balanced'
        dominant_score = 0
        
        if field_scores:
            max_score = max(field_scores.values())
            for field, score in field_scores.items():
                if score == max_score:
                    dominant_field = field
                    dominant_score = score
                    break
        
        # Calculate field balance
        total_score = sum(field_scores.values())
        balance_ratio = dominant_score / total_score if total_score > 0 else 0
        
        # Detect node alignment
        node_alignment = self.detect_node_alignment(text_lower)
        
        result = {
            'timestamp': datetime.now().isoformat(),
            'dominant_field': dominant_field,
            'field_scores': field_scores,
            'balance_ratio': balance_ratio,
            'node_alignment': node_alignment,
            'total_engagement': total_score,
            'text_analyzed': len(text.split())
        }
        
        # Store the analysis
        self.store_embodiment_data(username, result)
        
        return result

    def detect_node_alignment(self, text: str) -> str:
        """Detect whether user is in True Node or Mean Node mode"""
        true_node_score = 0
        mean_node_score = 0
        
        for indicator in self.node_patterns['True Node']['indicators']:
            if indicator in text:
                true_node_score += 1
        
        for indicator in self.node_patterns['Mean Node']['indicators']:
            if indicator in text:
                mean_node_score += 1
        
        if true_node_score > mean_node_score:
            return 'True Node'
        elif mean_node_score > true_node_score:
            return 'Mean Node'
        else:
            return 'Balanced'

    def analyze_user_choices(self, username: str, choice_data: Dict) -> Dict:
        """Analyze user app choices to determine field dominance"""
        choice_patterns = {
            'Mind': ['consciousness_tracker', 'birth_chart', 'database_management'],
            'Heart': ['field_friends', 'shadow_oracle', 'consciousness_bodies'],
            'Body': ['file_upload', 'wisdom_library', 'settings']
        }
        
        field_scores = {'Mind': 0, 'Heart': 0, 'Body': 0}
        
        for field, patterns in choice_patterns.items():
            for pattern in patterns:
                if pattern in choice_data.get('recent_activities', []):
                    field_scores[field] += 1
        
        dominant_field = 'Balanced'
        if field_scores:
            max_score = max(field_scores.values())
            for field, score in field_scores.items():
                if score == max_score:
                    dominant_field = field
                    break
        
        result = {
            'timestamp': datetime.now().isoformat(),
            'dominant_field': dominant_field,
            'field_scores': field_scores,
            'analysis_type': 'behavioral_choice',
            'choice_data': choice_data
        }
        
        self.store_embodiment_data(username, result)
        return result

    def get_daily_dominant_field(self, username: str) -> Dict:
        """Get the dominant field for today based on all analyses"""
        data = self.load_embodiment_data()
        user_data = data.get(username, [])
        
        today = datetime.now().date()
        today_entries = [
            entry for entry in user_data 
            if datetime.fromisoformat(entry['timestamp']).date() == today
        ]
        
        if not today_entries:
            return {'dominant_field': 'Balanced', 'confidence': 0}
        
        # Aggregate scores from all today's analyses
        field_totals = {'Mind': 0, 'Heart': 0, 'Body': 0}
        
        for entry in today_entries:
            for field, score in entry.get('field_scores', {}).items():
                field_totals[field] += score
        
        dominant_field = 'Balanced'
        if field_totals:
            max_score = max(field_totals.values())
            for field, score in field_totals.items():
                if score == max_score:
                    dominant_field = field
                    break
        total_activity = sum(field_totals.values())
        confidence = field_totals[dominant_field] / total_activity if total_activity > 0 else 0
        
        return {
            'dominant_field': dominant_field,
            'field_totals': field_totals,
            'confidence': confidence,
            'entries_analyzed': len(today_entries),
            'date': today.isoformat()
        }

    def get_node_alignment_trend(self, username: str, days: int = 7) -> Dict:
        """Get node alignment trends over specified days"""
        data = self.load_embodiment_data()
        user_data = data.get(username, [])
        
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_entries = [
            entry for entry in user_data 
            if datetime.fromisoformat(entry['timestamp']) >= cutoff_date
        ]
        
        node_counts = {'True Node': 0, 'Mean Node': 0, 'Balanced': 0}
        
        for entry in recent_entries:
            alignment = entry.get('node_alignment', 'Balanced')
            node_counts[alignment] += 1
        
        total_entries = sum(node_counts.values())
        if total_entries == 0:
            return {'trend': 'No data', 'percentages': node_counts}
        
        percentages = {
            node: (count / total_entries) * 100 
            for node, count in node_counts.items()
        }
        
        dominant_node = 'Balanced'
        if node_counts:
            max_count = max(node_counts.values())
            for node, count in node_counts.items():
                if count == max_count:
                    dominant_node = node
                    break
        
        return {
            'trend': dominant_node,
            'percentages': percentages,
            'raw_counts': node_counts,
            'total_entries': total_entries,
            'days_analyzed': days
        }

    def generate_field_coaching_prompt(self, username: str) -> str:
        """Generate intelligent coaching prompt based on current field state"""
        daily_field = self.get_daily_dominant_field(username)
        node_trend = self.get_node_alignment_trend(username, 3)
        
        dominant_field = daily_field['dominant_field']
        dominant_node = node_trend['trend']
        
        # Coaching prompts for each field-node combination
        coaching_prompts = {
            ('Mind', 'True Node'): "Your analytical mind is being guided by emotional wisdom today. Trust both the logic and the feeling - they're aligned.",
            
            ('Mind', 'Mean Node'): "You're in strategic thinking mode with mental detachment. This is powerful for planning, but check in with your heart's wisdom before major decisions.",
            
            ('Mind', 'Balanced'): "Your mental field is active and balanced between intuition and analysis. Perfect time for clear decision-making.",
            
            ('Heart', 'True Node'): "You're deeply in your feeling-wisdom today, magnetically drawn toward what's right for you. Trust these emotional pulls completely.",
            
            ('Heart', 'Mean Node'): "Your heart is thinking rather than feeling today. Notice if you're analyzing emotions instead of experiencing them. Return to your feeling body.",
            
            ('Heart', 'Balanced'): "Your emotional field is beautifully balanced between feeling and understanding. Use this coherence for relationship clarity.",
            
            ('Body', 'True Node'): "Your physical wisdom is being guided by emotional intelligence. Move toward what feels energetically correct in your body.",
            
            ('Body', 'Mean Node'): "You're approaching embodiment analytically today. Sometimes the body knows before the mind - trust physical sensations over thoughts.",
            
            ('Body', 'Balanced'): "Your physical field is harmoniously connected to both mind and heart. Perfect time for grounding practices or movement.",
            
            ('Balanced', 'True Node'): "You're in beautiful field coherence while being emotionally guided. This is an optimal state for authentic action.",
            
            ('Balanced', 'Mean Node'): "All fields are balanced but you're operating from mental strategy. Consider what your heart and body are saying beneath the analysis.",
            
            ('Balanced', 'Balanced'): "You're in complete field harmony today. This is a powerful state for manifestation and clear communication."
        }
        
        key = (dominant_field, dominant_node)
        prompt = coaching_prompts.get(key, "Your consciousness fields are in a unique configuration today. Take a moment to sense into what feels most alive and true.")
        
        return f"🌟 Field Guidance: {prompt}"

    def get_resonance_suggestion(self, username: str) -> Dict:
        """Get specific suggestions based on field imbalance"""
        daily_field = self.get_daily_dominant_field(username)
        dominant = daily_field['dominant_field']
        confidence = daily_field['confidence']
        
        suggestions = {
            'Mind': {
                'high_confidence': "Your mind is very active today. Balance with heart-centered activities: journaling feelings, connecting with others, or creative expression.",
                'medium_confidence': "Notice if you're overthinking. Try a 5-minute body scan or ask 'What do I feel about this?' rather than 'What do I think?'",
                'low_confidence': "Your mental field is engaged but balanced. Good time for strategic planning with heart-wisdom integration."
            },
            'Heart': {
                'high_confidence': "You're deeply in your emotional wisdom today. Honor these feelings while staying grounded in your body and practical reality.",
                'medium_confidence': "Your heart is speaking clearly. Listen to these emotional messages while maintaining mental clarity for decision-making.",
                'low_confidence': "Your emotional field is gently active. Perfect balance for authentic communication and relationship clarity."
            },
            'Body': {
                'high_confidence': "Your physical field is dominant today. Move, dance, exercise, or spend time in nature. Let your body guide your choices.",
                'medium_confidence': "Your body wisdom is available. Check in with physical sensations when making decisions - what expands vs contracts your energy?",
                'low_confidence': "Your embodied awareness is present but balanced. Good time for grounding practices or mindful movement."
            },
            'Balanced': {
                'high_confidence': "Beautiful field coherence today. This is optimal for manifestation, clear communication, and authentic decision-making.",
                'medium_confidence': "Your fields are well-integrated. Trust your full-spectrum awareness for guidance.",
                'low_confidence': "Gentle field balance present. Perfect for maintaining awareness and staying present."
            }
        }
        
        # Determine confidence level
        if confidence > 0.6:
            confidence_level = 'high_confidence'
        elif confidence > 0.3:
            confidence_level = 'medium_confidence'
        else:
            confidence_level = 'low_confidence'
        
        suggestion = suggestions[dominant][confidence_level]
        
        return {
            'suggestion': suggestion,
            'dominant_field': dominant,
            'confidence': confidence,
            'coaching_prompt': self.generate_field_coaching_prompt(username)
        }

    def store_embodiment_data(self, username: str, analysis: Dict):
        """Store embodiment analysis data"""
        data = self.load_embodiment_data()
        
        if username not in data:
            data[username] = []
        
        data[username].append(analysis)
        
        # Keep only last 100 entries per user
        data[username] = data[username][-100:]
        
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)

    def load_embodiment_data(self) -> Dict:
        """Load embodiment tracking data"""
        try:
            with open(self.data_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def get_field_statistics(self, username: str, days: int = 30) -> Dict:
        """Get comprehensive field statistics for user"""
        data = self.load_embodiment_data()
        user_data = data.get(username, [])
        
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_entries = [
            entry for entry in user_data 
            if datetime.fromisoformat(entry['timestamp']) >= cutoff_date
        ]
        
        if not recent_entries:
            return {'message': 'No embodiment data available'}
        
        # Field dominance statistics
        field_counts = {'Mind': 0, 'Heart': 0, 'Body': 0, 'Balanced': 0}
        node_counts = {'True Node': 0, 'Mean Node': 0, 'Balanced': 0}
        
        for entry in recent_entries:
            dominant = entry.get('dominant_field', 'Balanced')
            field_counts[dominant] += 1
            
            alignment = entry.get('node_alignment', 'Balanced')
            node_counts[alignment] += 1
        
        total = len(recent_entries)
        
        # Find most dominant field and node
        most_dominant_field = 'Balanced'
        most_common_node = 'Balanced'
        
        if field_counts:
            max_field_count = max(field_counts.values())
            for field, count in field_counts.items():
                if count == max_field_count:
                    most_dominant_field = field
                    break
        
        if node_counts:
            max_node_count = max(node_counts.values())
            for node, count in node_counts.items():
                if count == max_node_count:
                    most_common_node = node
                    break
        
        return {
            'total_analyses': total,
            'field_percentages': {field: (count/total)*100 for field, count in field_counts.items()},
            'node_percentages': {node: (count/total)*100 for node, count in node_counts.items()},
            'most_dominant_field': most_dominant_field,
            'most_common_node': most_common_node,
            'days_analyzed': days
        }