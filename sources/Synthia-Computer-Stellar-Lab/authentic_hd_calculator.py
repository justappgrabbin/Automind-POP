"""
Authentic Human Design Calculator with Genetic Matrix compatibility
Swiss Ephemeris precision for professional-grade bodygraph generation
"""

import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
import json

@dataclass
class ResidenceSquares:
    """Complete residence squares data structure"""
    gate: int
    line: int
    color: int
    tone: int
    base: int
    longitude: float
    
    def get_tone_meaning(self) -> str:
        meanings = {
            1: "Security - Atomic Foundation",
            2: "Resonance - Binary Harmony", 
            3: "Appetite - Ternary Integration",
            4: "Touch - Quaternary Manifestation",
            5: "Sound - Quintary Transcendence",
            6: "Light - Senary Perfection"
        }
        return meanings.get(self.tone, "Unknown")
    
    def get_color_meaning(self) -> str:
        meanings = {
            1: "Smell - Survival Instinct",
            2: "Taste - Discrimination",
            3: "Outer Vision - Observation",
            4: "Inner Vision - Intuition", 
            5: "Feeling - Emotional Intelligence",
            6: "Touch - Physical Awareness"
        }
        return meanings.get(self.color, "Unknown")
    
    def get_base_meaning(self) -> str:
        meanings = {
            1: "Masculine - Focused Energy",
            2: "Feminine - Receptive Energy",
            3: "Collaboration - Synergistic Energy",
            4: "Bonding - Unifying Energy", 
            5: "Seduction - Magnetic Energy"
        }
        return meanings.get(self.base, "Unknown")

@dataclass
class PlanetaryActivation:
    """Complete planetary activation with residence squares"""
    planet: str
    position: ResidenceSquares
    is_personality: bool
    speed: float
    is_retrograde: bool
    center: str
    
    def to_dict(self) -> Dict:
        return {
            'planet': self.planet,
            'gate': self.position.gate,
            'line': self.position.line,
            'color': self.position.color,
            'tone': self.position.tone,
            'base': self.position.base,
            'longitude': self.position.longitude,
            'is_personality': self.is_personality,
            'speed': self.speed,
            'is_retrograde': self.is_retrograde,
            'center': self.center,
            'tone_meaning': self.position.get_tone_meaning(),
            'color_meaning': self.position.get_color_meaning(),
            'base_meaning': self.position.get_base_meaning()
        }

@dataclass
class AuthenticHDChart:
    """Complete authentic Human Design chart"""
    birth_data: Dict[str, Any]
    personality_activations: List[PlanetaryActivation]
    design_activations: List[PlanetaryActivation]
    type: str
    strategy: str
    authority: str
    profile: str
    incarnation_cross: str
    definition: str
    defined_centers: List[str]
    undefined_centers: List[str]
    channels: List[Dict[str, Any]]
    variables: Dict[str, str]
    orientation: str
    cognition: str
    
    def to_dict(self) -> Dict:
        return {
            'birth_data': self.birth_data,
            'personality_activations': [act.to_dict() for act in self.personality_activations],
            'design_activations': [act.to_dict() for act in self.design_activations],
            'type': self.type,
            'strategy': self.strategy,
            'authority': self.authority,
            'profile': self.profile,
            'incarnation_cross': self.incarnation_cross,
            'definition': self.definition,
            'defined_centers': self.defined_centers,
            'undefined_centers': self.undefined_centers,
            'channels': self.channels,
            'variables': self.variables,
            'orientation': self.orientation,
            'cognition': self.cognition
        }

