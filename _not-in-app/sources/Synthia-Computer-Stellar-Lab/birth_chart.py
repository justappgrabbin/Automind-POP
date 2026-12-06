import os
import json
import requests
from datetime import datetime, time
from data_manager import DataManager
from hdkit import HumanDesignKit
from authentic_hd_calculator import AuthenticHDCalculator

class BirthChart:
    def __init__(self):
        self.data_manager = DataManager()
        self.hdkit = HumanDesignKit()
        self.authentic_hd = AuthenticHDCalculator()
        self.astro_api_key = os.getenv("ASTRO_API_KEY", "")
        
        # Astrological sign mappings
        self.zodiac_signs = [
            "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
            "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"
        ]
        
        # Human Design types
        self.hd_types = ["Manifestor", "Generator", "Manifesting Generator", "Projector", "Reflector"]
        self.hd_authorities = ["Emotional", "Sacral", "Splenic", "Self-Projected", "Mental", "Lunar", "Ego"]
        self.hd_strategies = {
            "Manifestor": "To Inform",
            "Generator": "To Respond", 
            "Manifesting Generator": "To Respond",
            "Projector": "To Wait for Invitation",
            "Reflector": "To Wait a Lunar Cycle"
        }
    
    def get_astrological_data(self, birth_info):
        """Get astrological chart data"""
        try:
            if not birth_info or not birth_info.get('date'):
                return None
            
            # Try external API first
            if self.astro_api_key:
                api_data = self.fetch_from_astro_api(birth_info)
                if api_data:
                    return api_data
            
            # Fallback to basic calculation
            return self.calculate_basic_astrology(birth_info)
            
        except Exception as e:
            print(f"Astrology calculation error: {e}")
            return self.calculate_basic_astrology(birth_info)
    
    def fetch_from_astro_api(self, birth_info):
        """Fetch data from external astrology API"""
        try:
            # Example API call structure - adapt to actual astrology service
            api_url = "https://api.astrology-service.com/chart"  # Replace with actual API
            
            payload = {
                'date': birth_info['date'],
                'time': birth_info.get('time', '12:00:00'),
                'city': birth_info.get('city', ''),
                'country': birth_info.get('country', ''),
                'api_key': self.astro_api_key
            }
            
            response = requests.post(api_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'sun_sign': data.get('sun_sign'),
                    'moon_sign': data.get('moon_sign'),
                    'rising_sign': data.get('rising_sign'),
                    'aspects': data.get('aspects', []),
                    'houses': data.get('houses', {}),
                    'planets': data.get('planets', {})
                }
            
        except Exception as e:
            print(f"API fetch error: {e}")
            
        return None
    
    def calculate_basic_astrology(self, birth_info):
        """Basic astrological calculations as fallback"""
        try:
            birth_date = datetime.fromisoformat(birth_info['date'])
            
            # Simple sun sign calculation based on date
            month = birth_date.month
            day = birth_date.day
            
            sun_sign = self.get_sun_sign(month, day)
            
            # Generate basic moon and rising (simplified)
            # In real implementation, this would require complex calculations
            day_hash = hash(f"{birth_date.year}-{birth_date.month}-{birth_date.day}")
            moon_sign = self.zodiac_signs[day_hash % 12]
            
            time_hash = hash(birth_info.get('time', '12:00'))
            rising_sign = self.zodiac_signs[time_hash % 12]
            
            return {
                'sun_sign': sun_sign,
                'moon_sign': moon_sign,
                'rising_sign': rising_sign,
                'aspects': self.generate_basic_aspects(sun_sign, moon_sign, rising_sign),
                'houses': {},
                'planets': {},
                'calculation_type': 'basic'
            }
            
        except Exception as e:
            return {
                'sun_sign': 'Unknown',
                'moon_sign': 'Unknown', 
                'rising_sign': 'Unknown',
                'aspects': [],
                'error': str(e)
            }
    
    def get_sun_sign(self, month, day):
        """Calculate sun sign from birth date"""
        if (month == 3 and day >= 21) or (month == 4 and day <= 19):
            return "Aries"
        elif (month == 4 and day >= 20) or (month == 5 and day <= 20):
            return "Taurus"
        elif (month == 5 and day >= 21) or (month == 6 and day <= 20):
            return "Gemini"
        elif (month == 6 and day >= 21) or (month == 7 and day <= 22):
            return "Cancer"
        elif (month == 7 and day >= 23) or (month == 8 and day <= 22):
            return "Leo"
        elif (month == 8 and day >= 23) or (month == 9 and day <= 22):
            return "Virgo"
        elif (month == 9 and day >= 23) or (month == 10 and day <= 22):
            return "Libra"
        elif (month == 10 and day >= 23) or (month == 11 and day <= 21):
            return "Scorpio"
        elif (month == 11 and day >= 22) or (month == 12 and day <= 21):
            return "Sagittarius"
        elif (month == 12 and day >= 22) or (month == 1 and day <= 19):
            return "Capricorn"
        elif (month == 1 and day >= 20) or (month == 2 and day <= 18):
            return "Aquarius"
        else:
            return "Pisces"
    
    def generate_basic_aspects(self, sun_sign, moon_sign, rising_sign):
        """Generate basic astrological aspects"""
        aspects = []
        
        # Simple aspect generation based on signs
        if sun_sign == moon_sign:
            aspects.append(f"Sun conjunct Moon in {sun_sign}")
        
        if sun_sign == rising_sign:
            aspects.append(f"Sun conjunct Ascendant in {sun_sign}")
        
        if moon_sign == rising_sign:
            aspects.append(f"Moon conjunct Ascendant in {moon_sign}")
        
        # Add some general aspects
        aspects.extend([
            f"Sun in {sun_sign} brings core identity focus",
            f"Moon in {moon_sign} influences emotional nature",
            f"Rising sign {rising_sign} shapes outer personality"
        ])
        
        return aspects
    
    def _convert_authentic_chart_to_platform_format(self, authentic_chart):
        """Convert authentic chart to consciousness platform format"""
        try:
            # Extract key chart information
            chart_dict = authentic_chart.to_dict()
            
            # Build gates list with residence squares data
            gates = []
            for activation in chart_dict['personality_activations'] + chart_dict['design_activations']:
                gates.append({
                    'gate': activation['gate'],
                    'line': activation['line'],
                    'color': activation['color'],
                    'tone': activation['tone'],
                    'base': activation['base'],
                    'planet': activation['planet'],
                    'is_personality': activation['is_personality'],
                    'center': activation['center'],
                    'longitude': activation['longitude'],
                    'tone_meaning': activation['tone_meaning'],
                    'color_meaning': activation['color_meaning'],
                    'base_meaning': activation['base_meaning']
                })
            
            # Build centers dictionary
            centers = {}
            for center in chart_dict['defined_centers']:
                centers[center] = True
            for center in chart_dict['undefined_centers']:
                centers[center] = False
            
            return {
                'type': chart_dict['type'],
                'strategy': chart_dict['strategy'],
                'authority': chart_dict['authority'],
                'profile': chart_dict['profile'],
                'incarnation_cross': chart_dict['incarnation_cross'],
                'definition': chart_dict['definition'],
                'gates': gates,
                'centers': centers,
                'channels': chart_dict['channels'],
                'variables': chart_dict['variables'],
                'orientation': chart_dict['orientation'],
                'cognition': chart_dict['cognition'],
                'birth_data': chart_dict['birth_data'],
                'calculation_type': 'authentic_swiss_ephemeris',
                'residence_squares': True,
                'genetic_matrix_compatible': True
            }
            
        except Exception as e:
            print(f"Chart conversion error: {e}")
            return None
    
    def get_human_design_data(self, birth_info):
        """Get Human Design chart data using authentic Swiss Ephemeris calculations"""
        try:
            if not birth_info or not birth_info.get('date'):
                return None
            
            # Parse birth information
            birth_date = datetime.strptime(birth_info['date'], '%Y-%m-%d')
            birth_time_str = birth_info.get('time', '12:00:00')
            birth_time = datetime.strptime(birth_time_str, '%H:%M:%S').time()
            birth_datetime = datetime.combine(birth_date, birth_time)
            
            # Get coordinates for birth location
            lat, lon = self._get_coordinates(birth_info.get('city', ''), birth_info.get('country', ''))
            
            # Calculate authentic Human Design chart using Swiss Ephemeris
            authentic_chart = self.authentic_hd.calculate_complete_chart(
                birth_datetime=birth_datetime,
                birth_location=(lat, lon),
                birth_city=f"{birth_info.get('city', '')}, {birth_info.get('country', '')}"
            )
            
            # Convert to format expected by consciousness platform
            return self._convert_authentic_chart_to_platform_format(authentic_chart)
            
        except Exception as e:
            print(f"Authentic HD calculation error: {e}")
            # Only fallback if authentic calculation fails
            return self.calculate_basic_human_design(birth_info)
    
    def fetch_from_hd_api(self, birth_info):
        """Fetch Human Design data from external API"""
        try:
            # Example API structure - replace with actual HD service
            api_url = "https://api.humandesign-service.com/chart"
            
            payload = {
                'date': birth_info['date'],
                'time': birth_info.get('time', '12:00:00'),
                'city': birth_info.get('city', ''),
                'country': birth_info.get('country', ''),
                'api_key': self.astro_api_key
            }
            
            response = requests.post(api_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                return response.json()
                
        except Exception as e:
            print(f"HD API fetch error: {e}")
            
        return None
    
    def calculate_basic_human_design(self, birth_info):
        """Basic Human Design calculation as fallback"""
        try:
            birth_date = datetime.fromisoformat(birth_info['date'])
            
            # Generate deterministic but pseudo-random HD data based on birth info
            date_hash = hash(f"{birth_date.year}-{birth_date.month}-{birth_date.day}")
            time_hash = hash(birth_info.get('time', '12:00'))
            location_hash = hash(f"{birth_info.get('city', '')}-{birth_info.get('country', '')}")
            
            combined_hash = date_hash + time_hash + location_hash
            
            # Determine type
            hd_type = self.hd_types[abs(combined_hash) % len(self.hd_types)]
            
            # Determine authority
            authority = self.hd_authorities[abs(combined_hash >> 8) % len(self.hd_authorities)]
            
            # Get strategy
            strategy = self.hd_strategies.get(hd_type, "To Wait")
            
            # Generate profile
            profile_first = (abs(combined_hash >> 16) % 6) + 1
            profile_second = (abs(combined_hash >> 24) % 6) + 1
            profile = f"{profile_first}/{profile_second}"
            
            # Generate centers (9 centers, each can be defined or undefined)
            centers = {}
            center_names = ["Head", "Ajna", "Throat", "G Center", "Heart/Ego", "Sacral", "Solar Plexus", "Spleen", "Root"]
            
            for i, center in enumerate(center_names):
                is_defined = (abs(combined_hash >> (i * 4)) % 2) == 1
                centers[center] = "defined" if is_defined else "undefined"
            
            return {
                'type': hd_type,
                'strategy': strategy,
                'authority': authority,
                'profile': profile,
                'centers': centers,
                'calculation_type': 'basic'
            }
            
        except Exception as e:
            return {
                'type': 'Unknown',
                'strategy': 'Unknown',
                'authority': 'Unknown',
                'profile': 'Unknown',
                'centers': {},
                'error': str(e)
            }
    
    def get_consciousness_blueprint(self, username):
        """Generate consciousness blueprint from birth chart data"""
        try:
            user_data = self.data_manager.get_user_data(username)
            birth_info = user_data.get('birth_info', {})
            
            if not birth_info:
                return {'error': 'Birth information not available'}
            
            astro_data = self.get_astrological_data(birth_info)
            hd_data = self.get_human_design_data(birth_info)
            
            blueprint = {
                'astrological_essence': {
                    'core_identity': astro_data.get('sun_sign') if astro_data else 'Unknown',
                    'emotional_nature': astro_data.get('moon_sign') if astro_data else 'Unknown',
                    'outer_expression': astro_data.get('rising_sign') if astro_data else 'Unknown'
                },
                'energetic_design': {
                    'energy_type': hd_data.get('type') if hd_data else 'Unknown',
                    'decision_making': hd_data.get('authority') if hd_data else 'Unknown',
                    'life_strategy': hd_data.get('strategy') if hd_data else 'Unknown',
                    'life_theme': hd_data.get('profile') if hd_data else 'Unknown'
                },
                'consciousness_activation': self.generate_activation_guidance(astro_data, hd_data)
            }
            
            return blueprint
            
        except Exception as e:
            return {'error': f'Blueprint generation failed: {str(e)}'}
    
    def generate_activation_guidance(self, astro_data, hd_data):
        """Generate personalized consciousness activation guidance"""
        guidance = []
        
        if astro_data:
            sun_sign = astro_data.get('sun_sign')
            if sun_sign:
                guidance.append(f"Activate your {sun_sign} solar essence through authentic self-expression")
        
        if hd_data:
            hd_type = hd_data.get('type')
            strategy = hd_data.get('strategy')
            if hd_type and strategy:
                guidance.append(f"As a {hd_type}, follow your strategy: {strategy}")
        
        if not guidance:
            guidance.append("Focus on breath awareness and inner alignment")
        
        return guidance
    
    def _get_coordinates(self, city, country):
        """Get coordinates for city/country (simplified geocoding)"""
        # Simplified coordinate lookup - in production would use geocoding API
        coordinate_map = {
            'san francisco': (37.7749, -122.4194),
            'new york': (40.7128, -74.0060),
            'london': (51.5074, -0.1278),
            'paris': (48.8566, 2.3522),
            'tokyo': (35.6762, 139.6503),
            'sydney': (-33.8688, 151.2093),
            'los angeles': (34.0522, -118.2437),
            'chicago': (41.8781, -87.6298),
            'berlin': (52.5200, 13.4050),
            'toronto': (43.6532, -79.3832)
        }
        
        # Normalize city name for lookup
        city_key = city.lower().strip()
        
        # Try direct lookup first
        if city_key in coordinate_map:
            return coordinate_map[city_key]
        
        # Try partial matches
        for known_city, coords in coordinate_map.items():
            if known_city in city_key or city_key in known_city:
                return coords
        
        # Default to San Francisco if no match found
        return (37.7749, -122.4194)
