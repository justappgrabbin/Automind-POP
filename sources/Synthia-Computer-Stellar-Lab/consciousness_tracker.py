import json
import os
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from data_manager import DataManager

class ConsciousnessTracker:
    def __init__(self):
        self.data_manager = DataManager()
        self.consciousness_file = "data/consciousness_data.json"
        self.ensure_data_file()
    
    def ensure_data_file(self):
        """Ensure consciousness data file exists"""
        if not os.path.exists("data"):
            os.makedirs("data")
        
        if not os.path.exists(self.consciousness_file):
            with open(self.consciousness_file, 'w') as f:
                json.dump({}, f)
    
    def load_consciousness_data(self):
        """Load consciousness tracking data"""
        try:
            with open(self.consciousness_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_consciousness_data(self, data):
        """Save consciousness tracking data"""
        with open(self.consciousness_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def save_metrics(self, username, metrics):
        """Save consciousness metrics for a user"""
        all_data = self.load_consciousness_data()
        
        if username not in all_data:
            all_data[username] = {'entries': []}
        
        # Add timestamp and save entry
        entry = {
            'timestamp': datetime.now().isoformat(),
            'resonance': metrics['resonance'],
            'integration': metrics['integration'],
            'distortion': metrics['distortion'],
            'inversion': metrics['inversion'],
            'notes': metrics.get('notes', '')
        }
        
        all_data[username]['entries'].append(entry)
        
        # Keep only last 100 entries
        if len(all_data[username]['entries']) > 100:
            all_data[username]['entries'] = all_data[username]['entries'][-100:]
        
        self.save_consciousness_data(all_data)
        
        # Update user's current consciousness data
        self.data_manager.update_consciousness_metrics(username, metrics)
        
        return True
    
    def get_chart_data(self, username):
        """Get chart data for consciousness visualization"""
        all_data = self.load_consciousness_data()
        user_data = all_data.get(username, {})
        entries = user_data.get('entries', [])
        
        if not entries:
            return None
        
        # Convert to DataFrame for easier manipulation
        df = pd.DataFrame(entries)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        return df
    
    def get_recent_activity(self, username, days=7):
        """Get recent consciousness activity"""
        all_data = self.load_consciousness_data()
        user_data = all_data.get(username, {})
        entries = user_data.get('entries', [])
        
        if not entries:
            return []
        
        # Filter recent entries
        cutoff_date = datetime.now() - timedelta(days=days)
        recent_entries = []
        
        for entry in entries:
            entry_date = datetime.fromisoformat(entry['timestamp'])
            if entry_date >= cutoff_date:
                activity = {
                    'type': 'Consciousness Tracking',
                    'timestamp': entry['timestamp'],
                    'description': f"Resonance: {entry['resonance']}, Integration: {entry['integration']}"
                }
                if entry.get('notes'):
                    activity['description'] += f" - {entry['notes']}"
                recent_entries.append(activity)
        
        return recent_entries[-10:]  # Last 10 activities
    
    def update_daily_metrics(self, username):
        """Update daily consciousness metrics automatically"""
        user_data = self.data_manager.get_user_data(username)
        current_metrics = user_data.get('consciousness_data', {})
        
        # Simulate natural fluctuation (±0.1 to ±0.3)
        import random
        
        fluctuations = {
            'resonance': random.uniform(-0.3, 0.3),
            'integration': random.uniform(-0.2, 0.4),  # Slight upward bias
            'distortion': random.uniform(-0.4, 0.2),   # Slight downward bias
            'inversion': random.uniform(-0.2, 0.2)
        }
        
        new_metrics = {}
        for metric, current_value in current_metrics.items():
            if metric in fluctuations:
                new_value = current_value + fluctuations[metric]
                new_value = max(0.0, min(10.0, new_value))  # Clamp between 0-10
                new_metrics[metric] = round(new_value, 1)
        
        # Add note about automatic update
        new_metrics['notes'] = "Automatic consciousness field adjustment"
        
        self.save_metrics(username, new_metrics)
        return new_metrics
    
    def get_consciousness_insights(self, username):
        """Generate insights from consciousness tracking data"""
        df = self.get_chart_data(username)
        
        if df is None or len(df) < 3:
            return {
                'trend': 'Insufficient data',
                'insights': ['Begin tracking regularly to identify patterns'],
                'recommendations': ['Aim for daily consciousness check-ins']
            }
        
        insights = []
        recommendations = []
        
        # Analyze trends
        recent_data = df.tail(7)  # Last 7 entries
        
        # Resonance trend
        resonance_trend = recent_data['resonance'].diff().mean()
        if resonance_trend > 0.1:
            insights.append("Your resonance is increasing - you're aligning with your authentic frequency")
            recommendations.append("Continue practices that enhance your natural resonance")
        elif resonance_trend < -0.1:
            insights.append("Your resonance shows fluctuation - consider what might be causing interference")
            recommendations.append("Identify and minimize sources of energetic interference")
        
        # Integration trend
        integration_trend = recent_data['integration'].diff().mean()
        if integration_trend > 0.1:
            insights.append("Strong integration progress - your consciousness bodies are harmonizing")
            recommendations.append("Maintain your integration practices and perhaps deepen them")
        elif integration_trend < -0.1:
            insights.append("Integration challenges detected - this is normal during growth phases")
            recommendations.append("Be patient with yourself and focus on gentle integration practices")
        
        # Distortion analysis
        avg_distortion = recent_data['distortion'].mean()
        if avg_distortion > 7:
            insights.append("High distortion levels detected - external influences may be strong")
            recommendations.append("Strengthen energetic boundaries and practice clearing techniques")
        elif avg_distortion < 3:
            insights.append("Low distortion levels - your field is relatively clear")
            recommendations.append("Maintain current practices and consider sharing your clarity with others")
        
        # Overall trend
        overall_metrics = ['resonance', 'integration']
        overall_trend = recent_data[overall_metrics].mean().diff().mean()
        
        if overall_trend > 0:
            trend = "Expanding consciousness"
        elif overall_trend < -0.1:
            trend = "Integration phase"
        else:
            trend = "Stabilizing"
        
        return {
            'trend': trend,
            'insights': insights if insights else ['Your consciousness is in a stable phase'],
            'recommendations': recommendations if recommendations else ['Continue regular consciousness tracking']
        }
    
    def get_weekly_summary(self, username):
        """Get weekly consciousness summary"""
        df = self.get_chart_data(username)
        
        if df is None:
            return None
        
        # Get last 7 days
        week_ago = datetime.now() - timedelta(days=7)
        weekly_data = df[df['timestamp'] >= week_ago]
        
        if weekly_data.empty:
            return None
        
        summary = {
            'entries_count': len(weekly_data),
            'avg_resonance': weekly_data['resonance'].mean(),
            'avg_integration': weekly_data['integration'].mean(),
            'avg_distortion': weekly_data['distortion'].mean(),
            'avg_inversion': weekly_data['inversion'].mean(),
            'resonance_range': (weekly_data['resonance'].min(), weekly_data['resonance'].max()),
            'integration_range': (weekly_data['integration'].min(), weekly_data['integration'].max()),
            'highest_day': weekly_data.loc[weekly_data['resonance'].idxmax()]['timestamp'].strftime('%A'),
            'notes': weekly_data['notes'].dropna().tolist()
        }
        
        return summary
    
    def calculate_consciousness_score(self, username):
        """Calculate overall consciousness development score"""
        user_data = self.data_manager.get_user_data(username)
        current_metrics = user_data.get('consciousness_data', {})
        
        if not current_metrics:
            return 0
        
        # Weighted calculation
        weights = {
            'resonance': 0.3,
            'integration': 0.35,
            'distortion': -0.2,  # Negative weight
            'inversion': 0.15
        }
        
        score = 0
        for metric, weight in weights.items():
            value = current_metrics.get(metric, 5.0)
            if metric == 'distortion':
                # Invert distortion (lower distortion = higher score)
                score += weight * (10 - value)
            else:
                score += weight * value
        
        return max(0, min(10, score))
