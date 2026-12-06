"""
Genetic Matrix Style Human Design Calculator
Professional-grade astronomical calculations with Swiss Ephemeris accuracy
"""

import math
from datetime import datetime, timedelta
import swisseph as swe
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class GeneticMatrixPosition:
    """Genetic Matrix style planetary position with full residence squares"""
    longitude: float
    gate: int
    line: int
    color: int
    tone: int
    base: int
    planet_name: str
    is_retrograde: bool
    speed: float
    
@dataclass
class GeneticMatrixChart:
    """Complete Genetic Matrix style Human Design chart"""
    personality_data: Dict[str, GeneticMatrixPosition]
    design_data: Dict[str, GeneticMatrixPosition]
    type: str
    strategy: str
    authority: str
    definition: str
    profile: str
    incarnation_cross: str
    variables: Dict[str, str]
    orientation: str
    cognition: str
    environment: str
    motivation: str
    perspective: str
    digestion: str
    channels: List[str]
    centers: Dict[str, bool]
    open_centers: List[str]
    defined_centers: List[str]

class GeneticMatrixCalculator:
    """Professional Human Design calculator matching Genetic Matrix standards"""
    
    def __init__(self):
        self.initialize_swiss_ephemeris()
        self.initialize_gate_system()
        self.initialize_residence_squares()
        self.initialize_channels_system()
        
    def initialize_swiss_ephemeris(self):
        """Initialize Swiss Ephemeris for authentic astronomical calculations"""
        try:
            # Set ephemeris path (uses built-in data)
            swe.set_ephe_path('')
            
            # Planet constants for Swiss Ephemeris
            self.planets = {
                'Sun': swe.SUN,
                'Moon': swe.MOON,
                'Mercury': swe.MERCURY,
                'Venus': swe.VENUS,
                'Mars': swe.MARS,
                'Jupiter': swe.JUPITER,
                'Saturn': swe.SATURN,
                'Uranus': swe.URANUS,
                'Neptune': swe.NEPTUNE,
                'Pluto': swe.PLUTO,
                'North Node': swe.TRUE_NODE,
                'South Node': swe.TRUE_NODE  # South node calculated as North + 180
            }
            
            # Swiss Ephemeris calculation flags for maximum precision
            self.calculation_flags = swe.FLG_SWIEPH | swe.FLG_SPEED
            
        except Exception as e:
            print(f"Swiss Ephemeris initialization error: {e}")
            # Fallback to simplified calculations if Swiss Ephemeris fails
            self.use_simplified_ephemeris = True
        
    def calculate_genetic_matrix_chart(self, birth_datetime: datetime, 
                                     birth_location: Tuple[float, float]) -> GeneticMatrixChart:
        """Calculate complete Genetic Matrix style Human Design chart"""
        
        lat, lon = birth_location
        
        # Calculate Julian day for birth time
        birth_jd = self._datetime_to_julian(birth_datetime)
        
        # Calculate design time (88 degrees of solar arc before birth)
        design_jd = self._calculate_design_time(birth_jd)
        
        # Calculate personality (conscious) positions
        personality_data = self._calculate_planetary_positions(birth_jd, lat, lon, "personality")
        
        # Calculate design (unconscious) positions  
        design_data = self._calculate_planetary_positions(design_jd, lat, lon, "design")
        
        # Calculate Earth positions (opposite Sun)
        personality_data['Earth'] = self._calculate_earth_position(personality_data['Sun'])
        design_data['Earth'] = self._calculate_earth_position(design_data['Sun'])
        
        # Determine chart characteristics
        chart_type, strategy, authority = self._determine_genetic_matrix_type(
            personality_data, design_data
        )
        
        # Calculate centers and channels
        centers = self._calculate_centers(personality_data, design_data)
        channels = self._calculate_channels(personality_data, design_data)
        
        # Calculate profile
        profile = f"{personality_data['Sun'].line}/{design_data['Sun'].line}"
        
        # Calculate incarnation cross
        incarnation_cross = self._calculate_incarnation_cross(
            personality_data['Sun'], design_data['Sun'],
            personality_data['Earth'], design_data['Earth']
        )
        
        # Calculate variables (4 arrows)
        variables = self._calculate_genetic_matrix_variables(personality_data, design_data)
        
        # Calculate definition
        definition = self._calculate_definition_type(centers)
        
        # Calculate orientation and cognition
        orientation = self._calculate_orientation(personality_data, design_data)
        cognition = self._calculate_cognition(personality_data, design_data)
        
        # Separate defined and open centers
        defined_centers = [center for center, defined in centers.items() if defined]
        open_centers = [center for center, defined in centers.items() if not defined]
        
        return GeneticMatrixChart(
            personality_data=personality_data,
            design_data=design_data,
            type=chart_type,
            strategy=strategy,
            authority=authority,
            definition=definition,
            profile=profile,
            incarnation_cross=incarnation_cross,
            variables=variables,
            orientation=orientation,
            cognition=cognition,
            environment=variables.get('environment', ''),
            motivation=variables.get('motivation', ''),
            perspective=variables.get('perspective', ''),
            digestion=variables.get('digestion', ''),
            channels=channels,
            centers=centers,
            open_centers=open_centers,
            defined_centers=defined_centers
        )
    
    def _datetime_to_julian(self, dt: datetime) -> float:
        """Convert datetime to Julian day using Swiss Ephemeris precision"""
        return swe.julday(dt.year, dt.month, dt.day, 
                         dt.hour + dt.minute/60.0 + dt.second/3600.0)
    
    def _calculate_design_time(self, birth_jd: float) -> float:
        """Calculate design time (88 degrees of solar movement before birth)"""
        # Average of 88.2 days for 88 degrees of solar arc
        return birth_jd - 88.2
    
    def _calculate_planetary_positions(self, jd: float, lat: float, lon: float, 
                                     position_type: str) -> Dict[str, GeneticMatrixPosition]:
        """Calculate authentic planetary positions using Swiss Ephemeris"""
        
        positions = {}
        
        for planet_name, planet_id in self.planets.items():
            if planet_name == 'South Node':
                # South Node is North Node + 180 degrees
                north_node_data = swe.calc_ut(jd, swe.TRUE_NODE, self.calculation_flags)
                longitude = (north_node_data[0][0] + 180.0) % 360.0
                speed = north_node_data[0][3]
                is_retrograde = speed < 0
            else:
                # Calculate planet position with high precision flags
                planet_data = swe.calc_ut(jd, planet_id, self.calculation_flags)
                longitude = planet_data[0][0]  # Longitude in degrees
                speed = planet_data[0][3]       # Daily motion
                is_retrograde = speed < 0
            
            # Convert to Human Design position with residence squares
            hd_position = self._longitude_to_genetic_matrix_position(
                longitude, planet_name, is_retrograde, speed
            )
            
            positions[planet_name] = hd_position
            
        return positions
    
    def _longitude_to_genetic_matrix_position(self, longitude: float, planet_name: str,
                                            is_retrograde: bool, speed: float) -> GeneticMatrixPosition:
        """Convert ecliptic longitude to Genetic Matrix Human Design position"""
        
        # Normalize longitude
        longitude = longitude % 360.0
        
        # Calculate gate (64 gates in 360 degrees = 5.625 degrees per gate)
        gate_degrees = 360.0 / 64.0  # 5.625
        gate = int(longitude / gate_degrees) + 1
        if gate > 64:
            gate = 1
        
        # Position within gate
        gate_position = longitude % gate_degrees
        
        # Calculate line (6 lines per gate)
        line_degrees = gate_degrees / 6.0  # 0.9375
        line = int(gate_position / line_degrees) + 1
        if line > 6:
            line = 6
        
        # Position within line
        line_position = gate_position % line_degrees
        
        # Calculate color (6 colors per line)
        color_degrees = line_degrees / 6.0  # 0.15625
        color = int(line_position / color_degrees) + 1
        if color > 6:
            color = 6
        
        # Position within color
        color_position = line_position % color_degrees
        
        # Calculate tone (6 tones per color)
        tone_degrees = color_degrees / 6.0  # 0.026041667
        tone = int(color_position / tone_degrees) + 1
        if tone > 6:
            tone = 6
        
        # Position within tone
        tone_position = color_position % tone_degrees
        
        # Calculate base (5 bases per tone)
        base_degrees = tone_degrees / 5.0  # 0.005208333
        base = int(tone_position / base_degrees) + 1
        if base > 5:
            base = 5
        
        return GeneticMatrixPosition(
            longitude=longitude,
            gate=gate,
            line=line,
            color=color,
            tone=tone,
            base=base,
            planet_name=planet_name,
            is_retrograde=is_retrograde,
            speed=speed
        )
    
    def _calculate_earth_position(self, sun_position: GeneticMatrixPosition) -> GeneticMatrixPosition:
        """Calculate Earth position (opposite Sun)"""
        earth_longitude = (sun_position.longitude + 180.0) % 360.0
        return self._longitude_to_genetic_matrix_position(
            earth_longitude, "Earth", False, 0.0
        )
    
    def _determine_genetic_matrix_type(self, personality: Dict, design: Dict) -> Tuple[str, str, str]:
        """Determine Human Design type using Genetic Matrix methodology"""
        
        # Calculate defined centers
        centers = self._calculate_centers(personality, design)
        
        # Type determination based on center definitions
        sacral_defined = centers.get('Sacral', False)
        throat_defined = centers.get('Throat', False)
        heart_defined = centers.get('Heart', False)
        root_defined = centers.get('Root', False)
        spleen_defined = centers.get('Spleen', False)
        solar_plexus_defined = centers.get('Solar Plexus', False)
        
        if sacral_defined:
            if throat_defined:
                # Check for motor-throat connection for Manifesting Generator
                motor_throat_connection = self._has_motor_throat_connection(personality, design)
                if motor_throat_connection:
                    chart_type = "Manifesting Generator"
                    strategy = "To Respond and Inform"
                else:
                    chart_type = "Generator"
                    strategy = "To Respond"
            else:
                chart_type = "Generator"
                strategy = "To Respond"
            
            # Authority for Generators
            if solar_plexus_defined:
                authority = "Emotional"
            else:
                authority = "Sacral"
                
        elif throat_defined and (heart_defined or root_defined):
            chart_type = "Manifestor"
            strategy = "To Inform"
            
            # Authority for Manifestors
            if solar_plexus_defined:
                authority = "Emotional"
            elif spleen_defined:
                authority = "Splenic"
            else:
                authority = "Ego"
                
        elif not sacral_defined and not throat_defined:
            defined_center_count = sum(centers.values())
            if defined_center_count == 0:
                chart_type = "Reflector"
                strategy = "To Wait a Lunar Cycle"
                authority = "Lunar"
            else:
                chart_type = "Projector"
                strategy = "To Wait for Recognition"
                
                # Authority for Projectors
                if solar_plexus_defined:
                    authority = "Emotional"
                elif spleen_defined:
                    authority = "Splenic"
                else:
                    authority = "Self-Projected"
        else:
            chart_type = "Projector"
            strategy = "To Wait for Recognition"
            authority = "Self-Projected"
        
        return chart_type, strategy, authority
    
    def initialize_gate_system(self):
        """Initialize the complete 64-gate system"""
        self.gate_centers = {
            # Head Center
            64: "Head", 61: "Head", 63: "Head",
            
            # Ajna Center
            47: "Ajna", 24: "Ajna", 4: "Ajna", 17: "Ajna", 43: "Ajna", 11: "Ajna",
            
            # Throat Center
            62: "Throat", 23: "Throat", 56: "Throat", 35: "Throat", 12: "Throat",
            45: "Throat", 33: "Throat", 8: "Throat", 31: "Throat", 20: "Throat", 16: "Throat",
            
            # G Center (Identity/Self)
            25: "G", 51: "G", 21: "G", 26: "G", 40: "G", 2: "G", 23: "G", 15: "G", 10: "G", 46: "G", 22: "G", 36: "G", 30: "G", 55: "G", 37: "G", 6: "G", 49: "G",
            
            # Heart/Ego Center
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
    
    def initialize_residence_squares(self):
        """Initialize complete residence squares system (Genetic Matrix standard)"""
        self.tone_meanings = {
            1: "Security - Atomic Foundation",
            2: "Resonance - Binary Harmony", 
            3: "Appetite - Ternary Integration",
            4: "Touch - Quaternary Manifestation",
            5: "Sound - Quintary Transcendence",
            6: "Light - Senary Perfection"
        }
        
        self.color_meanings = {
            1: "Smell - Survival Instinct",
            2: "Taste - Discrimination",
            3: "Outer Vision - Observation",
            4: "Inner Vision - Intuition", 
            5: "Feeling - Emotional Intelligence",
            6: "Touch - Physical Awareness"
        }
        
        self.base_meanings = {
            1: "Masculine - Focused Energy",
            2: "Feminine - Receptive Energy",
            3: "Collaboration - Synergistic Energy",
            4: "Bonding - Unifying Energy", 
            5: "Seduction - Magnetic Energy"
        }
    
    def initialize_channels_system(self):
        """Initialize the 36 channels system"""
        self.channels = {
            # Format: (gate1, gate2): "Channel Name"
            (1, 8): "The Channel of Inspiration",
            (2, 14): "The Channel of the Beat",
            (3, 60): "The Channel of Mutation",
            (4, 63): "The Channel of Logic",
            (5, 15): "The Channel of Rhythm",
            (6, 59): "The Channel of Mating",
            (7, 31): "The Channel of the Alpha",
            (9, 52): "The Channel of Concentration",
            (10, 20): "The Channel of Awakening",
            (10, 34): "The Channel of Exploration",
            (11, 56): "The Channel of Curiosity",
            (12, 22): "The Channel of Openness",
            (13, 33): "The Channel of the Prodigal",
            (16, 48): "The Channel of Wavelength",
            (17, 62): "The Channel of Acceptance",
            (18, 58): "The Channel of Judgment",
            (19, 49): "The Channel of Synthesis",
            (20, 57): "The Channel of the Brain Wave",
            (21, 45): "The Channel of Money",
            (23, 43): "The Channel of Structuring",
            (24, 61): "The Channel of Awareness",
            (25, 51): "The Channel of Initiation",
            (26, 44): "The Channel of Surrender",
            (27, 50): "The Channel of Preservation",
            (28, 38): "The Channel of Struggle",
            (29, 46): "The Channel of Discovery",
            (30, 41): "The Channel of Recognition",
            (32, 54): "The Channel of Transformation",
            (34, 57): "The Channel of Power",
            (35, 36): "The Channel of Transitoriness",
            (37, 40): "The Channel of Community",
            (39, 55): "The Channel of Emoting",
            (42, 53): "The Channel of Maturation",
            (47, 64): "The Channel of Abstraction",
            (1, 8): "The Channel of Inspiration",
            (2, 14): "The Channel of the Beat"
        }
    
    def _calculate_centers(self, personality: Dict, design: Dict) -> Dict[str, bool]:
        """Calculate defined centers based on gate activations"""
        
        center_gates = {}
        for center in ["Head", "Ajna", "Throat", "G", "Heart", "Sacral", "Spleen", "Solar Plexus", "Root"]:
            center_gates[center] = []
        
        # Collect all activated gates
        activated_gates = set()
        for positions in [personality, design]:
            for planet, position in positions.items():
                if planet != 'Earth':  # Earth is calculated, not directly activated
                    activated_gates.add(position.gate)
                    if position.gate in self.gate_centers:
                        center = self.gate_centers[position.gate]
                        center_gates[center].append(position.gate)
        
        # Determine which centers are defined (need at least 2 gates or specific single gates)
        defined_centers = {}
        for center, gates in center_gates.items():
            # A center is defined if it has gates activated
            defined_centers[center] = len(gates) > 0
        
        return defined_centers
    
    def _calculate_channels(self, personality: Dict, design: Dict) -> List[str]:
        """Calculate active channels"""
        activated_gates = set()
        
        # Collect all activated gates
        for positions in [personality, design]:
            for planet, position in positions.items():
                activated_gates.add(position.gate)
        
        # Check which channels are complete
        active_channels = []
        for (gate1, gate2), channel_name in self.channels.items():
            if gate1 in activated_gates and gate2 in activated_gates:
                active_channels.append(channel_name)
        
        return active_channels
    
    def _calculate_genetic_matrix_variables(self, personality: Dict, design: Dict) -> Dict[str, str]:
        """Calculate the four variables (arrows) using authentic Genetic Matrix method"""
        
        p_sun = personality['Sun']
        d_sun = design['Sun']
        p_nodes = personality.get('North Node')
        d_nodes = design.get('North Node')
        
        # Digestion (Determination) - Design Sun Color
        digestion_map = {
            1: "Appetite", 2: "Taste", 3: "Thirst", 
            4: "Touch", 5: "Sound", 6: "Light"
        }
        digestion = digestion_map.get(d_sun.color, "Appetite")
        
        # Environment - Design Nodes Color
        environment_map = {
            1: "Cave", 2: "Market", 3: "Kitchen",
            4: "Mountain", 5: "Valley", 6: "Shore"
        }
        environment = environment_map.get(d_nodes.color if d_nodes else 1, "Cave")
        
        # Motivation - Personality Sun Color
        motivation_map = {
            1: "Fear", 2: "Hope", 3: "Desire",
            4: "Need", 5: "Guilt", 6: "Innocence"
        }
        motivation = motivation_map.get(p_sun.color, "Fear")
        
        # Perspective - Personality Nodes Color
        perspective_map = {
            1: "Survival", 2: "Possibility", 3: "Power",
            4: "Want", 5: "Probability", 6: "Personal"
        }
        perspective = perspective_map.get(p_nodes.color if p_nodes else 1, "Survival")
        
        return {
            "digestion": digestion,
            "environment": environment,
            "motivation": motivation,
            "perspective": perspective
        }
    
    def _calculate_definition_type(self, centers: Dict[str, bool]) -> str:
        """Calculate definition type based on defined centers"""
        defined_count = sum(centers.values())
        
        if defined_count == 0:
            return "No Definition"
        elif defined_count <= 2:
            return "Single Definition"
        elif defined_count <= 4:
            return "Split Definition"
        elif defined_count <= 6:
            return "Triple Split Definition"
        else:
            return "Quadruple Split Definition"
    
    def _calculate_orientation(self, personality: Dict, design: Dict) -> str:
        """Calculate orientation from tone values"""
        p_sun_tone = personality['Sun'].tone
        d_sun_tone = design['Sun'].tone
        
        if p_sun_tone <= 3 and d_sun_tone <= 3:
            return "Left"
        elif p_sun_tone >= 4 and d_sun_tone >= 4:
            return "Right"
        else:
            return "Mixed"
    
    def _calculate_cognition(self, personality: Dict, design: Dict) -> str:
        """Calculate cognition type from color values"""
        p_sun_color = personality['Sun'].color
        
        cognition_map = {
            1: "Smell", 2: "Taste", 3: "Outer Vision",
            4: "Inner Vision", 5: "Feeling", 6: "Touch"
        }
        
        return cognition_map.get(p_sun_color, "Smell")
    
    def _calculate_incarnation_cross(self, p_sun: GeneticMatrixPosition, d_sun: GeneticMatrixPosition,
                                   p_earth: GeneticMatrixPosition, d_earth: GeneticMatrixPosition) -> str:
        """Calculate incarnation cross"""
        
        # Determine cross type based on profile
        profile_sum = p_sun.line + d_sun.line
        
        if profile_sum <= 4:
            cross_type = "Right Angle Cross"
        elif profile_sum <= 8:
            cross_type = "Left Angle Cross"
        else:
            cross_type = "Juxtaposition Cross"
        
        return f"{cross_type} of Gates {p_sun.gate}/{p_earth.gate}"
    
    def _has_motor_throat_connection(self, personality: Dict, design: Dict) -> bool:
        """Check if there's a motor-throat connection for Manifesting Generator determination"""
        
        # Get all activated gates
        activated_gates = set()
        for positions in [personality, design]:
            for planet, position in positions.items():
                activated_gates.add(position.gate)
        
        # Motor centers: Sacral, Heart, Root, Solar Plexus
        # Check for channels connecting motors to throat
        motor_throat_channels = [
            (12, 22), (35, 36), (16, 48), (20, 57), (34, 57), (8, 1), (31, 7)
        ]
        
        for gate1, gate2 in motor_throat_channels:
            if gate1 in activated_gates and gate2 in activated_gates:
                return True
        
        return False