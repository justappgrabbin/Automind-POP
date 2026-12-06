"""
Field Response Generator - Enhanced field mapping and response generation
Based on C# implementation for consciousness field activation
"""

from typing import Dict, List, Optional
from dataclasses import dataclass

@dataclass
class FieldTrait:
    gate: int
    line: int
    name: str
    stream: str
    planet: str

@dataclass
class NineBodyTraitPackage:
    traits: List[FieldTrait]

class FieldResponseGenerator:
    """Generate field-specific responses based on gate activations"""
    
    @staticmethod
    def generate(package: NineBodyTraitPackage) -> Dict[str, str]:
        """Generate responses for each activated field"""
        field_map = {}
        
        # Assign traits to fields based on gate mapping
        for trait in package.traits:
            field = FieldResponseGenerator._get_field_for_gate(trait.gate)
            if field not in field_map:
                field_map[field] = []
            field_map[field].append(trait)
        
        responses = {}
        for field, traits in field_map.items():
            responses[field] = FieldResponseGenerator._generate_response_for_field(field, traits)
        
        return responses
    
    @staticmethod
    def _get_field_for_gate(gate: int) -> str:
        """Map I Ching gates to consciousness fields"""
        
        # Mind Field - Mental processing, analysis, strategy
        mind_gates = [47, 24, 11, 17, 43, 4, 63, 64, 61, 62]
        
        # Heart Field - Emotional expression, feelings, connection
        heart_gates = [22, 12, 36, 33, 37, 49, 55, 6, 30, 35]
        
        # Body Field - Physical manifestation, action, material
        body_gates = [21, 34, 46, 54, 58, 18, 50, 32, 28, 44]
        
        # Shadow Field - Hidden aspects, unconscious patterns
        shadow_gates = [44, 28, 32, 38, 48, 16, 40, 64, 47, 6]
        
        # Child Field - Innocence, wonder, natural expression
        child_gates = [25, 15, 10, 3, 6, 27, 42, 2, 23, 8]
        
        # Will Field - Personal power, determination, direction
        will_gates = [45, 26, 7, 8, 31, 21, 51, 17, 60, 41]
        
        # Soul Field - Life purpose, identity, authentic self
        soul_gates = [20, 1, 2, 5, 9, 14, 29, 59, 27, 34]
        
        # Spirit Field - Connection to divine, transcendence
        spirit_gates = [40, 19, 41, 30, 29, 13, 49, 55, 22, 12]
        
        if gate in mind_gates:
            return "Mind"
        elif gate in heart_gates:
            return "Heart"
        elif gate in body_gates:
            return "Body"
        elif gate in shadow_gates:
            return "Shadow"
        elif gate in child_gates:
            return "Child"
        elif gate in will_gates:
            return "Will"
        elif gate in soul_gates:
            return "Soul"
        elif gate in spirit_gates:
            return "Spirit"
        else:
            return "Synthesis"
    
    @staticmethod
    def _generate_response_for_field(field: str, traits: List[FieldTrait]) -> str:
        """Generate comprehensive response for activated field"""
        
        field_descriptions = {
            "Mind": "Your mental field is highly activated, bringing clarity and strategic insight.",
            "Heart": "Your emotional field is flowing with deep feelings and authentic expression.",
            "Body": "Your physical field is energized for manifestation and grounded action.",
            "Shadow": "Your shadow field reveals hidden gifts waiting to be integrated.",
            "Child": "Your inner child field sparkles with wonder and natural creativity.",
            "Will": "Your will field powers forward with determination and personal authority.",
            "Soul": "Your soul field resonates with life purpose and authentic identity.",
            "Spirit": "Your spirit field connects you to transcendent wisdom and divine flow.",
            "Synthesis": "Your synthesis field weaves all aspects into unified consciousness."
        }
        
        lines = []
        lines.append(f"🌟 {field} Field Activated:")
        lines.append(field_descriptions.get(field, f"{field} field is awakening new potentials."))
        lines.append("")
        
        for trait in traits:
            lines.append(f"Gate {trait.gate}.{trait.line}: {trait.name}")
            lines.append(f"  Stream: {trait.stream}")
            if trait.planet:
                lines.append(f"  Planetary Influence: {trait.planet}")
            lines.append("")
        
        return "\n".join(lines)
    
    @classmethod
    def create_trait_package_from_chart(cls, chart_data: Dict) -> NineBodyTraitPackage:
        """Create trait package from Human Design chart data"""
        traits = []
        
        # Extract activated gates from chart
        if 'gates' in chart_data:
            for gate_info in chart_data['gates']:
                trait = FieldTrait(
                    gate=gate_info.get('gate', 0),
                    line=gate_info.get('line', 1),
                    name=gate_info.get('name', f"Gate {gate_info.get('gate', 0)}"),
                    stream=gate_info.get('stream', 'Individual'),
                    planet=gate_info.get('planet', 'Earth')
                )
                traits.append(trait)
        
        return NineBodyTraitPackage(traits=traits)
    
    @classmethod
    def get_field_activation_summary(cls, chart_data: Dict) -> Dict[str, int]:
        """Get summary of field activations from chart"""
        trait_package = cls.create_trait_package_from_chart(chart_data)
        
        field_counts = {
            "Mind": 0, "Heart": 0, "Body": 0, "Shadow": 0,
            "Child": 0, "Will": 0, "Soul": 0, "Spirit": 0, "Synthesis": 0
        }
        
        for trait in trait_package.traits:
            field = cls._get_field_for_gate(trait.gate)
            field_counts[field] += 1
        
        return field_counts
    
    @classmethod
    def get_dominant_fields(cls, chart_data: Dict, top_n: int = 3) -> List[str]:
        """Get the most activated fields from chart"""
        field_counts = cls.get_field_activation_summary(chart_data)
        
        # Sort by activation count, return top N
        sorted_fields = sorted(field_counts.items(), key=lambda x: x[1], reverse=True)
        return [field for field, count in sorted_fields[:top_n] if count > 0]
    
    @classmethod
    def generate_from_birth_data(cls, birth_data: Dict) -> Dict[str, str]:
        """Generate field responses directly from birth data (C# equivalent method)"""
        
        # Create detailed field responses based on birth chart activations
        responses = {}
        
        # Extract chart data from birth information
        chart_data = cls._extract_chart_from_birth_data(birth_data)
        
        # Generate specific field responses with gate details
        field_gates = cls._map_birth_gates_to_fields(chart_data)
        
        for field, gates in field_gates.items():
            if gates:  # Only generate response if field has activations
                responses[field] = cls._generate_detailed_field_response(field, gates, birth_data)
        
        return responses
    
    @classmethod
    def _extract_chart_from_birth_data(cls, birth_data: Dict) -> Dict:
        """Extract Human Design chart activations from birth data"""
        
        # Simplified chart extraction based on birth date/time
        from datetime import datetime
        
        try:
            birth_date = datetime.strptime(birth_data.get('date', '1990-01-01'), '%Y-%m-%d')
            day_of_year = birth_date.timetuple().tm_yday
            
            # Generate primary activations based on birth timing
            sun_position = (day_of_year * 360 / 365) % 360
            sun_gate = int((sun_position / 5.625) + 1)
            earth_gate = ((sun_gate + 31) % 64) + 1
            
            # Calculate additional activations
            moon_gate = ((sun_gate + 15) % 64) + 1
            mercury_gate = ((sun_gate + 7) % 64) + 1
            venus_gate = ((sun_gate + 22) % 64) + 1
            mars_gate = ((sun_gate + 44) % 64) + 1
            
            return {
                'gates': [
                    {'gate': sun_gate, 'line': 4, 'planet': 'Sun', 'name': f'Gate {sun_gate}'},
                    {'gate': earth_gate, 'line': 2, 'planet': 'Earth', 'name': f'Gate {earth_gate}'},
                    {'gate': moon_gate, 'line': 1, 'planet': 'Moon', 'name': f'Gate {moon_gate}'},
                    {'gate': mercury_gate, 'line': 3, 'planet': 'Mercury', 'name': f'Gate {mercury_gate}'},
                    {'gate': venus_gate, 'line': 5, 'planet': 'Venus', 'name': f'Gate {venus_gate}'},
                    {'gate': mars_gate, 'line': 6, 'planet': 'Mars', 'name': f'Gate {mars_gate}'}
                ]
            }
        except:
            # Fallback chart
            return {
                'gates': [
                    {'gate': 48, 'line': 4, 'planet': 'Sun', 'name': 'Gate 48'},
                    {'gate': 21, 'line': 4, 'planet': 'Earth', 'name': 'Gate 21'},
                    {'gate': 33, 'line': 2, 'planet': 'Moon', 'name': 'Gate 33'}
                ]
            }
    
    @classmethod
    def _map_birth_gates_to_fields(cls, chart_data: Dict) -> Dict[str, List[Dict]]:
        """Map activated gates to their corresponding fields"""
        field_gates = {
            "Mind": [], "Heart": [], "Body": [], "Shadow": [],
            "Child": [], "Will": [], "Soul": [], "Spirit": [], "Synthesis": []
        }
        
        for gate_info in chart_data.get('gates', []):
            field = cls._get_field_for_gate(gate_info['gate'])
            field_gates[field].append(gate_info)
        
        return field_gates
    
    @classmethod
    def _generate_detailed_field_response(cls, field: str, gates: List[Dict], birth_data: Dict) -> str:
        """Generate detailed field response matching C# output format"""
        
        field_responses = {
            "Mind": [
                "Your thinking is angular and compressed.",
                "Mental pressure builds toward breakthrough insights.",
                "Analysis patterns seek perfect clarity.",
                "Strategic awareness cuts through confusion."
            ],
            "Heart": [
                "You seek coherence through emotional expression.",
                "Feeling states need authentic acknowledgment.", 
                "Connection drives your relational patterns.",
                "Heart wisdom flows when pressure releases."
            ],
            "Body": [
                "Physical resistance gathers energy for action.",
                "Material manifestation requires grounded focus.",
                "Body wisdom speaks through sensation.",
                "Control stress needs conscious release."
            ],
            "Shadow": [
                "Loops emerge when core gates are ignored.",
                "Hidden patterns reveal unconscious gifts.",
                "Fear transforms into conscious power.",
                "Shadow integration unlocks authentic expression."
            ],
            "Child": [
                "Natural wonder seeks safe expression.",
                "Innocent perception cuts through complexity.",
                "Creative spontaneity needs encouragement.",
                "Inner child holds keys to authentic joy."
            ],
            "Will": [
                "Personal authority demands conscious direction.",
                "Willpower focuses on meaningful goals.",
                "Determination overcomes resistance patterns.",
                "Self-sovereignty emerges through choice."
            ],
            "Soul": [
                "Life purpose calls for authentic expression.",
                "Identity crystallizes through conscious living.",
                "Soul mission transcends personal limitations.",
                "Authentic self emerges through integration."
            ],
            "Spirit": [
                "Divine connection transcends ordinary awareness.",
                "Spiritual wisdom flows through surrender.",
                "Higher consciousness guides daily choices.",
                "Transcendent awareness dissolves separation."
            ]
        }
        
        base_responses = field_responses.get(field, ["This field seeks conscious activation."])
        
        response_parts = []
        
        # Add primary field description with specific gate
        if gates:
            primary_gate = gates[0]
            gate_num = primary_gate['gate']
            line_num = primary_gate['line']
            
            primary_response = base_responses[0]
            response_parts.append(f"{primary_response} Gate {gate_num}.{line_num} drives pressure to know...")
        
        # Add additional gates if present
        for i, gate_info in enumerate(gates[1:], 1):
            if i < len(base_responses):
                gate_response = base_responses[i].replace("You", "This activation")
                response_parts.append(f"Gate {gate_info['gate']}.{gate_info['line']} {gate_response.lower()}")
        
        return " ".join(response_parts)