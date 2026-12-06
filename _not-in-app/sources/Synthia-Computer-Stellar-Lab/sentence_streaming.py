import json
import os
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, List, Generator
from chart_storage import ChartStorage
from embodiment_engine import EmbodimentEngine
from glyph_system import GlyphSystem
from sentence_generator import SentenceGenerator
import random

class SentenceStreaming:
    def __init__(self):
        self.chart_storage = ChartStorage()
        self.embodiment_engine = EmbodimentEngine()
        self.glyph_system = GlyphSystem()
        self.sentence_generator = SentenceGenerator()
        
        # Stream configuration
        self.stream_interval = 30  # seconds between sentences
        self.active_streams = {}
        self.sentence_cache = {}
        
        # Enhanced sentence templates with field-specific variations
        self.field_sentence_templates = {
            'Mind': {
                'integration': [
                    "Your analytical mind seeks to understand the pattern of Gate {gate}.{line} - {theme}. What mental framework needs updating?",
                    "The mind's grip on Gate {gate}.{line} - {theme} reveals cognitive shadows. Where are you overthinking instead of knowing?",
                    "Mental clarity emerges through Gate {gate}.{line} - {theme}. What belief system is ready for conscious revision?"
                ],
                'shadow': [
                    "Your mind creates stories around Gate {gate}.{line} - {theme}. Which mental patterns keep you from truth?",
                    "The shadow of intellect appears in Gate {gate}.{line} - {theme}. Where does analysis become avoidance?",
                    "Mental resistance to Gate {gate}.{line} - {theme} shows fear of not knowing. Can you embrace uncertainty?"
                ],
                'gift': [
                    "Your mind's gift through Gate {gate}.{line} - {theme} is crystalline awareness. How does clarity serve others?",
                    "The mental mastery of Gate {gate}.{line} - {theme} offers profound insight. What wisdom wants to be shared?",
                    "Through Gate {gate}.{line} - {theme}, your mind becomes a clear channel. What understanding seeks expression?"
                ]
            },
            'Heart': {
                'integration': [
                    "Your heart opens to Gate {gate}.{line} - {theme}. What emotional truth needs acknowledgment?",
                    "The heart's wisdom in Gate {gate}.{line} - {theme} calls for emotional integration. Where does feeling meet understanding?",
                    "Emotional mastery through Gate {gate}.{line} - {theme} requires vulnerable honesty. What do you truly feel?"
                ],
                'shadow': [
                    "Your heart carries unprocessed emotion around Gate {gate}.{line} - {theme}. What feelings have been denied?",
                    "The shadow heart in Gate {gate}.{line} - {theme} reveals emotional conditioning. Where do you feel but not express?",
                    "Emotional reactivity to Gate {gate}.{line} - {theme} shows unhealed wounds. What pain seeks integration?"
                ],
                'gift': [
                    "Your heart's gift through Gate {gate}.{line} - {theme} is pure emotional wisdom. How does love flow through you?",
                    "The heart mastery of Gate {gate}.{line} - {theme} offers healing presence. What compassion wants to emerge?",
                    "Through Gate {gate}.{line} - {theme}, your heart becomes a healing force. What love seeks expression?"
                ]
            },
            'Body': {
                'integration': [
                    "Your body holds wisdom about Gate {gate}.{line} - {theme}. What physical sensation carries information?",
                    "Embodied awareness of Gate {gate}.{line} - {theme} speaks through sensation. What does your body know?",
                    "Physical integration of Gate {gate}.{line} - {theme} requires listening to somatic intelligence. Where do you feel this energy?"
                ],
                'shadow': [
                    "Your body carries tension around Gate {gate}.{line} - {theme}. What trauma needs gentle acknowledgment?",
                    "The shadow body in Gate {gate}.{line} - {theme} holds unexpressed energy. Where are you disconnected from feeling?",
                    "Physical resistance to Gate {gate}.{line} - {theme} reveals stored pain. What needs compassionate release?"
                ],
                'gift': [
                    "Your body's gift through Gate {gate}.{line} - {theme} is pure embodied presence. How does vitality flow through you?",
                    "The embodied mastery of Gate {gate}.{line} - {theme} offers grounded wisdom. What strength wants to emerge?",
                    "Through Gate {gate}.{line} - {theme}, your body becomes a temple of consciousness. What power seeks expression?"
                ]
            }
        }
        
        # Node-specific sentence variations
        self.node_variations = {
            'True Node': {
                'prefix': "Your magnetic path through",
                'integration_focus': "emotional truth and authentic direction",
                'call_to_action': "Follow what genuinely calls to you."
            },
            'Mean Node': {
                'prefix': "Your calculated journey through", 
                'integration_focus': "strategic wisdom and measured progress",
                'call_to_action': "Trust your analytical assessment."
            },
            'Balanced': {
                'prefix': "Your integrated approach to",
                'integration_focus': "balanced wisdom and harmonious action",
                'call_to_action': "Honor both feeling and thinking."
            }
        }

    def start_sentence_stream(self, username: str, stream_config: Dict = None):
        """Start real-time sentence streaming for user"""
        if stream_config is None:
            stream_config = {
                'interval': 30,
                'sentence_types': ['integration', 'shadow', 'gift'],
                'field_aware': True,
                'node_aware': True
            }
        
        # Stop existing stream if running
        self.stop_sentence_stream(username)
        
        # Initialize stream
        self.active_streams[username] = {
            'config': stream_config,
            'start_time': datetime.now(),
            'sentence_count': 0,
            'last_sentence': None,
            'thread': None,
            'running': True
        }
        
        # Start streaming thread
        stream_thread = threading.Thread(
            target=self._run_sentence_stream, 
            args=(username,),
            daemon=True
        )
        self.active_streams[username]['thread'] = stream_thread
        stream_thread.start()
        
        return {'success': True, 'message': f'Sentence stream started for {username}'}

    def stop_sentence_stream(self, username: str):
        """Stop sentence streaming for user"""
        if username in self.active_streams:
            self.active_streams[username]['running'] = False
            
            # Wait for thread to complete
            thread = self.active_streams[username].get('thread')
            if thread and thread.is_alive():
                thread.join(timeout=1)
            
            del self.active_streams[username]
            return {'success': True, 'message': f'Sentence stream stopped for {username}'}
        
        return {'success': False, 'message': f'No active stream for {username}'}

    def get_next_sentence(self, username: str) -> Dict:
        """Get next personalized sentence based on current field state"""
        # Load user's chart
        chart = self.chart_storage.load_chart(username)
        if not chart:
            return {'error': 'Chart not available for sentence generation'}
        
        # Get current field state
        daily_field = self.embodiment_engine.get_daily_dominant_field(username)
        node_trend = self.embodiment_engine.get_node_alignment_trend(username, 1)
        
        dominant_field = daily_field['dominant_field']
        dominant_node = node_trend['trend']
        
        # Select gate for sentence
        available_gates = list(chart.get('gates', {}).keys())
        if not available_gates:
            return {'error': 'No gates available for sentence generation'}
        
        selected_gate = random.choice(available_gates)
        gate_data = chart['gates'][selected_gate]
        
        # Generate field-aware sentence
        sentence = self._generate_field_aware_sentence(
            gate=selected_gate,
            gate_data=gate_data,
            dominant_field=dominant_field,
            dominant_node=dominant_node,
            username=username
        )
        
        # Create glyph encoding for this sentence
        sentence_glyph = self.glyph_system.create_inter_body_message(
            sender_body=dominant_field,
            receiver_body='Shadow',
            concept='integration',
            intensity=2
        )
        
        return {
            'sentence': sentence,
            'gate': selected_gate,
            'field': dominant_field,
            'node': dominant_node,
            'glyph': sentence_glyph,
            'timestamp': datetime.now().isoformat(),
            'theme': gate_data.get('theme', 'transformation')
        }

    def get_sentence_stream_status(self, username: str) -> Dict:
        """Get current status of sentence stream"""
        if username not in self.active_streams:
            return {'active': False, 'message': 'No active stream'}
        
        stream_data = self.active_streams[username]
        runtime = datetime.now() - stream_data['start_time']
        
        return {
            'active': stream_data['running'],
            'runtime_minutes': runtime.total_seconds() / 60,
            'sentence_count': stream_data['sentence_count'],
            'last_sentence': stream_data['last_sentence'],
            'config': stream_data['config']
        }

    def import_joseph_sentences(self, joseph_data: Dict, target_username: str):
        """Import sentence templates and patterns from Joseph's system"""
        if 'sentence_templates' not in joseph_data:
            return {'success': False, 'error': 'No sentence templates in Joseph data'}
        
        # Cache Joseph's templates for this user
        cache_key = f"{target_username}_joseph_templates"
        self.sentence_cache[cache_key] = joseph_data['sentence_templates']
        
        # Merge with existing field templates
        joseph_templates = joseph_data['sentence_templates']
        
        for field in ['Mind', 'Heart', 'Body']:
            if field in joseph_templates:
                if field not in self.field_sentence_templates:
                    self.field_sentence_templates[field] = {'integration': [], 'shadow': [], 'gift': []}
                
                for category in ['integration', 'shadow', 'gift']:
                    if category in joseph_templates[field]:
                        self.field_sentence_templates[field][category].extend(
                            joseph_templates[field][category]
                        )
        
        return {
            'success': True,
            'imported_templates': len(joseph_templates),
            'target_user': target_username
        }

    def create_sentence_mutation(self, base_sentence: str, field_state: str, intensity: int) -> str:
        """Create sentence mutations based on field state and intensity"""
        mutations = {
            'Mind': {
                1: lambda s: s.replace('you', 'your analytical mind'),
                2: lambda s: f"Through clear mental focus: {s}",
                3: lambda s: f"With piercing intellectual clarity: {s}"
            },
            'Heart': {
                1: lambda s: s.replace('you', 'your feeling heart'),
                2: lambda s: f"Through emotional wisdom: {s}",
                3: lambda s: f"With deep heart knowing: {s}"
            },
            'Body': {
                1: lambda s: s.replace('you', 'your embodied wisdom'),
                2: lambda s: f"Through somatic intelligence: {s}",
                3: lambda s: f"With grounded body awareness: {s}"
            }
        }
        
        if field_state in mutations and intensity in mutations[field_state]:
            return mutations[field_state][intensity](base_sentence)
        
        return base_sentence

    def _run_sentence_stream(self, username: str):
        """Run continuous sentence streaming in background thread"""
        stream_data = self.active_streams[username]
        interval = stream_data['config']['interval']
        
        while stream_data['running']:
            try:
                # Generate next sentence
                sentence_data = self.get_next_sentence(username)
                
                if 'error' not in sentence_data:
                    # Update stream data
                    stream_data['sentence_count'] += 1
                    stream_data['last_sentence'] = sentence_data
                    
                    # Store sentence for retrieval
                    self._store_stream_sentence(username, sentence_data)
                
                # Wait for next interval
                time.sleep(interval)
                
            except Exception as e:
                print(f"Sentence stream error for {username}: {e}")
                time.sleep(interval)

    def _generate_field_aware_sentence(self, gate: str, gate_data: Dict, 
                                     dominant_field: str, dominant_node: str, username: str) -> str:
        """Generate sentence that adapts to current field and node state"""
        
        # Select sentence type based on field dominance confidence
        daily_field = self.embodiment_engine.get_daily_dominant_field(username)
        confidence = daily_field.get('confidence', 0.5)
        
        if confidence > 0.7:
            sentence_type = 'gift'  # High confidence = gift expression
        elif confidence > 0.4:
            sentence_type = 'integration'  # Medium confidence = integration work
        else:
            sentence_type = 'shadow'  # Low confidence = shadow work
        
        # Get field-specific templates
        field_templates = self.field_sentence_templates.get(dominant_field, {})
        templates = field_templates.get(sentence_type, [])
        
        if not templates:
            # Fallback to general templates
            templates = self.sentence_generator.sentence_templates.get(sentence_type, [])
        
        if not templates:
            return f"Gate {gate} invites your {dominant_field.lower()} field into {sentence_type}."
        
        # Select template
        template = random.choice(templates)
        
        # Get node variation
        node_data = self.node_variations.get(dominant_node, self.node_variations['Balanced'])
        
        # Format sentence with gate data
        theme = gate_data.get('theme', 'transformation')
        line = gate_data.get('line', 1)
        
        # Apply node-specific prefix if applicable
        if '{gate}' in template:
            sentence = template.format(
                gate=gate,
                line=line,
                theme=theme
            )
        else:
            sentence = template
        
        # Add node-specific call to action
        sentence += f" {node_data['call_to_action']}"
        
        return sentence

    def _store_stream_sentence(self, username: str, sentence_data: Dict):
        """Store streamed sentence for user retrieval"""
        # Create stream history file if not exists
        stream_file = f"data/{username}_sentence_stream.json"
        os.makedirs(os.path.dirname(stream_file), exist_ok=True)
        
        try:
            with open(stream_file, 'r') as f:
                stream_history = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            stream_history = []
        
        # Add new sentence
        stream_history.append(sentence_data)
        
        # Keep only last 100 sentences
        stream_history = stream_history[-100:]
        
        # Save updated history
        with open(stream_file, 'w') as f:
            json.dump(stream_history, f, indent=2)

    def get_recent_stream_sentences(self, username: str, limit: int = 10) -> List[Dict]:
        """Get recent sentences from user's stream"""
        stream_file = f"data/{username}_sentence_stream.json"
        
        try:
            with open(stream_file, 'r') as f:
                stream_history = json.load(f)
            return stream_history[-limit:]
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    def export_sentence_stream_data(self, username: str) -> Dict:
        """Export user's sentence stream data for analysis"""
        recent_sentences = self.get_recent_stream_sentences(username, 100)
        stream_status = self.get_sentence_stream_status(username)
        
        return {
            'username': username,
            'export_timestamp': datetime.now().isoformat(),
            'stream_status': stream_status,
            'recent_sentences': recent_sentences,
            'total_sentences': len(recent_sentences)
        }