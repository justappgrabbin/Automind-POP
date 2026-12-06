import json
import os
from datetime import datetime, timedelta
from database import DatabaseManager

class DataManager:
    def __init__(self):
        self.data_dir = "data"
        self.ensure_data_directory()
        self.db = DatabaseManager()
    
    def ensure_data_directory(self):
        """Ensure data directory exists"""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def get_user_data(self, username):
        """Get all user data"""
        if self.db and self.db.engine:
            try:
                return self.db.get_user_statistics(username)
            except Exception as e:
                print(f"Database error, falling back to JSON: {e}")
                # Fall through to JSON fallback
        
        # Fallback to JSON if database not available or fails
        try:
            with open("data/users.json", 'r') as f:
                users = json.load(f)
                return users.get(username, {})
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def update_user_data(self, username, data):
        """Update user data"""
        try:
            with open("data/users.json", 'r') as f:
                users = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            users = {}
        
        if username in users:
            users[username].update(data)
        else:
            users[username] = data
        
        with open("data/users.json", 'w') as f:
            json.dump(users, f, indent=2)
    
    def initialize_user_data(self, username, initial_data):
        """Initialize new user data"""
        self.update_user_data(username, initial_data)
    
    def update_consciousness_metrics(self, username, metrics):
        """Update user's consciousness metrics"""
        user_data = self.get_user_data(username)
        if 'consciousness_data' not in user_data:
            user_data['consciousness_data'] = {}
        
        user_data['consciousness_data'].update({
            'resonance': metrics['resonance'],
            'integration': metrics['integration'],
            'distortion': metrics['distortion'],
            'inversion': metrics['inversion'],
            'last_updated': datetime.now().isoformat()
        })
        
        self.update_user_data(username, user_data)
    
    def save_shadow_insight(self, username, insight):
        """Save shadow work insight to user history"""
        user_data = self.get_user_data(username)
        if 'shadow_history' not in user_data:
            user_data['shadow_history'] = []
        
        user_data['shadow_history'].append(insight)
        
        # Keep only last 50 insights
        if len(user_data['shadow_history']) > 50:
            user_data['shadow_history'] = user_data['shadow_history'][-50:]
        
        self.update_user_data(username, user_data)
    
    def get_shadow_history(self, username):
        """Get user's shadow work history"""
        user_data = self.get_user_data(username)
        return user_data.get('shadow_history', [])
    
    def log_body_interaction(self, username, body_name, user_message, ai_response):
        """Log consciousness body interaction"""
        user_data = self.get_user_data(username)
        if 'body_interactions' not in user_data:
            user_data['body_interactions'] = []
        
        interaction = {
            'timestamp': datetime.now().isoformat(),
            'body_name': body_name,
            'user_message': user_message,
            'ai_response': ai_response
        }
        
        user_data['body_interactions'].append(interaction)
        
        # Keep only last 100 interactions
        if len(user_data['body_interactions']) > 100:
            user_data['body_interactions'] = user_data['body_interactions'][-100:]
        
        self.update_user_data(username, user_data)
    
    def log_field_friend_interaction(self, username, friend_name, user_message, friend_response):
        """Log field friend interaction"""
        user_data = self.get_user_data(username)
        if 'field_friend_interactions' not in user_data:
            user_data['field_friend_interactions'] = []
        
        interaction = {
            'timestamp': datetime.now().isoformat(),
            'friend_name': friend_name,
            'user_message': user_message,
            'friend_response': friend_response
        }
        
        user_data['field_friend_interactions'].append(interaction)
        
        # Keep only last 100 interactions
        if len(user_data['field_friend_interactions']) > 100:
            user_data['field_friend_interactions'] = user_data['field_friend_interactions'][-100:]
        
        self.update_user_data(username, user_data)
    
    def get_field_friend_interactions(self, username, friend_name=None):
        """Get field friend interactions, optionally filtered by friend"""
        user_data = self.get_user_data(username)
        interactions = user_data.get('field_friend_interactions', [])
        
        if friend_name:
            interactions = [i for i in interactions if i.get('friend_name') == friend_name]
        
        return interactions
    
    def log_council_session(self, username, council_data):
        """Log inner council session"""
        user_data = self.get_user_data(username)
        if 'council_history' not in user_data:
            user_data['council_history'] = []
        
        user_data['council_history'].append(council_data)
        
        # Keep only last 20 council sessions
        if len(user_data['council_history']) > 20:
            user_data['council_history'] = user_data['council_history'][-20:]
        
        self.update_user_data(username, user_data)
    
    def log_reading_activity(self, username, text_id, text_title):
        """Log wisdom library reading activity"""
        user_data = self.get_user_data(username)
        if 'reading_history' not in user_data:
            user_data['reading_history'] = []
        
        activity = {
            'timestamp': datetime.now().isoformat(),
            'text_id': text_id,
            'text_title': text_title
        }
        
        user_data['reading_history'].append(activity)
        
        # Keep only last 50 reading activities
        if len(user_data['reading_history']) > 50:
            user_data['reading_history'] = user_data['reading_history'][-50:]
        
        self.update_user_data(username, user_data)
    
    def update_user_profile(self, username, profile_data):
        """Update user profile information"""
        user_data = self.get_user_data(username)
        user_data.update(profile_data)
        self.update_user_data(username, user_data)
    
    def update_birth_info(self, username, birth_info):
        """Update user birth information"""
        user_data = self.get_user_data(username)
        user_data['birth_info'] = birth_info
        self.update_user_data(username, user_data)
    
    def update_preferences(self, username, preferences):
        """Update user preferences"""
        user_data = self.get_user_data(username)
        if 'preferences' not in user_data:
            user_data['preferences'] = {}
        user_data['preferences'].update(preferences)
        self.update_user_data(username, user_data)
    
    def get_user_statistics(self, username):
        """Get user statistics and activity summary"""
        user_data = self.get_user_data(username)
        
        stats = {
            'registration_date': user_data.get('registration_date'),
            'total_body_interactions': len(user_data.get('body_interactions', [])),
            'total_field_friend_interactions': len(user_data.get('field_friend_interactions', [])),
            'total_council_sessions': len(user_data.get('council_history', [])),
            'total_shadow_insights': len(user_data.get('shadow_history', [])),
            'total_reading_activities': len(user_data.get('reading_history', [])),
            'consciousness_metrics': user_data.get('consciousness_data', {}),
            'last_activity': self.get_last_activity_date(user_data)
        }
        
        return stats
    
    def get_last_activity_date(self, user_data):
        """Get the most recent activity timestamp"""
        timestamps = []
        
        # Check various activity sources
        for interaction in user_data.get('body_interactions', []):
            timestamps.append(interaction.get('timestamp'))
        
        for interaction in user_data.get('field_friend_interactions', []):
            timestamps.append(interaction.get('timestamp'))
        
        for session in user_data.get('council_history', []):
            timestamps.append(session.get('timestamp'))
        
        for insight in user_data.get('shadow_history', []):
            timestamps.append(insight.get('timestamp'))
        
        # Filter out None values and find the most recent
        valid_timestamps = [ts for ts in timestamps if ts]
        
        if valid_timestamps:
            return max(valid_timestamps)
        
        return user_data.get('registration_date')
    
    def export_user_data(self, username):
        """Export all user data for backup/analysis"""
        user_data = self.get_user_data(username)
        
        # Remove sensitive information
        export_data = user_data.copy()
        if 'password' in export_data:
            del export_data['password']
        
        export_data['export_timestamp'] = datetime.now().isoformat()
        
        return export_data
    
    def cleanup_old_data(self, username, days_to_keep=90):
        """Clean up old interaction data"""
        user_data = self.get_user_data(username)
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)
        cutoff_str = cutoff_date.isoformat()
        
        # Clean up old interactions
        for interaction_type in ['body_interactions', 'field_friend_interactions']:
            if interaction_type in user_data:
                user_data[interaction_type] = [
                    interaction for interaction in user_data[interaction_type]
                    if interaction.get('timestamp', '') > cutoff_str
                ]
        
        self.update_user_data(username, user_data)
