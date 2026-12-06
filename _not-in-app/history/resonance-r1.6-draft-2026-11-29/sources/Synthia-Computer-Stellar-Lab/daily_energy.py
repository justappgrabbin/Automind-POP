import requests
import json
from datetime import datetime, timedelta
import os
from typing import Dict, List, Tuple, Optional

class DailyEnergy:
    def __init__(self):
        self.api_key = os.getenv("ASTROLOGY_API_KEY")  # For external astrology data
        
        # Energy themes for each gate
        self.gate_energies = {
            1: {"theme": "Creative Self-Expression", "energy": "Divine inspiration flowing through individual creativity"},
            2: {"theme": "Receptive Knowing", "energy": "Intuitive wisdom and higher guidance"},
            3: {"theme": "Ordering Innovation", "energy": "Breakthrough moments emerging from chaos"},
            4: {"theme": "Mental Formulization", "energy": "Logical answers and mental clarity"},
            5: {"theme": "Natural Rhythm", "energy": "Fixed patterns and consistent timing"},
            6: {"theme": "Emotional Intimacy", "energy": "Friction leading to deeper bonding"},
            7: {"theme": "Leadership Direction", "energy": "Authoritative guidance and democratic leadership"},
            8: {"theme": "Creative Contribution", "energy": "Individual expression serving the collective"},
            9: {"theme": "Focused Energy", "energy": "Concentrated power and detailed attention"},
            10: {"theme": "Self-Empowerment", "energy": "Authentic behavior and self-love"},
            # ... continuing for all 64 gates
        }
        
        # Complete the gate energies dictionary
        self._initialize_complete_gate_energies()
        
        # Planetary energies
        self.planetary_energies = {
            'Sun': 'Life force, identity, consciousness',
            'Earth': 'Grounding, material reality, embodiment',
            'Moon': 'Emotional flow, intuition, receptivity',
            'Mercury': 'Communication, mental processing, quick wit',
            'Venus': 'Values, relationships, aesthetic harmony',
            'Mars': 'Action, will, passionate expression',
            'Jupiter': 'Expansion, wisdom, higher purpose',
            'Saturn': 'Structure, discipline, karmic lessons',
            'Uranus': 'Innovation, revolution, sudden change',
            'Neptune': 'Spirituality, dreams, transcendence',
            'Pluto': 'Transformation, power, deep regeneration',
            'North Node': 'Destiny path, soul direction',
            'South Node': 'Past patterns, karmic gifts'
        }

    def get_daily_cosmic_energy(self, date: Optional[datetime] = None) -> Dict:
        """Get comprehensive daily cosmic energy reading"""
        if date is None:
            date = datetime.now()
        
        # Use simplified calculation without Swiss Ephemeris
        # Calculate approximate positions using basic astronomical formulas
        day_of_year = date.timetuple().tm_yday
        
        # Simple sun position approximation (moves ~1 degree per day)
        sun_position = (day_of_year * 360 / 365) % 360
        earth_position = (sun_position + 180) % 360
        
        # Calculate dominant gates for the day
        sun_gate = self._position_to_gate(sun_position)
        earth_gate = self._position_to_gate(earth_position)
        
        # Get simplified moon phase
        moon_phase = self._calculate_simple_moon_phase(date)
        
        # Generate basic planetary positions
        planetary_positions = self._get_simple_planetary_positions(date)
        
        # Determine daily energy theme
        daily_theme = self._calculate_daily_theme(sun_gate, earth_gate, planetary_positions)
        
        # Get energy breakdown
        energy_breakdown = self._get_energy_breakdown(planetary_positions)
        
        return {
            'date': date.strftime('%Y-%m-%d'),
            'sun_gate': sun_gate,
            'earth_gate': earth_gate,
            'daily_theme': daily_theme,
            'moon_phase': moon_phase,
            'planetary_positions': planetary_positions,
            'energy_breakdown': energy_breakdown,
            'cosmic_weather': self._get_cosmic_weather(planetary_positions),
            'activation_summary': self._get_activation_summary(sun_gate, earth_gate)
        }

    def _get_simple_planetary_positions(self, date: datetime) -> Dict:
        """Generate simplified planetary positions based on date"""
        day_of_year = date.timetuple().tm_yday
        year = date.year
        
        # Simplified orbital periods (in days)
        orbital_periods = {
            'Sun': 365.25,
            'Moon': 29.5,
            'Mercury': 88,
            'Venus': 225,
            'Mars': 687,
            'Jupiter': 4333,
            'Saturn': 10759,
            'Uranus': 30687,
            'Neptune': 60190,
            'Pluto': 90560
        }
        
        positions = {}
        base_year = 2000  # Reference year
        
        for planet, period in orbital_periods.items():
            if planet == 'Sun':
                # Sun position based on day of year
                positions[planet] = (day_of_year * 360 / 365.25) % 360
            elif planet == 'Moon':
                # Moon cycles roughly every 29.5 days
                moon_cycle = ((year - base_year) * 365.25 + day_of_year) / period
                positions[planet] = (moon_cycle * 360) % 360
            else:
                # Other planets based on simplified orbital mechanics
                days_since_epoch = (year - base_year) * 365.25 + day_of_year
                planet_position = (days_since_epoch / period * 360) % 360
                positions[planet] = planet_position
        
        # Earth is opposite the Sun
        positions['Earth'] = (positions['Sun'] + 180) % 360
        
        # Add nodes (simplified)
        positions['North Node'] = (positions['Moon'] + 90) % 360
        positions['South Node'] = (positions['North Node'] + 180) % 360
        
        return positions

    def _position_to_gate(self, position: float) -> int:
        """Convert ecliptic position to I Ching gate"""
        # Each gate covers 5.625 degrees (360/64)
        gate_size = 360 / 64
        gate = int((position / gate_size) + 1)
        
        # Ensure gate is between 1 and 64
        if gate > 64:
            gate = gate - 64
        if gate < 1:
            gate = 1
            
        return gate

    def _calculate_simple_moon_phase(self, date: datetime) -> Dict:
        """Calculate simplified moon phase"""
        # Simple moon phase calculation based on lunar cycle
        # New moon reference: January 6, 2000
        reference_new_moon = datetime(2000, 1, 6)
        days_since_reference = (date - reference_new_moon).days
        
        # Moon cycle is approximately 29.53 days
        lunar_cycle = 29.53
        phase_position = (days_since_reference % lunar_cycle) / lunar_cycle
        phase_angle = phase_position * 360
        
        # Determine phase name
        if phase_angle < 45:
            phase_name = "New Moon"
            phase_description = "New beginnings, intention setting, inner reflection"
        elif phase_angle < 90:
            phase_name = "Waxing Crescent"
            phase_description = "Growth, taking action, building momentum"
        elif phase_angle < 135:
            phase_name = "First Quarter"
            phase_description = "Decision making, overcoming obstacles, commitment"
        elif phase_angle < 180:
            phase_name = "Waxing Gibbous"
            phase_description = "Refinement, adjustment, perseverance"
        elif phase_angle < 225:
            phase_name = "Full Moon"
            phase_description = "Culmination, completion, heightened awareness"
        elif phase_angle < 270:
            phase_name = "Waning Gibbous"
            phase_description = "Gratitude, sharing wisdom, releasing excess"
        elif phase_angle < 315:
            phase_name = "Last Quarter"
            phase_description = "Forgiveness, letting go, clearing space"
        else:
            phase_name = "Waning Crescent"
            phase_description = "Surrender, rest, preparation for renewal"
        
        return {
            'name': phase_name,
            'angle': phase_angle,
            'description': phase_description,
            'illumination': abs(180 - phase_angle) / 180
        }

    def _calculate_daily_theme(self, sun_gate: int, earth_gate: int, positions: Dict) -> Dict:
        """Calculate overarching theme for the day"""
        sun_energy = self.gate_energies.get(sun_gate, {})
        earth_energy = self.gate_energies.get(earth_gate, {})
        
        # Combine sun and earth themes
        primary_theme = sun_energy.get('theme', 'Cosmic Flow')
        grounding_theme = earth_energy.get('theme', 'Earthly Wisdom')
        
        combined_theme = f"{primary_theme} grounded through {grounding_theme}"
        
        return {
            'primary': primary_theme,
            'grounding': grounding_theme,
            'combined': combined_theme,
            'sun_energy': sun_energy.get('energy', 'Divine expression'),
            'earth_energy': earth_energy.get('energy', 'Grounded manifestation')
        }

    def _get_energy_breakdown(self, positions: Dict) -> List[Dict]:
        """Get breakdown of active planetary energies"""
        breakdown = []
        
        for planet, position in positions.items():
            if planet in self.planetary_energies:
                gate = self._position_to_gate(position)
                gate_info = self.gate_energies.get(gate, {})
                
                breakdown.append({
                    'planet': planet,
                    'gate': gate,
                    'position': position,
                    'energy': self.planetary_energies[planet],
                    'gate_theme': gate_info.get('theme', 'Cosmic Influence'),
                    'activation': f"{planet} in Gate {gate}"
                })
        
        return breakdown

    def _get_cosmic_weather(self, positions: Dict) -> Dict:
        """Generate cosmic weather description"""
        # Calculate overall energy intensity
        active_planets = len(positions)
        
        # Determine weather based on planetary clustering
        position_values = list(positions.values())
        position_range = max(position_values) - min(position_values)
        
        if position_range < 90:
            weather = "Concentrated"
            description = "Planetary energies are tightly focused, creating intense concentrated influence"
        elif position_range < 180:
            weather = "Harmonious"
            description = "Balanced planetary distribution creating harmonious energy flow"
        else:
            weather = "Expansive" 
            description = "Planets spread widely, offering diverse energy experiences"
        
        return {
            'condition': weather,
            'description': description,
            'intensity': min(10, active_planets),
            'advice': self._get_weather_advice(weather)
        }

    def _get_weather_advice(self, weather: str) -> str:
        """Get advice based on cosmic weather"""
        advice_map = {
            'Concentrated': "Focus your energy on one primary intention today. Avoid scattering your attention.",
            'Harmonious': "Today supports balanced action across multiple areas. Trust the natural flow.",
            'Expansive': "Embrace variety and exploration today. Sample different experiences and perspectives."
        }
        return advice_map.get(weather, "Stay present and responsive to the cosmic currents.")

    def _get_activation_summary(self, sun_gate: int, earth_gate: int) -> str:
        """Generate human-readable activation summary"""
        sun_theme = self.gate_energies.get(sun_gate, {}).get('theme', 'Cosmic Expression')
        earth_theme = self.gate_energies.get(earth_gate, {}).get('theme', 'Grounded Wisdom')
        
        return f"Today's cosmic activation centers on {sun_theme} (Gate {sun_gate}) expressing through {earth_theme} (Gate {earth_gate}). This creates a pathway for conscious manifestation of higher purpose through practical earthly action."

    def _initialize_complete_gate_energies(self):
        """Initialize complete gate energies dictionary"""
        # Adding more gate energies - this would be the complete 64-gate system
        additional_gates = {
            11: {"theme": "Peaceful Ideas", "energy": "Harmonious concepts and tranquil innovation"},
            12: {"theme": "Standstill Caution", "energy": "Careful timing and strategic patience"},
            13: {"theme": "Fellowship", "energy": "Universal brotherhood and shared purpose"},
            14: {"theme": "Great Possessing", "energy": "Abundance consciousness and material mastery"},
            15: {"theme": "Modesty", "energy": "Humble service and balanced extremes"},
            16: {"theme": "Enthusiasm", "energy": "Joyful expression and inspiring leadership"},
            17: {"theme": "Following Opinion", "energy": "Logical opinions and systematic thinking"},
            18: {"theme": "Correcting Work", "energy": "Perfecting patterns and healing corruption"},
            19: {"theme": "Wanting Approach", "energy": "Sensitive awareness and emotional needs"},
            20: {"theme": "Contemplation", "energy": "Present moment awareness and authentic being"},
            # Continue for all 64 gates...
        }
        
        self.gate_energies.update(additional_gates)

    def get_visual_energy_data(self, date: Optional[datetime] = None) -> Dict:
        """Get data optimized for visual display on dashboard"""
        energy_data = self.get_daily_cosmic_energy(date)
        
        # Extract key visual elements
        sun_gate = energy_data['sun_gate']
        theme = energy_data['daily_theme']
        moon_phase = energy_data['moon_phase']
        weather = energy_data['cosmic_weather']
        
        # Color mapping for visual display
        weather_colors = {
            'Concentrated': '#ff6b6b',
            'Harmonious': '#4ecdc4', 
            'Expansive': '#45b7d1'
        }
        
        phase_icons = {
            'New Moon': '🌑',
            'Waxing Crescent': '🌒',
            'First Quarter': '🌓',
            'Waxing Gibbous': '🌔',
            'Full Moon': '🌕',
            'Waning Gibbous': '🌖',
            'Last Quarter': '🌗',
            'Waning Crescent': '🌘'
        }
        
        return {
            'primary_theme': theme['primary'],
            'combined_theme': theme['combined'],
            'sun_gate': sun_gate,
            'weather_condition': weather['condition'],
            'weather_color': weather_colors.get(weather['condition'], '#f4e590'),
            'weather_description': weather['description'],
            'moon_phase_name': moon_phase['name'],
            'moon_phase_icon': phase_icons.get(moon_phase['name'], '🌙'),
            'moon_description': moon_phase['description'],
            'cosmic_advice': weather['advice'],
            'activation_summary': energy_data['activation_summary']
        }