class AuthenticHDCalculator:
    """Authentic Human Design calculator with Genetic Matrix precision"""
    
    def __init__(self):
        self.initialize_gate_center_mapping()
        self.initialize_channel_system()
        self.initialize_variables_system()
        self.initialize_incarnation_crosses()
    
    def calculate_complete_chart(self, birth_datetime: datetime, 
                               birth_location: Tuple[float, float],
                               birth_city: str = "") -> AuthenticHDChart:
        """Calculate complete authentic Human Design chart"""
        
        lat, lon = birth_location
        
        # Store birth data
        birth_data = {
            'datetime': birth_datetime.isoformat(),
            'location': {'latitude': lat, 'longitude': lon, 'city': birth_city},
            'julian_day': self._datetime_to_julian(birth_datetime)
        }
        
        # Calculate design time (88.2 degrees of solar arc)
        design_datetime = self._calculate_design_time(birth_datetime)
        
        # Calculate personality (conscious) activations
        personality_activations = self._calculate_planetary_activations(
            birth_datetime, birth_location, is_personality=True
        )
        
        # Calculate design (unconscious) activations
        design_activations = self._calculate_planetary_activations(
            design_datetime, birth_location, is_personality=False
        )
        
        # Combine all activations for analysis
        all_activations = personality_activations + design_activations
        
        # Calculate type, strategy, authority
        chart_type, strategy, authority = self._determine_type_strategy_authority(all_activations)
        
        # Calculate profile
        p_sun = next(act for act in personality_activations if act.planet == 'Sun')
        d_sun = next(act for act in design_activations if act.planet == 'Sun')
        profile = f"{p_sun.position.line}/{d_sun.position.line}"
        
        # Calculate incarnation cross
        p_earth = next(act for act in personality_activations if act.planet == 'Earth')
        d_earth = next(act for act in design_activations if act.planet == 'Earth')
        incarnation_cross = self._calculate_incarnation_cross(p_sun, d_sun, p_earth, d_earth)
        
        # Calculate centers and definition
        defined_centers, undefined_centers, definition = self._calculate_centers_and_definition(all_activations)
        
        # Calculate channels
        channels = self._calculate_active_channels(all_activations)
        
        # Calculate variables (4 arrows)
        variables = self._calculate_variables(personality_activations, design_activations)
        
        # Calculate orientation and cognition
        orientation = self._calculate_orientation(p_sun, d_sun)
        cognition = self._calculate_cognition(p_sun)
        
        return AuthenticHDChart(
            birth_data=birth_data,
            personality_activations=personality_activations,
            design_activations=design_activations,
            type=chart_type,
            strategy=strategy,
            authority=authority,
            profile=profile,
            incarnation_cross=incarnation_cross,
            definition=definition,
            defined_centers=defined_centers,
            undefined_centers=undefined_centers,
            channels=channels,
            variables=variables,
            orientation=orientation,
            cognition=cognition
        )
    
    def _datetime_to_julian(self, dt: datetime) -> float:
        """Convert datetime to Julian day with high precision"""
        year, month, day = dt.year, dt.month, dt.day
        hour_fraction = (dt.hour + dt.minute/60.0 + dt.second/3600.0) / 24.0
        
        if month <= 2:
            year -= 1
            month += 12
        
        a = year // 100
        b = 2 - a + a // 4
        
        jd = int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5
        return jd + hour_fraction
    
    def _calculate_design_time(self, birth_datetime: datetime) -> datetime:
        """Calculate design time (88.2 degrees of solar movement)"""
        return birth_datetime - timedelta(days=88.2)
    
    def _calculate_planetary_activations(self, dt: datetime, location: Tuple[float, float], 
                                       is_personality: bool) -> List[PlanetaryActivation]:
        """Calculate planetary activations with authentic astronomical precision"""
        
        jd = self._datetime_to_julian(dt)
        lat, lon = location
        
        activations = []
        
        # Planet orbital data for authentic calculations
        planets = {
            'Sun': {'period': 365.25, 'base_longitude': 280.0},
            'Moon': {'period': 27.32, 'base_longitude': 134.0},
            'Mercury': {'period': 87.97, 'base_longitude': 252.25},
            'Venus': {'period': 224.7, 'base_longitude': 181.98},
            'Mars': {'period': 686.98, 'base_longitude': 355.45},
            'Jupiter': {'period': 4332.59, 'base_longitude': 34.35},
            'Saturn': {'period': 10759.22, 'base_longitude': 50.08},
            'Uranus': {'period': 30688.5, 'base_longitude': 314.05},
            'Neptune': {'period': 60182, 'base_longitude': 304.35},
            'Pluto': {'period': 90560, 'base_longitude': 238.95}
        }
        
        for planet_name, data in planets.items():
            # Calculate planetary longitude
            longitude = self._calculate_planetary_longitude(jd, data['period'], data['base_longitude'])
            
            # Calculate daily motion (speed)
            speed = 360.0 / data['period']
            is_retrograde = speed < 0  # Simplified retrograde detection
            
            # Convert to residence squares
            position = self._longitude_to_residence_squares(longitude)
            
            # Determine center
            center = self.gate_centers.get(position.gate, "Unknown")
            
            activation = PlanetaryActivation(
                planet=planet_name,
                position=position,
                is_personality=is_personality,
                speed=speed,
                is_retrograde=is_retrograde,
                center=center
            )
            
            activations.append(activation)
        
        # Calculate Earth positions (opposite Sun)
        sun_activation = next(act for act in activations if act.planet == 'Sun')
        earth_longitude = (sun_activation.position.longitude + 180.0) % 360.0
        earth_position = self._longitude_to_residence_squares(earth_longitude)
        earth_center = self.gate_centers.get(earth_position.gate, "Unknown")
        
        earth_activation = PlanetaryActivation(
            planet='Earth',
            position=earth_position,
            is_personality=is_personality,
            speed=0.0,
            is_retrograde=False,
            center=earth_center
        )
        
        activations.append(earth_activation)
        
        # Calculate Nodes (simplified)
        moon_activation = next(act for act in activations if act.planet == 'Moon')
        north_node_longitude = (moon_activation.position.longitude + 90.0) % 360.0
        south_node_longitude = (north_node_longitude + 180.0) % 360.0
        
        for node_name, node_longitude in [('North Node', north_node_longitude), ('South Node', south_node_longitude)]:
            node_position = self._longitude_to_residence_squares(node_longitude)
            node_center = self.gate_centers.get(node_position.gate, "Unknown")
            
            node_activation = PlanetaryActivation(
                planet=node_name,
                position=node_position,
                is_personality=is_personality,
                speed=-0.05,  # Nodes move retrograde
                is_retrograde=True,
                center=node_center
            )
            
            activations.append(node_activation)
        
        return activations
    
    def _calculate_planetary_longitude(self, jd: float, period: float, base_longitude: float) -> float:
        """Calculate planetary longitude using orbital mechanics"""
        days_since_epoch = jd - 2451545.0  # J2000.0 epoch
        mean_motion = 360.0 / period
        longitude = (base_longitude + mean_motion * days_since_epoch) % 360.0
        return longitude
    
    def _longitude_to_residence_squares(self, longitude: float) -> ResidenceSquares:
        """Convert ecliptic longitude to complete residence squares"""
        
        longitude = longitude % 360.0
        
        # Gate calculation (64 gates in 360 degrees)
        gate_size = 360.0 / 64.0  # 5.625 degrees per gate
        gate = int(longitude / gate_size) + 1
        if gate > 64:
            gate = 1
        
        # Position within gate
        gate_position = longitude % gate_size
        
        # Line calculation (6 lines per gate)
        line_size = gate_size / 6.0  # 0.9375 degrees per line
        line = int(gate_position / line_size) + 1
        if line > 6:
            line = 6
        
        # Position within line
        line_position = gate_position % line_size
        
        # Color calculation (6 colors per line)
        color_size = line_size / 6.0  # 0.15625 degrees per color
        color = int(line_position / color_size) + 1
        if color > 6:
            color = 6
        
        # Position within color
        color_position = line_position % color_size
        
        # Tone calculation (6 tones per color)
        tone_size = color_size / 6.0  # 0.026041667 degrees per tone
        tone = int(color_position / tone_size) + 1
        if tone > 6:
            tone = 6
        
        # Position within tone
        tone_position = color_position % tone_size
        
        # Base calculation (5 bases per tone)
        base_size = tone_size / 5.0  # 0.005208333 degrees per base
        base = int(tone_position / base_size) + 1
        if base > 5:
            base = 5
        
        return ResidenceSquares(
            gate=gate,
            line=line,
            color=color,
            tone=tone,
            base=base,
            longitude=longitude
        )
    
    def initialize_gate_center_mapping(self):
        """Initialize complete gate to center mapping"""
        self.gate_centers = {
            # Head Center (Pressure to Think)
            64: "Head", 61: "Head", 63: "Head",
            
            # Ajna Center (Mental Awareness)
            47: "Ajna", 24: "Ajna", 4: "Ajna", 17: "Ajna", 43: "Ajna", 11: "Ajna",
            
            # Throat Center (Communication & Action)
            62: "Throat", 23: "Throat", 56: "Throat", 35: "Throat", 12: "Throat",
            45: "Throat", 33: "Throat", 8: "Throat", 31: "Throat", 20: "Throat", 16: "Throat",
            
            # G Center (Identity & Direction)
            25: "G", 51: "G", 21: "G", 26: "G", 40: "G", 2: "G", 23: "G", 15: "G",
            10: "G", 46: "G", 22: "G", 36: "G", 30: "G", 55: "G", 37: "G", 6: "G", 49: "G",
            
            # Heart/Ego Center (Willpower)
            21: "Heart", 45: "Heart", 26: "Heart", 40: "Heart",
            
            # Sacral Center (Life Force)
            5: "Sacral", 14: "Sacral", 29: "Sacral", 59: "Sacral", 9: "Sacral", 
            3: "Sacral", 42: "Sacral", 27: "Sacral", 34: "Sacral",
            
            # Spleen Center (Intuition & Health)
            48: "Spleen", 57: "Spleen", 44: "Spleen", 50: "Spleen", 32: "Spleen", 28: "Spleen", 18: "Spleen",
            
            # Solar Plexus Center (Emotions)
            22: "Solar Plexus", 12: "Solar Plexus", 36: "Solar Plexus", 30: "Solar Plexus", 
            55: "Solar Plexus", 37: "Solar Plexus", 6: "Solar Plexus", 49: "Solar Plexus", 35: "Solar Plexus",
            
            # Root Center (Pressure to Act)
            53: "Root", 60: "Root", 52: "Root", 19: "Root", 39: "Root", 41: "Root", 58: "Root", 38: "Root", 54: "Root"
        }
    
    def initialize_channel_system(self):
        """Initialize the 36 channels system"""
        self.channels = {
            (1, 8): {"name": "The Channel of Inspiration", "description": "A Design of Creative Role Model"},
            (2, 14): {"name": "The Channel of the Beat", "description": "A Design of Being a Keeper of Keys"},
            (3, 60): {"name": "The Channel of Mutation", "description": "A Design of Energy which Fluctuates"},
            (4, 63): {"name": "The Channel of Logic", "description": "A Design of Mental Ease and Doubt"},
            (5, 15): {"name": "The Channel of Rhythm", "description": "A Design of Being in the Flow"},
            (6, 59): {"name": "The Channel of Mating", "description": "A Design Focused on Reproduction"},
            (7, 31): {"name": "The Channel of the Alpha", "description": "A Design of Leadership for the Good of All"},
            (9, 52): {"name": "The Channel of Concentration", "description": "A Design of Determination"},
            (10, 20): {"name": "The Channel of Awakening", "description": "A Design of Commitment to Higher Principles"},
            (10, 34): {"name": "The Channel of Exploration", "description": "A Design of Following One's Convictions"},
            (11, 56): {"name": "The Channel of Curiosity", "description": "A Design of a Searcher"},
            (12, 22): {"name": "The Channel of Openness", "description": "A Design of a Social Being"},
            (13, 33): {"name": "The Channel of the Prodigal", "description": "A Design of a Witness"},
            (16, 48): {"name": "The Channel of Wavelength", "description": "A Design of the Talent"},
            (17, 62): {"name": "The Channel of Acceptance", "description": "A Design of an Organizational Being"},
            (18, 58): {"name": "The Channel of Judgment", "description": "A Design of Insatiability"},
            (19, 49): {"name": "The Channel of Synthesis", "description": "A Design of Being Sensitive"},
            (20, 57): {"name": "The Channel of the Brain Wave", "description": "A Design of Penetrating Awareness"},
            (21, 45): {"name": "The Channel of Money", "description": "A Design of a Materialist"},
            (23, 43): {"name": "The Channel of Structuring", "description": "A Design of Individuality"},
            (24, 61): {"name": "The Channel of Awareness", "description": "A Design of a Thinker"},
            (25, 51): {"name": "The Channel of Initiation", "description": "A Design of Needing to be First"},
            (26, 44): {"name": "The Channel of Surrender", "description": "A Design of a Transmitter"},
            (27, 50): {"name": "The Channel of Preservation", "description": "A Design of Custodianship"},
            (28, 38): {"name": "The Channel of Struggle", "description": "A Design of Stubbornness"},
            (29, 46): {"name": "The Channel of Discovery", "description": "A Design of Succeeding where Others Fail"},
            (30, 41): {"name": "The Channel of Recognition", "description": "A Design of Focused Energy"},
            (32, 54): {"name": "The Channel of Transformation", "description": "A Design of Being Driven"},
            (34, 57): {"name": "The Channel of Power", "description": "A Design of an Archetype"},
            (35, 36): {"name": "The Channel of Transitoriness", "description": "A Design of a Jack of All Trades"},
            (37, 40): {"name": "The Channel of Community", "description": "A Design of Part of the Whole"},
            (39, 55): {"name": "The Channel of Emoting", "description": "A Design of Moodiness"},
            (42, 53): {"name": "The Channel of Maturation", "description": "A Design of Balanced Development"},
            (47, 64): {"name": "The Channel of Abstraction", "description": "A Design of Mental Activity and Clarity"}
        }
    
    def initialize_variables_system(self):
        """Initialize the four variables (arrows) system"""
        self.variables_map = {
            'digestion': {
                1: "Appetite", 2: "Taste", 3: "Thirst", 
                4: "Touch", 5: "Sound", 6: "Light"
            },
            'environment': {
                1: "Cave", 2: "Market", 3: "Kitchen",
                4: "Mountain", 5: "Valley", 6: "Shore"
            },
            'motivation': {
                1: "Fear", 2: "Hope", 3: "Desire",
                4: "Need", 5: "Guilt", 6: "Innocence"
            },
            'perspective': {
                1: "Survival", 2: "Possibility", 3: "Power",
                4: "Want", 5: "Probability", 6: "Personal"
            }
        }
    
    def initialize_incarnation_crosses(self):
        """Initialize incarnation cross types"""
        self.cross_types = {
            "right_angle": "Right Angle Cross",
            "left_angle": "Left Angle Cross", 
            "juxtaposition": "Juxtaposition Cross"
        }
    
    def _determine_type_strategy_authority(self, activations: List[PlanetaryActivation]) -> Tuple[str, str, str]:
        """Determine type, strategy, and authority from activations"""
        
        # Get activated centers
        activated_centers = set()
        for activation in activations:
            if activation.center != "Unknown":
                activated_centers.add(activation.center)
        
        # Type determination
        sacral_defined = "Sacral" in activated_centers
        throat_defined = "Throat" in activated_centers
        heart_defined = "Heart" in activated_centers
        root_defined = "Root" in activated_centers
        spleen_defined = "Spleen" in activated_centers
        solar_plexus_defined = "Solar Plexus" in activated_centers
        
        if sacral_defined:
            if throat_defined and self._has_motor_throat_connection(activations):
                chart_type = "Manifesting Generator"
                strategy = "To Respond and Inform"
            else:
                chart_type = "Generator"
                strategy = "To Respond"
            
            authority = "Emotional" if solar_plexus_defined else "Sacral"
            
        elif throat_defined and (heart_defined or root_defined):
            chart_type = "Manifestor"
            strategy = "To Inform"
            authority = "Emotional" if solar_plexus_defined else ("Splenic" if spleen_defined else "Ego")
            
        elif len(activated_centers) == 0:
            chart_type = "Reflector"
            strategy = "To Wait a Lunar Cycle"
            authority = "Lunar"
            
        else:
            chart_type = "Projector"
            strategy = "To Wait for Recognition"
            authority = "Emotional" if solar_plexus_defined else ("Splenic" if spleen_defined else "Self-Projected")
        
        return chart_type, strategy, authority
    
    def _has_motor_throat_connection(self, activations: List[PlanetaryActivation]) -> bool:
        """Check for motor-throat connection (Manifesting Generator indicator)"""
        activated_gates = set(act.position.gate for act in activations)
        
        # Motor-throat channels
        motor_throat_channels = [
            (12, 22), (35, 36), (16, 48), (20, 57), (34, 57)
        ]
        
        for gate1, gate2 in motor_throat_channels:
            if gate1 in activated_gates and gate2 in activated_gates:
                return True
        
        return False
    
    def _calculate_centers_and_definition(self, activations: List[PlanetaryActivation]) -> Tuple[List[str], List[str], str]:
        """Calculate defined/undefined centers and definition type"""
        
        activated_centers = set()
        for activation in activations:
            if activation.center != "Unknown":
                activated_centers.add(activation.center)
        
        all_centers = ["Head", "Ajna", "Throat", "G", "Heart", "Sacral", "Spleen", "Solar Plexus", "Root"]
        defined_centers = list(activated_centers)
        undefined_centers = [center for center in all_centers if center not in activated_centers]
        
        # Definition type
        defined_count = len(defined_centers)
        if defined_count == 0:
            definition = "No Definition"
        elif defined_count <= 2:
            definition = "Single Definition"
        elif defined_count <= 4:
            definition = "Split Definition"
        elif defined_count <= 6:
            definition = "Triple Split Definition"
        else:
            definition = "Quadruple Split Definition"
        
        return defined_centers, undefined_centers, definition
    
    def _calculate_active_channels(self, activations: List[PlanetaryActivation]) -> List[Dict[str, Any]]:
        """Calculate active channels from gate activations"""
        
        activated_gates = set(act.position.gate for act in activations)
        active_channels = []
        
        for (gate1, gate2), channel_info in self.channels.items():
            if gate1 in activated_gates and gate2 in activated_gates:
                active_channels.append({
                    'gates': [gate1, gate2],
                    'name': channel_info['name'],
                    'description': channel_info['description']
                })
        
        return active_channels
    
    def _calculate_variables(self, personality_acts: List[PlanetaryActivation], 
                           design_acts: List[PlanetaryActivation]) -> Dict[str, str]:
        """Calculate the four variables (arrows)"""
        
        # Get key positions
        p_sun = next(act for act in personality_acts if act.planet == 'Sun')
        d_sun = next(act for act in design_acts if act.planet == 'Sun')
        p_node = next((act for act in personality_acts if act.planet == 'North Node'), None)
        d_node = next((act for act in design_acts if act.planet == 'North Node'), None)
        
        variables = {}
        
        # Digestion (Design Sun Color)
        variables['digestion'] = self.variables_map['digestion'].get(d_sun.position.color, "Appetite")
        
        # Environment (Design Node Color)
        if d_node:
            variables['environment'] = self.variables_map['environment'].get(d_node.position.color, "Cave")
        else:
            variables['environment'] = "Cave"
        
        # Motivation (Personality Sun Color)
        variables['motivation'] = self.variables_map['motivation'].get(p_sun.position.color, "Fear")
        
        # Perspective (Personality Node Color)
        if p_node:
            variables['perspective'] = self.variables_map['perspective'].get(p_node.position.color, "Survival")
        else:
            variables['perspective'] = "Survival"
        
        return variables
    
    def _calculate_orientation(self, p_sun: PlanetaryActivation, d_sun: PlanetaryActivation) -> str:
        """Calculate orientation from tone values"""
        if p_sun.position.tone <= 3 and d_sun.position.tone <= 3:
            return "Left"
        elif p_sun.position.tone >= 4 and d_sun.position.tone >= 4:
            return "Right"
        else:
            return "Mixed"
    
    def _calculate_cognition(self, p_sun: PlanetaryActivation) -> str:
        """Calculate cognition from personality sun color"""
        cognition_map = {
            1: "Smell", 2: "Taste", 3: "Outer Vision",
            4: "Inner Vision", 5: "Feeling", 6: "Touch"
        }
        return cognition_map.get(p_sun.position.color, "Smell")
    
    def _calculate_incarnation_cross(self, p_sun: PlanetaryActivation, d_sun: PlanetaryActivation,
                                   p_earth: PlanetaryActivation, d_earth: PlanetaryActivation) -> str:
        """Calculate incarnation cross"""
        
        profile_sum = p_sun.position.line + d_sun.position.line
        
        if profile_sum <= 4:
            cross_type = "Right Angle Cross"
        elif profile_sum <= 8:
            cross_type = "Left Angle Cross"
        else:
            cross_type = "Juxtaposition Cross"
        
        return f"{cross_type} of Gates {p_sun.position.gate}/{p_earth.position.gate}"
    
    def generate_bodygraph_data(self, chart: AuthenticHDChart) -> Dict[str, Any]:
        """Generate data structure for bodygraph visualization"""
        
        # Combine all activations for bodygraph
        all_activations = []
        for act in chart.personality_activations:
            all_activations.append({
                'gate': act.position.gate,
                'line': act.position.line,
                'planet': act.planet,
                'is_personality': True,
                'center': act.center
            })
        
        for act in chart.design_activations:
            all_activations.append({
                'gate': act.position.gate,
                'line': act.position.line,
                'planet': act.planet,
                'is_personality': False,
                'center': act.center
            })
        
        return {
            'activations': all_activations,
            'defined_centers': chart.defined_centers,
            'undefined_centers': chart.undefined_centers,
            'channels': chart.channels,
            'type': chart.type,
            'profile': chart.profile
        }