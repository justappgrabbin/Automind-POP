import json
import os
from datetime import datetime
from hdkit import HumanDesignKit

class ChartStorage:
    def __init__(self):
        self.hdkit = HumanDesignKit()
        self.chart_dir = "user_charts"
        self.ensure_chart_directory()
    
    def ensure_chart_directory(self):
        """Ensure chart storage directory exists"""
        if not os.path.exists(self.chart_dir):
            os.makedirs(self.chart_dir)
    
    def generate_and_store_chart(self, username, birth_info):
        """Generate Human Design chart and store for user"""
        try:
            # Parse birth data
            birth_date = datetime.strptime(birth_info.get('date', ''), '%Y-%m-%d').date()
            birth_time_str = birth_info.get('time', '12:00:00')
            birth_time = datetime.strptime(birth_time_str, '%H:%M:%S').time()
            
            # Get coordinates (in production, use geocoding for city/country)
            birth_lat = self._get_coordinates(birth_info.get('city', ''), birth_info.get('country', ''))['lat']
            birth_lon = self._get_coordinates(birth_info.get('city', ''), birth_info.get('country', ''))['lon']
            
            # Generate complete chart
            chart_data = self.hdkit.generate_chart_json(birth_date, birth_time, birth_lat, birth_lon)
            
            # Add metadata
            chart_data['birth_info'] = birth_info
            chart_data['generated_at'] = datetime.now().isoformat()
            chart_data['username'] = username
            
            # Store chart
            chart_path = os.path.join(self.chart_dir, f"{username}.json")
            with open(chart_path, 'w') as f:
                json.dump(chart_data, f, indent=2)
            
            return chart_data
            
        except Exception as e:
            raise Exception(f"Chart generation failed: {str(e)}")
    
    def load_chart(self, username):
        """Load stored chart for user"""
        chart_path = os.path.join(self.chart_dir, f"{username}.json")
        
        if not os.path.exists(chart_path):
            return None
        
        try:
            with open(chart_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Failed to load chart for {username}: {e}")
            return None
    
    def update_chart(self, username, updates):
        """Update existing chart with new data"""
        chart = self.load_chart(username)
        if not chart:
            return False
        
        chart.update(updates)
        chart['updated_at'] = datetime.now().isoformat()
        
        chart_path = os.path.join(self.chart_dir, f"{username}.json")
        try:
            with open(chart_path, 'w') as f:
                json.dump(chart, f, indent=2)
            return True
        except Exception as e:
            print(f"Failed to update chart for {username}: {e}")
            return False
    
    def get_chart_summary(self, username):
        """Get summary of user's chart for display"""
        chart = self.load_chart(username)
        if not chart:
            return None
        
        return {
            'type': chart.get('type', 'Unknown'),
            'authority': chart.get('authority', 'Unknown'),
            'strategy': chart.get('strategy', 'Unknown'),
            'profile': chart.get('profile', 'Unknown'),
            'definition': chart.get('definition', 'Unknown'),
            'incarnation_cross': chart.get('incarnation_cross', 'Unknown'),
            'active_gates': len(chart.get('gates', {})),
            'active_channels': len(chart.get('active_channels', []))
        }
    
    def get_gates_for_body(self, username, body_type):
        """Get relevant gates for specific consciousness body"""
        chart = self.load_chart(username)
        if not chart:
            return {}
        
        gates = chart.get('gates', {})
        centers = chart.get('centers', {})
        
        # Body-specific gate filtering
        body_gate_map = {
            'Physical': self._get_body_gates(centers, ['Sacral', 'Spleen', 'Root']),
            'Emotional': self._get_body_gates(centers, ['Solar Plexus']),
            'Mind': self._get_body_gates(centers, ['Head', 'Ajna']),
            'Identity': self._get_body_gates(centers, ['G']),
            'Field': self._get_open_center_gates(centers),
            'Higher Self': self._get_major_gates(gates),
            'Shadow': gates,  # Shadow works with all gates
            'Witness': gates,  # Witness observes all
            'Synth': gates    # Synth synthesizes all
        }
        
        return body_gate_map.get(body_type, gates)
    
    def _get_coordinates(self, city, country):
        """Get coordinates for city/country (simplified)"""
        # In production, use geocoding service
        coordinates = {
            'New York': {'lat': 40.7128, 'lon': -74.0060},
            'Los Angeles': {'lat': 34.0522, 'lon': -118.2437},
            'London': {'lat': 51.5074, 'lon': -0.1278},
            'Paris': {'lat': 48.8566, 'lon': 2.3522},
            'Tokyo': {'lat': 35.6762, 'lon': 139.6503}
        }
        
        return coordinates.get(city, {'lat': 40.7128, 'lon': -74.0060})  # Default NYC
    
    def _get_body_gates(self, centers, center_names):
        """Get gates associated with specific centers"""
        # Gate to center mapping
        center_gates = {
            'Head': [64, 61, 63],
            'Ajna': [47, 24, 4, 17, 43, 11],
            'Throat': [62, 23, 56, 35, 12, 20, 31, 8, 33, 45, 16],
            'G': [7, 1, 13, 10, 15, 2, 46, 25],
            'Heart': [21, 40, 26, 51],
            'Sacral': [5, 14, 29, 59, 9, 3, 42, 27, 34],
            'Solar Plexus': [6, 37, 22, 36, 30, 55, 49],
            'Spleen': [48, 57, 44, 50, 32, 28, 18],
            'Root': [58, 38, 54, 53, 60, 52, 19, 39, 41]
        }
        
        relevant_gates = []
        for center in center_names:
            relevant_gates.extend(center_gates.get(center, []))
        
        return relevant_gates
    
    def _get_open_center_gates(self, centers):
        """Get gates from undefined/open centers"""
        open_centers = [name for name, defined in centers.items() if not defined]
        return self._get_body_gates(centers, open_centers)
    
    def _get_major_gates(self, gates):
        """Get major life purpose gates (Sun, Earth, Nodes)"""
        major_gates = {}
        for gate_line, data in gates.items():
            if data.get('planet') in ['Sun', 'Earth', 'North Node', 'South Node']:
                major_gates[gate_line] = data
        return major_gates