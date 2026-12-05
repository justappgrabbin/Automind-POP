"""
Human Design Chart Integration Module
Processes uploaded Human Design chart data and integrates with consciousness platform
"""

import json
import os
from typing import Dict, List, Optional
from dataclasses import dataclass
from field_response_generator import FieldResponseGenerator

@dataclass
class HumanDesignChart:
    type: str
    strategy: str
    authority: str
    gates: List[Dict]
    centers: Dict
    profile: str = ""
    incarnation_cross: str = ""
    definition: str = ""

class HumanDesignIntegration:
    """Integrate Human Design chart data with consciousness platform"""
    
    def __init__(self):
        self.chart_storage_path = "data/human_design_charts"
        self.ensure_storage_directory()
    
    def ensure_storage_directory(self):
        """Ensure Human Design chart storage directory exists"""
        if not os.path.exists(self.chart_storage_path):
            os.makedirs(self.chart_storage_path)
    
    def process_uploaded_chart_data(self, username: str) -> Optional[HumanDesignChart]:
        """Process any uploaded Human Design chart data for user"""
        
        # Check for chart data in user files
        user_data_path = f"data/{username}_data.json"
        if os.path.exists(user_data_path):
            with open(user_data_path, 'r') as f:
                user_data = json.load(f)
                
            # Look for Human Design data in file uploads
            for upload in user_data.get('file_uploads', []):
                for file_info in upload.get('files', []):
                    if self._is_human_design_file(file_info):
                        return self._extract_chart_from_file(file_info, username)
        
        return None
    
    def _is_human_design_file(self, file_info: Dict) -> bool:
        """Check if uploaded file contains Human Design chart data"""
        name = file_info.get('name', '').lower()
        content_keywords = ['human design', 'bodygraph', 'chart', 'design', 'type', 'strategy']
        
        # Check filename
        if any(keyword in name for keyword in content_keywords):
            return True
            
        # Check JSON structure for HD-specific keys
        if file_info.get('type') == 'json':
            structure = file_info.get('structure', {})
            if structure.get('type') == 'object':
                keys = structure.get('keys', [])
                hd_keys = ['type', 'strategy', 'authority', 'gates', 'centers', 'profile']
                if any(key in keys for key in hd_keys):
                    return True
        
        return False
    
    def _extract_chart_from_file(self, file_info: Dict, username: str) -> Optional[HumanDesignChart]:
        """Extract Human Design chart from uploaded file"""
        try:
            if file_info.get('type') == 'json':
                # For now, create a sample chart based on user's birth data
                return self.generate_chart_from_birth_data(username)
            
            return None
        except Exception as e:
            print(f"Error extracting chart data: {e}")
            return None
    
    def generate_chart_from_birth_data(self, username: str) -> HumanDesignChart:
        """Generate Human Design chart from user's birth information"""
        
        # Load user birth data
        try:
            with open(f"data/{username}_data.json", 'r') as f:
                user_data = json.load(f)
            
            birth_info = user_data.get('birth_info', {})
            birth_date = birth_info.get('date', '1990-01-01')
            
            # Calculate chart based on birth date (simplified)
            from datetime import datetime
            birth_dt = datetime.strptime(birth_date, '%Y-%m-%d')
            day_of_year = birth_dt.timetuple().tm_yday
            
            # Generate primary activations
            sun_gate = ((day_of_year * 64) // 365) + 1
            earth_gate = ((sun_gate + 31) % 64) + 1
            
            # Determine type based on gate activations
            chart_type = self._determine_type_from_gates(sun_gate, earth_gate)
            strategy = self._get_strategy_for_type(chart_type)
            authority = self._get_authority_for_type(chart_type)
            
            gates = [
                {
                    "gate": sun_gate,
                    "line": 4,
                    "planet": "Sun",
                    "name": f"Gate {sun_gate}",
                    "conscious": True
                },
                {
                    "gate": earth_gate, 
                    "line": 2,
                    "planet": "Earth",
                    "name": f"Gate {earth_gate}",
                    "conscious": True
                }
            ]
            
            # Determine defined centers based on gates
            centers = self._calculate_centers_from_gates(gates)
            
            return HumanDesignChart(
                type=chart_type,
                strategy=strategy,
                authority=authority,
                gates=gates,
                centers=centers,
                profile="4/6",  # Common profile
                incarnation_cross=f"Right Angle Cross of {sun_gate}/{earth_gate}",
                definition="Single" if len([c for c in centers.values() if c]) > 1 else "Split"
            )
            
        except Exception as e:
            print(f"Error generating chart: {e}")
            # Return default chart
            return self._get_default_chart()
    
    def _determine_type_from_gates(self, sun_gate: int, earth_gate: int) -> str:
        """Determine Human Design type from gate activations"""
        
        # Simplified type determination
        sacral_gates = [5, 14, 29, 59, 9, 3, 42, 27, 34]
        throat_gates = [62, 23, 56, 35, 12, 45, 33, 8, 31, 20, 16, 21]
        
        if sun_gate in sacral_gates or earth_gate in sacral_gates:
            if sun_gate in throat_gates or earth_gate in throat_gates:
                return "Manifesting Generator"
            else:
                return "Generator"
        elif sun_gate in throat_gates or earth_gate in throat_gates:
            return "Manifestor"
        else:
            return "Projector"
    
    def _get_strategy_for_type(self, chart_type: str) -> str:
        """Get strategy for Human Design type"""
        strategies = {
            "Generator": "To Respond",
            "Manifesting Generator": "To Respond",
            "Manifestor": "To Inform",
            "Projector": "To Wait for Recognition",
            "Reflector": "To Wait a Lunar Cycle"
        }
        return strategies.get(chart_type, "To Respond")
    
    def _get_authority_for_type(self, chart_type: str) -> str:
        """Get authority for Human Design type"""
        authorities = {
            "Generator": "Sacral",
            "Manifesting Generator": "Sacral", 
            "Manifestor": "Emotional",
            "Projector": "Splenic",
            "Reflector": "Lunar"
        }
        return authorities.get(chart_type, "Emotional")
    
    def _calculate_centers_from_gates(self, gates: List[Dict]) -> Dict:
        """Calculate defined centers from gate activations"""
        
        # Gate to center mapping (simplified)
        gate_centers = {
            # Head Center
            64: "Head", 61: "Head", 63: "Head",
            # Ajna Center  
            47: "Ajna", 24: "Ajna", 4: "Ajna", 17: "Ajna", 43: "Ajna", 11: "Ajna",
            # Throat Center
            62: "Throat", 23: "Throat", 56: "Throat", 35: "Throat", 12: "Throat",
            45: "Throat", 33: "Throat", 8: "Throat", 31: "Throat", 20: "Throat", 16: "Throat",
            # G Center
            25: "G", 51: "G", 21: "G", 26: "G", 40: "G", 2: "G", 23: "G", 15: "G",
            # Heart Center
            21: "Heart", 45: "Heart", 26: "Heart", 40: "Heart",
            # Sacral Center
            5: "Sacral", 14: "Sacral", 29: "Sacral", 59: "Sacral", 9: "Sacral", 3: "Sacral", 42: "Sacral", 27: "Sacral", 34: "Sacral",
            # Spleen Center
            48: "Spleen", 57: "Spleen", 44: "Spleen", 50: "Spleen", 32: "Spleen", 28: "Spleen", 18: "Spleen",
            # Solar Plexus Center
            22: "Solar Plexus", 12: "Solar Plexus", 36: "Solar Plexus", 30: "Solar Plexus", 55: "Solar Plexus", 37: "Solar Plexus", 6: "Solar Plexus", 49: "Solar Plexus", 35: "Solar Plexus",
            # Root Center
            53: "Root", 60: "Root", 52: "Root", 19: "Root", 39: "Root", 41: "Root", 58: "Root", 38: "Root", 54: "Root"
        }
        
        defined_centers = set()
        for gate_info in gates:
            gate_num = gate_info.get('gate')
            if gate_num in gate_centers:
                defined_centers.add(gate_centers[gate_num])
        
        # Return all centers with defined status
        all_centers = ["Head", "Ajna", "Throat", "G", "Heart", "Sacral", "Spleen", "Solar Plexus", "Root"]
        return {center: center in defined_centers for center in all_centers}
    
    def _get_default_chart(self) -> HumanDesignChart:
        """Return a default chart for fallback"""
        return HumanDesignChart(
            type="Generator",
            strategy="To Respond", 
            authority="Sacral",
            gates=[
                {"gate": 48, "line": 4, "planet": "Sun", "name": "The Well", "conscious": True},
                {"gate": 21, "line": 2, "planet": "Earth", "name": "The Hunter", "conscious": True}
            ],
            centers={
                "Head": False, "Ajna": True, "Throat": False, "G": False,
                "Heart": False, "Sacral": True, "Spleen": True, "Solar Plexus": False, "Root": False
            },
            profile="4/6",
            incarnation_cross="Right Angle Cross of the Well",
            definition="Single"
        )
    
    def save_chart(self, username: str, chart: HumanDesignChart):
        """Save Human Design chart for user"""
        chart_path = os.path.join(self.chart_storage_path, f"{username}_chart.json")
        
        chart_data = {
            "type": chart.type,
            "strategy": chart.strategy,
            "authority": chart.authority,
            "gates": chart.gates,
            "centers": chart.centers,
            "profile": chart.profile,
            "incarnation_cross": chart.incarnation_cross,
            "definition": chart.definition,
            "generated_timestamp": json.dumps(datetime.now(), default=str)
        }
        
        with open(chart_path, 'w') as f:
            json.dump(chart_data, f, indent=2)
    
    def load_chart(self, username: str) -> Optional[HumanDesignChart]:
        """Load saved Human Design chart for user"""
        chart_path = os.path.join(self.chart_storage_path, f"{username}_chart.json")
        
        if os.path.exists(chart_path):
            with open(chart_path, 'r') as f:
                chart_data = json.load(f)
            
            return HumanDesignChart(
                type=chart_data.get('type', 'Generator'),
                strategy=chart_data.get('strategy', 'To Respond'),
                authority=chart_data.get('authority', 'Sacral'),
                gates=chart_data.get('gates', []),
                centers=chart_data.get('centers', {}),
                profile=chart_data.get('profile', ''),
                incarnation_cross=chart_data.get('incarnation_cross', ''),
                definition=chart_data.get('definition', '')
            )
        
        return None
    
    def generate_field_responses_from_chart(self, chart: HumanDesignChart) -> Dict[str, str]:
        """Generate field responses using the chart data"""
        
        # Convert chart gates to birth data format for field response generator
        birth_data = {
            'gates': chart.gates,
            'type': chart.type,
            'centers': chart.centers
        }
        
        return FieldResponseGenerator.generate_from_birth_data(birth_data)