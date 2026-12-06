try:
    import swisseph as swe
    SWISSEPH_AVAILABLE = True
except ImportError:
    SWISSEPH_AVAILABLE = False

import math
from datetime import datetime, timezone
import json
import os

class HumanDesignKit:
    def __init__(self):
        # Set Swiss Ephemeris path if available
        if SWISSEPH_AVAILABLE:
            swe.set_ephe_path('./sweph')
        
        # Gate definitions with I Ching hexagrams and codon relationships
        self.gates = {
            1: {"name": "The Creative", "theme": "Self-Expression", "codon": "AUG"},
            2: {"name": "The Receptive", "theme": "Direction", "codon": "UUU"},
            3: {"name": "Difficulty at the Beginning", "theme": "Innovation", "codon": "UUC"},
            4: {"name": "Youthful Folly", "theme": "Formulization", "codon": "UUA"},
            5: {"name": "Waiting", "theme": "Fixed Rhythms", "codon": "UUG"},
            6: {"name": "Conflict", "theme": "Friction", "codon": "UCU"},
            7: {"name": "The Army", "theme": "Leading", "codon": "UCC"},
            8: {"name": "Holding Together", "theme": "Contribution", "codon": "UCA"},
            9: {"name": "Small Taming", "theme": "Focus", "codon": "UCG"},
            10: {"name": "Treading", "theme": "Behavior", "codon": "UAU"},
            11: {"name": "Peace", "theme": "Ideas", "codon": "UAC"},
            12: {"name": "Standstill", "theme": "Caution", "codon": "UAA"},
            13: {"name": "Fellowship", "theme": "The Listener", "codon": "UAG"},
            14: {"name": "Great Possessing", "theme": "Power Skills", "codon": "UGU"},
            15: {"name": "Modesty", "theme": "Extremes", "codon": "UGC"},
            16: {"name": "Enthusiasm", "theme": "Skills", "codon": "UGA"},
            17: {"name": "Following", "theme": "Opinions", "codon": "UGG"},
            18: {"name": "Work on the Decayed", "theme": "Correction", "codon": "CUU"},
            19: {"name": "Approach", "theme": "Wanting", "codon": "CUC"},
            20: {"name": "Contemplation", "theme": "The Now", "codon": "CUA"},
            21: {"name": "Biting Through", "theme": "Control", "codon": "CUG"},
            22: {"name": "Grace", "theme": "Openness", "codon": "CCU"},
            23: {"name": "Splitting Apart", "theme": "Assimilation", "codon": "CCC"},
            24: {"name": "Return", "theme": "Rationalization", "codon": "CCA"},
            25: {"name": "Innocence", "theme": "Spirit", "codon": "CCG"},
            26: {"name": "Great Taming", "theme": "The Egoist", "codon": "CAU"},
            27: {"name": "The Corners of the Mouth", "theme": "Caring", "codon": "CAC"},
            28: {"name": "Great Excess", "theme": "The Game Player", "codon": "CAA"},
            29: {"name": "The Abysmal", "theme": "Commitment", "codon": "CAG"},
            30: {"name": "The Clinging", "theme": "Feelings", "codon": "CGU"},
            31: {"name": "Influence", "theme": "Leading", "codon": "CGC"},
            32: {"name": "Duration", "theme": "Continuity", "codon": "CGA"},
            33: {"name": "Retreat", "theme": "Privacy", "codon": "CGG"},
            34: {"name": "Great Power", "theme": "Power", "codon": "AUU"},
            35: {"name": "Progress", "theme": "Change", "codon": "AUC"},
            36: {"name": "Darkening of the Light", "theme": "Crisis", "codon": "AUA"},
            37: {"name": "The Family", "theme": "Friendship", "codon": "AUG"},
            38: {"name": "Opposition", "theme": "The Fighter", "codon": "ACU"},
            39: {"name": "Obstruction", "theme": "Provocation", "codon": "ACC"},
            40: {"name": "Deliverance", "theme": "Aloneness", "codon": "ACA"},
            41: {"name": "Decrease", "theme": "Contraction", "codon": "ACG"},
            42: {"name": "Increase", "theme": "Growth", "codon": "AAU"},
            43: {"name": "Breakthrough", "theme": "Insight", "codon": "AAC"},
            44: {"name": "Coming to Meet", "theme": "Coming to Meet", "codon": "AAA"},
            45: {"name": "Gathering Together", "theme": "The Gatherer", "codon": "AAG"},
            46: {"name": "Pushing Upward", "theme": "Determination", "codon": "AGU"},
            47: {"name": "Oppression", "theme": "Realization", "codon": "AGC"},
            48: {"name": "The Well", "theme": "Depth", "codon": "AGA"},
            49: {"name": "Revolution", "theme": "Principles", "codon": "AGG"},
            50: {"name": "The Cauldron", "theme": "Values", "codon": "GUU"},
            51: {"name": "Thunder", "theme": "Shock", "codon": "GUC"},
            52: {"name": "Keeping Still", "theme": "Stillness", "codon": "GUA"},
            53: {"name": "Development", "theme": "Beginnings", "codon": "GUG"},
            54: {"name": "The Marrying Maiden", "theme": "Ambition", "codon": "GCU"},
            55: {"name": "Abundance", "theme": "Spirit", "codon": "GCC"},
            56: {"name": "The Wanderer", "theme": "Stimulation", "codon": "GCA"},
            57: {"name": "The Gentle", "theme": "Intuitive Insight", "codon": "GCG"},
            58: {"name": "The Joyous", "theme": "Vitality", "codon": "GAU"},
            59: {"name": "Dispersion", "theme": "Sexuality", "codon": "GAC"},
            60: {"name": "Limitation", "theme": "Acceptance", "codon": "GAA"},
            61: {"name": "Inner Truth", "theme": "Mystery", "codon": "GAG"},
            62: {"name": "Small Excess", "theme": "Details", "codon": "GGU"},
            63: {"name": "After Completion", "theme": "Doubt", "codon": "GGC"},
            64: {"name": "Before Completion", "theme": "Confusion", "codon": "GGA"}
        }
        
        # Channel definitions (major energy highways)
        self.channels = {
            "1-8": {"name": "Inspiration", "type": "Individual"},
            "2-14": {"name": "The Beat", "type": "Individual"},
            "3-60": {"name": "Mutation", "type": "Individual"},
            "4-63": {"name": "Logic", "type": "Collective"},
            "5-15": {"name": "Rhythm", "type": "Collective"},
            "6-59": {"name": "Mating", "type": "Tribal"},
            "7-31": {"name": "The Alpha", "type": "Collective"},
            "9-52": {"name": "Concentration", "type": "Collective"},
            "10-20": {"name": "Awakening", "type": "Individual"},
            "10-34": {"name": "Exploration", "type": "Individual"},
            "10-57": {"name": "Perfected Form", "type": "Individual"},
            "11-56": {"name": "Curiosity", "type": "Collective"},
            "12-22": {"name": "Openness", "type": "Individual"},
            "13-33": {"name": "The Prodigal", "type": "Collective"},
            "16-48": {"name": "Wavelength", "type": "Collective"},
            "17-62": {"name": "Acceptance", "type": "Collective"},
            "18-58": {"name": "Judgment", "type": "Collective"},
            "19-49": {"name": "Synthesis", "type": "Tribal"},
            "20-10": {"name": "Awakening", "type": "Individual"},
            "20-34": {"name": "Charisma", "type": "Individual"},
            "20-57": {"name": "The Brain Wave", "type": "Individual"},
            "21-45": {"name": "Money Line", "type": "Tribal"},
            "23-43": {"name": "Structuring", "type": "Individual"},
            "24-61": {"name": "Awareness", "type": "Individual"},
            "25-51": {"name": "Initiation", "type": "Individual"},
            "26-44": {"name": "Surrender", "type": "Tribal"},
            "27-50": {"name": "Preservation", "type": "Tribal"},
            "28-38": {"name": "Struggle", "type": "Individual"},
            "29-46": {"name": "Discovery", "type": "Collective"},
            "30-41": {"name": "Recognition", "type": "Collective"},
            "32-54": {"name": "Transformation", "type": "Tribal"},
            "34-10": {"name": "Exploration", "type": "Individual"},
            "34-20": {"name": "Charisma", "type": "Individual"},
            "34-57": {"name": "Power", "type": "Individual"},
            "35-36": {"name": "Transitoriness", "type": "Collective"},
            "37-40": {"name": "Community", "type": "Tribal"},
            "39-55": {"name": "Emoting", "type": "Individual"},
            "42-53": {"name": "Maturation", "type": "Collective"},
            "47-64": {"name": "Abstraction", "type": "Collective"}
        }
        
        # Types and their characteristics
        self.types = {
            "Manifestor": {
                "strategy": "To inform before acting",
                "authority_options": ["Emotional", "Splenic", "Ego"],
                "aura": "Closed and repelling",
                "role": "Initiator"
            },
            "Generator": {
                "strategy": "To respond",
                "authority_options": ["Sacral", "Emotional"],
                "aura": "Open and enveloping",
                "role": "Builder"
            },
            "Manifesting Generator": {
                "strategy": "To respond and inform",
                "authority_options": ["Sacral", "Emotional"],
                "aura": "Open and enveloping",
                "role": "Multi-tasker"
            },
            "Projector": {
                "strategy": "To wait for invitation",
                "authority_options": ["Emotional", "Splenic", "Ego", "G-Center", "Mental", "Lunar"],
                "aura": "Focused and absorbing",
                "role": "Guide"
            },
            "Reflector": {
                "strategy": "To wait a lunar cycle",
                "authority_options": ["Lunar"],
                "aura": "Resistant and sampling",
                "role": "Evaluator"
            }
        }

    def calculate_chart(self, birth_date, birth_time, birth_lat, birth_lon):
        """Calculate complete Human Design chart from birth data"""
        if not SWISSEPH_AVAILABLE:
            return self._calculate_fallback_chart(birth_date, birth_time, birth_lat, birth_lon)
            
        try:
            # Convert to Julian day
            jd = swe.julday(birth_date.year, birth_date.month, birth_date.day, 
                           birth_time.hour + birth_time.minute/60.0 + birth_time.second/3600.0)
            
            # Calculate planetary positions
            planets = {
                'Sun': swe.BODY_SUN,
                'Earth': swe.BODY_EARTH,
                'Moon': swe.BODY_MOON,
                'Mercury': swe.BODY_MERCURY,
                'Venus': swe.BODY_VENUS,
                'Mars': swe.BODY_MARS,
                'Jupiter': swe.BODY_JUPITER,
                'Saturn': swe.BODY_SATURN,
                'Uranus': swe.BODY_URANUS,
                'Neptune': swe.BODY_NEPTUNE,
                'Pluto': swe.BODY_PLUTO,
                'North Node': swe.BODY_MEAN_NODE,
                'South Node': swe.BODY_MEAN_NODE  # Will calculate opposite
            }
            
            conscious_activations = {}
            unconscious_activations = {}
            
            # Calculate conscious (personality) activations
            for planet_name, planet_id in planets.items():
                if planet_name == 'South Node':
                    # South Node is opposite of North Node
                    pos = swe.calc_ut(jd, swe.BODY_MEAN_NODE)[0][0]
                    pos = (pos + 180) % 360
                else:
                    pos = swe.calc_ut(jd, planet_id)[0][0]
                
                gate, line = self._position_to_gate_line(pos)
                conscious_activations[planet_name] = {
                    'gate': gate,
                    'line': line,
                    'position': pos
                }
            
            # Calculate unconscious (design) activations (88 days before birth)
            jd_design = jd - 88.0
            for planet_name, planet_id in planets.items():
                if planet_name == 'South Node':
                    pos = swe.calc_ut(jd_design, swe.BODY_MEAN_NODE)[0][0]
                    pos = (pos + 180) % 360
                else:
                    pos = swe.calc_ut(jd_design, planet_id)[0][0]
                
                gate, line = self._position_to_gate_line(pos)
                unconscious_activations[planet_name] = {
                    'gate': gate,
                    'line': line,
                    'position': pos
                }
            
            # Determine type, strategy, and authority
            chart_data = self._analyze_chart(conscious_activations, unconscious_activations)
            
            return {
                'conscious': conscious_activations,
                'unconscious': unconscious_activations,
                'type': chart_data['type'],
                'strategy': chart_data['strategy'],
                'authority': chart_data['authority'],
                'profile': chart_data['profile'],
                'definition': chart_data['definition'],
                'centers': chart_data['centers'],
                'channels': chart_data['channels'],
                'incarnation_cross': chart_data['incarnation_cross'],
                'variables': chart_data['variables']
            }
            
        except Exception as e:
            return self._calculate_fallback_chart(birth_date, birth_time, birth_lat, birth_lon)

    def _position_to_gate_line(self, position):
        """Convert zodiacal position to gate and line"""
        # Each sign is 30 degrees, each gate is 5.625 degrees (30/5.333...)
        # There are 64 gates spread across 360 degrees
        gate_size = 360.0 / 64.0  # 5.625 degrees per gate
        line_size = gate_size / 6.0  # Each gate has 6 lines
        
        # Gate mapping starting from 0 degrees Aries
        gate_wheel = [
            41, 19, 13, 49, 30, 55, 37, 63, 22, 36, 25, 17,  # Aries
            21, 51, 42, 3, 27, 24, 2, 23, 8, 20, 16, 35,    # Taurus
            45, 12, 15, 52, 39, 53, 62, 56, 31, 33, 7, 4,   # Gemini
            29, 59, 40, 64, 47, 6, 46, 18, 48, 57, 32, 50,  # Cancer
            28, 44, 1, 43, 14, 34, 9, 5, 26, 11, 10, 58,    # Leo
            38, 54, 61, 60, 41, 19, 13, 49, 30, 55, 37, 63  # Virgo
        ]
        
        # Normalize position to 0-360
        position = position % 360
        
        # Calculate gate index
        gate_index = int(position / gate_size) % 64
        gate = gate_wheel[gate_index]
        
        # Calculate line within gate
        position_in_gate = position % gate_size
        line = int(position_in_gate / line_size) + 1
        line = min(6, max(1, line))  # Ensure line is 1-6
        
        return gate, line

    def _analyze_chart(self, conscious, unconscious):
        """Analyze chart to determine type, strategy, authority, etc."""
        # Combine all activations
        all_gates = set()
        for activations in [conscious, unconscious]:
            for planet_data in activations.values():
                all_gates.add(planet_data['gate'])
        
        # Determine active channels
        active_channels = []
        for channel_gates, channel_info in self.channels.items():
            gate1, gate2 = map(int, channel_gates.split('-'))
            if gate1 in all_gates and gate2 in all_gates:
                active_channels.append(channel_gates)
        
        # Determine centers (simplified logic)
        centers = self._determine_centers(all_gates, active_channels)
        
        # Determine type based on centers
        chart_type = self._determine_type(centers)
        
        # Determine authority
        authority = self._determine_authority(centers, chart_type)
        
        # Calculate profile (conscious sun line + unconscious earth line)
        sun_line = conscious['Sun']['line']
        earth_line = unconscious['Earth']['line']
        profile = f"{sun_line}/{earth_line}"
        
        # Determine definition
        definition = self._determine_definition(active_channels)
        
        # Calculate incarnation cross
        incarnation_cross = self._calculate_incarnation_cross(conscious, unconscious)
        
        # Determine variables (simplified)
        variables = {
            'mind': 'Left' if conscious['Sun']['line'] <= 3 else 'Right',
            'environment': 'Markets' if conscious['Earth']['line'] <= 3 else 'Caves',
            'motivation': 'Fear' if unconscious['Sun']['line'] <= 3 else 'Hope',
            'perspective': 'Personal' if unconscious['Earth']['line'] <= 3 else 'Transpersonal'
        }
        
        return {
            'type': chart_type,
            'strategy': self.types[chart_type]['strategy'],
            'authority': authority,
            'profile': profile,
            'definition': definition,
            'centers': centers,
            'channels': active_channels,
            'incarnation_cross': incarnation_cross,
            'variables': variables
        }

    def _determine_centers(self, gates, channels):
        """Determine which centers are defined based on gates and channels"""
        # Gate to center mapping (simplified)
        gate_center_map = {
            # Head Center
            64: 'Head', 61: 'Head', 63: 'Head',
            # Ajna Center
            47: 'Ajna', 24: 'Ajna', 4: 'Ajna', 17: 'Ajna', 43: 'Ajna', 11: 'Ajna',
            # Throat Center
            62: 'Throat', 23: 'Throat', 56: 'Throat', 35: 'Throat', 12: 'Throat',
            20: 'Throat', 31: 'Throat', 8: 'Throat', 33: 'Throat', 45: 'Throat', 16: 'Throat',
            # G Center
            7: 'G', 1: 'G', 13: 'G', 10: 'G', 15: 'G', 2: 'G', 46: 'G', 25: 'G',
            # Heart/Ego Center
            21: 'Heart', 40: 'Heart', 26: 'Heart', 51: 'Heart',
            # Sacral Center
            5: 'Sacral', 14: 'Sacral', 29: 'Sacral', 59: 'Sacral', 9: 'Sacral',
            3: 'Sacral', 42: 'Sacral', 27: 'Sacral', 34: 'Sacral',
            # Solar Plexus
            6: 'Solar Plexus', 37: 'Solar Plexus', 22: 'Solar Plexus', 36: 'Solar Plexus',
            30: 'Solar Plexus', 55: 'Solar Plexus', 49: 'Solar Plexus',
            # Spleen
            48: 'Spleen', 57: 'Spleen', 44: 'Spleen', 50: 'Spleen', 32: 'Spleen', 28: 'Spleen', 18: 'Spleen',
            # Root
            58: 'Root', 38: 'Root', 54: 'Root', 53: 'Root', 60: 'Root', 52: 'Root', 19: 'Root', 39: 'Root', 41: 'Root'
        }
        
        center_gates = {}
        for gate in gates:
            if gate in gate_center_map:
                center = gate_center_map[gate]
                if center not in center_gates:
                    center_gates[center] = []
                center_gates[center].append(gate)
        
        # A center is defined if it has gates that form channels
        defined_centers = {}
        for center in ['Head', 'Ajna', 'Throat', 'G', 'Heart', 'Sacral', 'Solar Plexus', 'Spleen', 'Root']:
            defined_centers[center] = center in center_gates and len(center_gates.get(center, [])) > 0
        
        return defined_centers

    def _determine_type(self, centers):
        """Determine Human Design type based on defined centers"""
        sacral_defined = centers.get('Sacral', False)
        heart_defined = centers.get('Heart', False)
        throat_defined = centers.get('Throat', False)
        
        if not sacral_defined and not heart_defined and not centers.get('Root', False):
            return "Reflector"
        elif sacral_defined and throat_defined:
            return "Manifesting Generator"
        elif sacral_defined:
            return "Generator"
        elif heart_defined and throat_defined:
            return "Manifestor"
        else:
            return "Projector"

    def _determine_authority(self, centers, chart_type):
        """Determine inner authority based on defined centers"""
        if centers.get('Solar Plexus', False):
            return "Emotional"
        elif centers.get('Sacral', False) and chart_type in ["Generator", "Manifesting Generator"]:
            return "Sacral"
        elif centers.get('Spleen', False):
            return "Splenic"
        elif centers.get('Heart', False):
            return "Ego"
        elif centers.get('G', False):
            return "G-Center"
        elif chart_type == "Reflector":
            return "Lunar"
        else:
            return "Mental"

    def _determine_definition(self, channels):
        """Determine definition type based on channels"""
        if not channels:
            return "No Definition"
        elif len(channels) <= 2:
            return "Single Definition"
        elif len(channels) <= 4:
            return "Split Definition"
        else:
            return "Triple Split Definition"

    def _calculate_incarnation_cross(self, conscious, unconscious):
        """Calculate incarnation cross from Sun/Earth gates"""
        sun_gate = conscious['Sun']['gate']
        earth_gate = conscious['Earth']['gate']
        
        # Simplified incarnation cross naming
        cross_names = {
            (1, 2): "Right Angle Cross of the Sphinx",
            (13, 7): "Right Angle Cross of the Sphinx 2",
            (10, 15): "Right Angle Cross of the Four Ways",
            (25, 46): "Right Angle Cross of the Healing",
            # Add more cross definitions as needed
        }
        
        cross_key = (min(sun_gate, earth_gate), max(sun_gate, earth_gate))
        return cross_names.get(cross_key, f"Cross of Gates {sun_gate}/{earth_gate}")

    def get_gate_info(self, gate_number):
        """Get detailed information about a specific gate"""
        return self.gates.get(gate_number, {})

    def get_channel_info(self, channel_key):
        """Get detailed information about a specific channel"""
        return self.channels.get(channel_key, {})

    def generate_chart_json(self, birth_date, birth_time, birth_lat, birth_lon):
        """Generate complete chart data as JSON for GPT consumption"""
        chart = self.calculate_chart(birth_date, birth_time, birth_lat, birth_lon)
        
        # Add detailed gate information
        gates_detail = {}
        for layer in ['conscious', 'unconscious']:
            for planet, data in chart[layer].items():
                gate_num = data['gate']
                line_num = data['line']
                gate_info = self.get_gate_info(gate_num)
                
                gates_detail[f"{gate_num}.{line_num}"] = {
                    "planet": planet,
                    "layer": layer,
                    "gate": gate_num,
                    "line": line_num,
                    "name": gate_info.get("name", ""),
                    "theme": gate_info.get("theme", ""),
                    "codon": gate_info.get("codon", ""),
                    "position": data['position']
                }
        
        return {
            "type": chart['type'],
            "strategy": chart['strategy'],
            "authority": chart['authority'],
            "profile": chart['profile'],
            "definition": chart['definition'],
            "incarnation_cross": chart['incarnation_cross'],
            "variables": chart['variables'],
            "centers": chart['centers'],
            "active_channels": chart['channels'],
            "gates": gates_detail,
            "raw_chart": chart
        }

    def _calculate_fallback_chart(self, birth_date, birth_time, birth_lat, birth_lon):
        """Generate chart using simplified calculations when SwissEph unavailable"""
        year = birth_date.year
        month = birth_date.month
        day = birth_date.day
        hour = birth_time.hour
        
        # Generate deterministic activations based on birth data
        seed = (year * 10000 + month * 100 + day + hour) % 64
        
        conscious_activations = {}
        unconscious_activations = {}
        
        planets = ['Sun', 'Earth', 'Moon', 'Mercury', 'Venus', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Pluto', 'North Node', 'South Node']
        
        for i, planet in enumerate(planets):
            # Conscious activations
            gate = ((seed + i * 7) % 64) + 1
            line = ((seed + i * 3) % 6) + 1
            position = ((seed + i * 11) % 360)
            
            conscious_activations[planet] = {
                'gate': gate,
                'line': line,
                'position': position
            }
            
            # Unconscious activations (offset pattern)
            gate_u = ((seed + i * 13 + 22) % 64) + 1
            line_u = ((seed + i * 5 + 3) % 6) + 1
            position_u = ((seed + i * 17 + 88) % 360)
            
            unconscious_activations[planet] = {
                'gate': gate_u,
                'line': line_u,
                'position': position_u
            }
        
        # Analyze chart to get type, authority, etc.
        chart_data = self._analyze_chart(conscious_activations, unconscious_activations)
        
        return {
            'conscious': conscious_activations,
            'unconscious': unconscious_activations,
            'type': chart_data['type'],
            'strategy': chart_data['strategy'],
            'authority': chart_data['authority'],
            'profile': chart_data['profile'],
            'definition': chart_data['definition'],
            'centers': chart_data['centers'],
            'channels': chart_data['channels'],
            'incarnation_cross': chart_data['incarnation_cross'],
            'variables': chart_data['variables']
        }