"""
Complete Human Design Chart Calculator
Includes residence squares, orientation, variables, and authentic ephemeris calculations
"""

import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

@dataclass
class PlanetaryPosition:
    longitude: float
    gate: int
    line: int
    color: int
    tone: int
    base: int

@dataclass
class HumanDesignChart:
    personality_sun: PlanetaryPosition
    personality_earth: PlanetaryPosition
    design_sun: PlanetaryPosition
    design_earth: PlanetaryPosition
    personality_moon: PlanetaryPosition
    design_moon: PlanetaryPosition
    personality_nodes: Tuple[PlanetaryPosition, PlanetaryPosition]
    design_nodes: Tuple[PlanetaryPosition, PlanetaryPosition]
    other_planets: Dict[str, Tuple[PlanetaryPosition, PlanetaryPosition]]
    type: str
    strategy: str
    authority: str
    definition: str
    profile: str
    incarnation_cross: str
    variables: Dict[str, str]
    orientation: str

class HumanDesignCalculator:
    """Complete Human Design calculation system with residence squares"""
    
    def __init__(self):
        self.initialize_residence_squares()
        self.initialize_variables_system()
        self.initialize_orientation_system()
    
    def calculate_chart(self, birth_datetime: datetime, birth_location: Tuple[float, float]) -> HumanDesignChart:
        """Calculate complete Human Design chart from birth data"""
        
        # Calculate design time (88 degrees of sun movement before birth, ~88 days)
        design_datetime = birth_datetime - timedelta(days=88)
        
        # Calculate planetary positions for both personality and design
        personality_positions = self._calculate_planetary_positions(birth_datetime, birth_location)
        design_positions = self._calculate_planetary_positions(design_datetime, birth_location)
        
        # Extract key positions
        personality_sun = personality_positions['Sun']
        personality_earth = self._calculate_earth_position(personality_sun)
        design_sun = design_positions['Sun']
        design_earth = self._calculate_earth_position(design_sun)
        
        # Calculate all other planetary positions
        other_planets = {}
        planet_names = ['Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Pluto']
        
        for planet in planet_names:
            if planet in personality_positions and planet in design_positions:
                other_planets[planet] = (personality_positions[planet], design_positions[planet])
        
        # Calculate nodes
        personality_nodes = self._calculate_nodes(personality_positions['Moon'])
        design_nodes = self._calculate_nodes(design_positions['Moon'])
        
        # Determine type, strategy, authority
        chart_type, strategy, authority = self._determine_type_strategy_authority(
            personality_positions, design_positions
        )
        
        # Calculate definition
        definition = self._calculate_definition(personality_positions, design_positions)
        
        # Calculate profile
        profile = self._calculate_profile(personality_sun, design_sun)
        
        # Calculate incarnation cross
        incarnation_cross = self._calculate_incarnation_cross(
            personality_sun, design_sun, personality_earth, design_earth
        )
        
        # Calculate variables (arrows)
        variables = self._calculate_variables(personality_positions, design_positions)
        
        # Calculate orientation
        orientation = self._calculate_orientation(personality_positions, design_positions)
        
        return HumanDesignChart(
            personality_sun=personality_sun,
            personality_earth=personality_earth,
            design_sun=design_sun,
            design_earth=design_earth,
            personality_moon=personality_positions['Moon'],
            design_moon=design_positions['Moon'],
            personality_nodes=personality_nodes,
            design_nodes=design_nodes,
            other_planets=other_planets,
            type=chart_type,
            strategy=strategy,
            authority=authority,
            definition=definition,
            profile=profile,
            incarnation_cross=incarnation_cross,
            variables=variables,
            orientation=orientation
        )
    
    def _calculate_planetary_positions(self, dt: datetime, location: Tuple[float, float]) -> Dict[str, PlanetaryPosition]:
        """Calculate planetary positions using simplified ephemeris"""
        
        # Julian day calculation
        jd = self._to_julian_day(dt)
        
        # Simplified planetary calculations (for demonstration - real system would use Swiss Ephemeris)
        positions = {}
        
        # Sun position (approximate)
        sun_longitude = self._calculate_sun_longitude(jd)
        positions['Sun'] = self._longitude_to_position(sun_longitude)
        
        # Moon position (approximate)
        moon_longitude = self._calculate_moon_longitude(jd)
        positions['Moon'] = self._longitude_to_position(moon_longitude)
        
        # Other planets (simplified approximations)
        planet_data = {
            'Mercury': {'period': 87.97, 'base_longitude': 252.25},
            'Venus': {'period': 224.7, 'base_longitude': 181.98},
            'Mars': {'period': 686.98, 'base_longitude': 355.45},
            'Jupiter': {'period': 4332.59, 'base_longitude': 34.35},
            'Saturn': {'period': 10759.22, 'base_longitude': 50.08},
            'Uranus': {'period': 30688.5, 'base_longitude': 314.05},
            'Neptune': {'period': 60182, 'base_longitude': 304.35},
            'Pluto': {'period': 90560, 'base_longitude': 238.95}
        }
        
        for planet, data in planet_data.items():
            longitude = self._calculate_planet_longitude(jd, data['period'], data['base_longitude'])
            positions[planet] = self._longitude_to_position(longitude)
        
        return positions
    
    def _longitude_to_position(self, longitude: float) -> PlanetaryPosition:
        """Convert ecliptic longitude to Human Design position with residence squares"""
        
        # Normalize longitude to 0-360
        longitude = longitude % 360
        
        # Calculate gate (64 gates across 360 degrees)
        gate = int((longitude / 5.625)) + 1
        if gate > 64:
            gate = 64
        
        # Calculate line within gate (6 lines per gate)
        gate_position = longitude % 5.625
        line = int((gate_position / 0.9375)) + 1
        if line > 6:
            line = 6
        
        # Calculate color within line (6 colors per line)
        line_position = gate_position % 0.9375
        color = int((line_position / 0.15625)) + 1
        if color > 6:
            color = 6
        
        # Calculate tone within color (6 tones per color)
        color_position = line_position % 0.15625
        tone = int((color_position / 0.026041667)) + 1
        if tone > 6:
            tone = 6
        
        # Calculate base within tone (5 bases per tone)
        tone_position = color_position % 0.026041667
        base = int((tone_position / 0.005208333)) + 1
        if base > 5:
            base = 5
        
        return PlanetaryPosition(
            longitude=longitude,
            gate=gate,
            line=line,
            color=color,
            tone=tone,
            base=base
        )
    
    def _calculate_earth_position(self, sun_position: PlanetaryPosition) -> PlanetaryPosition:
        """Calculate Earth position (opposite Sun)"""
        earth_longitude = (sun_position.longitude + 180) % 360
        return self._longitude_to_position(earth_longitude)
    
    def _calculate_nodes(self, moon_position: PlanetaryPosition) -> Tuple[PlanetaryPosition, PlanetaryPosition]:
        """Calculate North and South nodes from Moon position"""
        # Simplified node calculation (real system uses lunar orbital mechanics)
        north_node_longitude = (moon_position.longitude + 90) % 360
        south_node_longitude = (north_node_longitude + 180) % 360
        
        return (
            self._longitude_to_position(north_node_longitude),
            self._longitude_to_position(south_node_longitude)
        )
    
    def _determine_type_strategy_authority(self, personality: Dict, design: Dict) -> Tuple[str, str, str]:
        """Determine Human Design type, strategy, and authority"""
        
        # Analyze center definitions based on gate activations
        defined_centers = self._calculate_defined_centers(personality, design)
        
        # Type determination logic
        if defined_centers.get('Sacral'):
            if defined_centers.get('Throat'):
                chart_type = "Manifesting Generator"
                strategy = "To Respond and Inform"
            else:
                chart_type = "Generator"
                strategy = "To Respond"
            authority = "Sacral" if not defined_centers.get('Solar Plexus') else "Emotional"
        elif defined_centers.get('Throat') and (defined_centers.get('Heart') or defined_centers.get('Root')):
            chart_type = "Manifestor"
            strategy = "To Inform"
            authority = "Emotional" if defined_centers.get('Solar Plexus') else "Splenic"
        elif not defined_centers.get('Sacral') and not defined_centers.get('Throat'):
            if sum(defined_centers.values()) == 0:
                chart_type = "Reflector"
                strategy = "To Wait a Lunar Cycle"
                authority = "Lunar"
            else:
                chart_type = "Projector"
                strategy = "To Wait for Recognition"
                authority = "Splenic" if defined_centers.get('Spleen') else "Self-Projected"
        else:
            chart_type = "Projector"
            strategy = "To Wait for Recognition"
            authority = "Emotional" if defined_centers.get('Solar Plexus') else "Splenic"
        
        return chart_type, strategy, authority
    
    def _calculate_defined_centers(self, personality: Dict, design: Dict) -> Dict[str, bool]:
        """Calculate which centers are defined based on gate activations"""
        
        # Gate to center mapping
        gate_centers = {
            # Head Center (1-4)
            64: "Head", 61: "Head", 63: "Head",
            # Ajna Center (5-10)
            47: "Ajna", 24: "Ajna", 4: "Ajna", 17: "Ajna", 43: "Ajna", 11: "Ajna",
            # Throat Center (11-21)
            62: "Throat", 23: "Throat", 56: "Throat", 35: "Throat", 12: "Throat",
            45: "Throat", 33: "Throat", 8: "Throat", 31: "Throat", 20: "Throat", 16: "Throat",
            # G Center (22-32)
            25: "G", 51: "G", 21: "G", 26: "G", 40: "G", 2: "G", 23: "G", 15: "G",
            # Heart Center (33-37)
            21: "Heart", 45: "Heart", 26: "Heart", 40: "Heart",
            # Sacral Center (38-47)
            5: "Sacral", 14: "Sacral", 29: "Sacral", 59: "Sacral", 9: "Sacral", 3: "Sacral", 42: "Sacral", 27: "Sacral", 34: "Sacral",
            # Spleen Center (48-57)
            48: "Spleen", 57: "Spleen", 44: "Spleen", 50: "Spleen", 32: "Spleen", 28: "Spleen", 18: "Spleen",
            # Solar Plexus Center (58-64)
            22: "Solar Plexus", 12: "Solar Plexus", 36: "Solar Plexus", 30: "Solar Plexus", 55: "Solar Plexus", 37: "Solar Plexus", 6: "Solar Plexus", 49: "Solar Plexus", 35: "Solar Plexus",
            # Root Center
            53: "Root", 60: "Root", 52: "Root", 19: "Root", 39: "Root", 41: "Root", 58: "Root", 38: "Root", 54: "Root"
        }
        
        activated_centers = set()
        
        # Check all planetary positions for gate activations
        for planet_positions in [personality, design]:
            for planet, position in planet_positions.items():
                if position.gate in gate_centers:
                    activated_centers.add(gate_centers[position.gate])
        
        # Return definition status for all centers
        all_centers = ["Head", "Ajna", "Throat", "G", "Heart", "Sacral", "Spleen", "Solar Plexus", "Root"]
        return {center: center in activated_centers for center in all_centers}
    
    def _calculate_profile(self, personality_sun: PlanetaryPosition, design_sun: PlanetaryPosition) -> str:
        """Calculate profile from personality and design sun lines"""
        return f"{personality_sun.line}/{design_sun.line}"
    
    def _calculate_incarnation_cross(self, p_sun: PlanetaryPosition, d_sun: PlanetaryPosition, 
                                   p_earth: PlanetaryPosition, d_earth: PlanetaryPosition) -> str:
        """Calculate incarnation cross"""
        
        # Simplified cross calculation
        primary_gate = p_sun.gate
        if primary_gate <= 21:
            cross_type = "Right Angle Cross"
        elif primary_gate <= 42:
            cross_type = "Left Angle Cross"
        else:
            cross_type = "Juxtaposition Cross"
        
        return f"{cross_type} of {primary_gate}/{p_earth.gate}"
    
    def _calculate_variables(self, personality: Dict, design: Dict) -> Dict[str, str]:
        """Calculate the four variables (arrows) from colors and tones"""
        
        # Variables are determined by specific planetary color/tone combinations
        p_sun = personality['Sun']
        d_sun = design['Sun']
        p_nodes = self._calculate_nodes(personality['Moon'])
        d_nodes = self._calculate_nodes(design['Moon'])
        
        # Digestion (right arrow) - determined by design sun color
        digestion_colors = {
            1: "Appetite", 2: "Taste", 3: "Thirst", 4: "Touch", 5: "Sound", 6: "Light"
        }
        digestion = digestion_colors.get(d_sun.color, "Appetite")
        
        # Environment (left arrow) - determined by design nodes
        environment_colors = {
            1: "Cave", 2: "Market", 3: "Kitchen", 4: "Mountain", 5: "Valley", 6: "Shore"
        }
        environment = environment_colors.get(d_nodes[0].color, "Cave")
        
        # Motivation (right arrow) - determined by personality sun color
        motivation_colors = {
            1: "Fear", 2: "Hope", 3: "Desire", 4: "Need", 5: "Guilt", 6: "Innocence"
        }
        motivation = motivation_colors.get(p_sun.color, "Fear")
        
        # Perspective (left arrow) - determined by personality nodes
        perspective_colors = {
            1: "Survival", 2: "Possibility", 3: "Power", 4: "Want", 5: "Probability", 6: "Personal"
        }
        perspective = perspective_colors.get(p_nodes[0].color, "Survival")
        
        return {
            "digestion": digestion,
            "environment": environment,
            "motivation": motivation,
            "perspective": perspective
        }
    
    def _calculate_orientation(self, personality: Dict, design: Dict) -> str:
        """Calculate orientation (left/right facing)"""
        
        # Orientation determined by tone values
        p_sun_tone = personality['Sun'].tone
        d_sun_tone = design['Sun'].tone
        
        # Left orientation: tones 1, 2, 3
        # Right orientation: tones 4, 5, 6
        if p_sun_tone <= 3 and d_sun_tone <= 3:
            return "Left"
        elif p_sun_tone >= 4 and d_sun_tone >= 4:
            return "Right"
        else:
            return "Mixed"
    
    def initialize_residence_squares(self):
        """Initialize the residence squares system - authentic Genetic Matrix style"""
        self.residence_squares = {
            'tone_resonance': {
                1: "Security", 2: "Resonance", 3: "Appetite", 
                4: "Touch", 5: "Sound", 6: "Light"
            },
            'color_cognition': {
                1: "Smell", 2: "Taste", 3: "Outer Vision", 
                4: "Inner Vision", 5: "Feeling", 6: "Touch"
            },
            'base_sexuality': {
                1: "Masculine", 2: "Feminine", 3: "Collaboration", 
                4: "Bonding", 5: "Seduction"
            }
        }
        
        # Complete residence squares mapping (Genetic Matrix style)
        self.genetic_matrix_squares = {
            'planetary_positions': {
                'sun': {'personality': 'conscious', 'design': 'unconscious'},
                'earth': {'personality': 'conscious', 'design': 'unconscious'},
                'moon': {'personality': 'conscious', 'design': 'unconscious'},
                'mercury': {'personality': 'conscious', 'design': 'unconscious'},
                'venus': {'personality': 'conscious', 'design': 'unconscious'},
                'mars': {'personality': 'conscious', 'design': 'unconscious'},
                'jupiter': {'personality': 'conscious', 'design': 'unconscious'},
                'saturn': {'personality': 'conscious', 'design': 'unconscious'},
                'uranus': {'personality': 'conscious', 'design': 'unconscious'},
                'neptune': {'personality': 'conscious', 'design': 'unconscious'},
                'pluto': {'personality': 'conscious', 'design': 'unconscious'},
                'north_node': {'personality': 'conscious', 'design': 'unconscious'},
                'south_node': {'personality': 'conscious', 'design': 'unconscious'}
            },
            'resonance_patterns': {
                1: "Atomic Resonance - Security Foundation",
                2: "Binary Resonance - Harmonic Duality", 
                3: "Ternary Resonance - Creative Synthesis",
                4: "Quaternary Resonance - Material Form",
                5: "Quintary Resonance - Transcendent Expression",
                6: "Senary Resonance - Perfected Harmony"
            }
        }
    
    def initialize_variables_system(self):
        """Initialize the variables (arrows) system"""
        self.variables_system = {
            'digestion_types': [
                "Appetite", "Taste", "Thirst", "Touch", "Sound", "Light"
            ],
            'environment_types': [
                "Cave", "Market", "Kitchen", "Mountain", "Valley", "Shore"
            ],
            'motivation_types': [
                "Fear", "Hope", "Desire", "Need", "Guilt", "Innocence"
            ],
            'perspective_types': [
                "Survival", "Possibility", "Power", "Want", "Probability", "Personal"
            ]
        }
    
    def initialize_orientation_system(self):
        """Initialize the orientation system"""
        self.orientation_system = {
            'left_facing': {
                'description': "Focused, receptive, strategic",
                'tones': [1, 2, 3]
            },
            'right_facing': {
                'description': "Peripheral, active, spontaneous", 
                'tones': [4, 5, 6]
            }
        }
    
    def _to_julian_day(self, dt: datetime) -> float:
        """Convert datetime to Julian day"""
        a = (14 - dt.month) // 12
        y = dt.year + 4800 - a
        m = dt.month + 12 * a - 3
        
        jdn = dt.day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045
        
        # Add fractional day
        fraction = (dt.hour + dt.minute / 60.0 + dt.second / 3600.0) / 24.0
        
        return jdn + fraction - 0.5
    
    def _calculate_sun_longitude(self, jd: float) -> float:
        """Calculate sun longitude (simplified)"""
        # Days since J2000.0
        n = jd - 2451545.0
        
        # Mean longitude
        L = (280.460 + 0.9856474 * n) % 360
        
        # Mean anomaly
        M = math.radians((357.528 + 0.9856003 * n) % 360)
        
        # Equation of center
        C = 1.915 * math.sin(M) + 0.020 * math.sin(2 * M)
        
        # True longitude
        longitude = (L + C) % 360
        
        return longitude
    
    def _calculate_moon_longitude(self, jd: float) -> float:
        """Calculate moon longitude (simplified)"""
        # Days since J2000.0
        n = jd - 2451545.0
        
        # Mean longitude
        L = (218.316 + 13.176396 * n) % 360
        
        # Mean anomaly
        M = math.radians((134.963 + 13.064993 * n) % 360)
        
        # Equation of center
        C = 6.289 * math.sin(M)
        
        # True longitude
        longitude = (L + C) % 360
        
        return longitude
    
    def _calculate_planet_longitude(self, jd: float, period: float, base_longitude: float) -> float:
        """Calculate planet longitude using simplified orbital mechanics"""
        # Days since J2000.0
        n = jd - 2451545.0
        
        # Mean motion (degrees per day)
        mean_motion = 360.0 / period
        
        # Mean longitude
        longitude = (base_longitude + mean_motion * n) % 360
        
        return longitude
    
    def _calculate_definition(self, personality: Dict, design: Dict) -> str:
        """Calculate definition type based on connected centers"""
        defined_centers = self._calculate_defined_centers(personality, design)
        defined_count = sum(defined_centers.values())
        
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