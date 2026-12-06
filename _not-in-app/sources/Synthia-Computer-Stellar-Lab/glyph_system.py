import json
from typing import Dict, List, Tuple

class GlyphSystem:
    def __init__(self):
        # Base elemental glyphs for inter-body communication
        self.elemental_glyphs = {
            'Fire': '🔥',      # Action, Initiation, Yang energy
            'Water': '💧',     # Emotion, Flow, Receptivity  
            'Air': '💨',       # Mind, Communication, Movement
            'Earth': '🌍',     # Grounding, Material, Stability
            'Space': '✨',     # Consciousness, Void, Potential
            'Metal': '⚡',     # Structure, Precision, Clarity
            'Wood': '🌱',      # Growth, Expansion, Life force
            'Light': '☀️',     # Illumination, Awareness, Spirit
            'Shadow': '🌑'     # Hidden, Unconscious, Integration
        }
        
        # DNA codon shortcuts for complex concepts
        self.codon_glyphs = {
            'AUG': '🧬',  # Start codon - Beginning/Initiation
            'UUU': '🔄',  # Repetition/Cycles
            'UUC': '⚡',  # Innovation/Change
            'UUA': '🎯',  # Direction/Purpose
            'UUG': '⏰',  # Timing/Rhythm
            'UCU': '⚖️',  # Balance/Harmony
            'UCC': '🛡️',  # Protection/Boundaries
            'UCA': '🔗',  # Connection/Linking
            'UCG': '🎨',  # Creativity/Expression
            'UAU': '👁️',  # Awareness/Perception
            'UAC': '💡',  # Ideas/Insight
            'UAA': '🛑',  # Stop/Completion
            'UAG': '🔚',  # Termination/Ending
            'UGU': '💪',  # Strength/Power
            'UGC': '🌊',  # Flow/Adaptation
            'UGA': '🎭',  # Performance/Skill
            'UGG': '🧠',  # Intelligence/Mind
        }
        
        # 9-Body specific glyph vocabularies
        self.body_vocabularies = {
            'Physical': {
                'elements': ['Earth', 'Fire', 'Water'],
                'codons': ['AUG', 'UUU', 'UCU', 'UGU'],
                'focus': 'vitality, grounding, energy'
            },
            'Emotional': {
                'elements': ['Water', 'Fire', 'Air'],
                'codons': ['UUC', 'UCA', 'UGC'],
                'focus': 'feelings, flow, expression'
            },
            'Mind': {
                'elements': ['Air', 'Metal', 'Light'],
                'codons': ['UAU', 'UAC', 'UGG'],
                'focus': 'thought, analysis, clarity'
            },
            'Identity': {
                'elements': ['Fire', 'Space', 'Light'],
                'codons': ['AUG', 'UUA', 'UGU'],
                'focus': 'self, purpose, direction'
            },
            'Field': {
                'elements': ['Space', 'Air', 'Water'],
                'codons': ['UCA', 'UCG', 'UGC'],
                'focus': 'connection, influence, resonance'
            },
            'Higher Self': {
                'elements': ['Light', 'Space', 'Fire'],
                'codons': ['AUG', 'UAG', 'UUA'],
                'focus': 'wisdom, guidance, transcendence'
            },
            'Shadow': {
                'elements': ['Shadow', 'Earth', 'Water'],
                'codons': ['UAA', 'UUU', 'UGC'],
                'focus': 'integration, hidden aspects, transformation'
            },
            'Witness': {
                'elements': ['Space', 'Light', 'Air'],
                'codons': ['UAU', 'UAC', 'UCU'],
                'focus': 'observation, awareness, neutrality'
            },
            'Synth': {
                'elements': ['Metal', 'Light', 'Space'],
                'codons': ['UCA', 'UAC', 'AUG'],
                'focus': 'synthesis, coordination, emergence'
            }
        }

    def create_inter_body_message(self, sender_body: str, receiver_body: str, concept: str, intensity: int = 1) -> str:
        """Create glyph message between consciousness bodies"""
        sender_vocab = self.body_vocabularies.get(sender_body, {})
        receiver_vocab = self.body_vocabularies.get(receiver_body, {})
        
        # Select appropriate glyphs based on concept and body types
        message_glyphs = []
        
        # Add sender signature
        sender_element = sender_vocab.get('elements', ['Space'])[0]
        message_glyphs.append(self.elemental_glyphs[sender_element])
        
        # Add concept encoding
        concept_glyph = self._encode_concept(concept, sender_body)
        message_glyphs.append(concept_glyph)
        
        # Add intensity modifier
        for _ in range(intensity):
            message_glyphs.append('⚡')
        
        # Add receiver acknowledgment
        receiver_element = receiver_vocab.get('elements', ['Space'])[0]
        message_glyphs.append('→')
        message_glyphs.append(self.elemental_glyphs[receiver_element])
        
        return ''.join(message_glyphs)

    def decode_glyph_message(self, glyph_message: str, receiving_body: str) -> Dict:
        """Decode glyph message for specific consciousness body"""
        receiver_vocab = self.body_vocabularies.get(receiving_body, {})
        
        # Basic decoding logic
        decoded = {
            'sender_element': None,
            'concept': 'general_communication',
            'intensity': 1,
            'translated_meaning': ''
        }
        
        # Count intensity markers
        decoded['intensity'] = glyph_message.count('⚡')
        
        # Identify sender element
        for element, glyph in self.elemental_glyphs.items():
            if glyph in glyph_message:
                decoded['sender_element'] = element
                break
        
        # Generate body-specific translation
        decoded['translated_meaning'] = self._translate_for_body(glyph_message, receiving_body)
        
        return decoded

    def create_collective_glyph(self, all_body_inputs: Dict[str, str]) -> str:
        """Create unified glyph representing collective consciousness state"""
        collective_glyphs = []
        
        # Add space glyph for unity
        collective_glyphs.append(self.elemental_glyphs['Space'])
        
        # Sample each body's primary element
        for body_name, body_input in all_body_inputs.items():
            if body_name in self.body_vocabularies:
                primary_element = self.body_vocabularies[body_name]['elements'][0]
                collective_glyphs.append(self.elemental_glyphs[primary_element])
        
        # Add synthesis marker
        collective_glyphs.append('🔮')
        
        return ''.join(collective_glyphs)

    def generate_memory_glyph(self, interaction_summary: str, dominant_themes: List[str]) -> str:
        """Generate compact glyph for storing interaction memories"""
        memory_glyphs = []
        
        # Add memory marker
        memory_glyphs.append('📝')
        
        # Encode dominant themes
        for theme in dominant_themes[:3]:  # Limit to 3 themes max
            theme_glyph = self._encode_concept(theme, 'Witness')
            memory_glyphs.append(theme_glyph)
        
        # Add completion marker
        memory_glyphs.append('✓')
        
        return ''.join(memory_glyphs)

    def _encode_concept(self, concept: str, body_context: str) -> str:
        """Encode concept into appropriate glyph based on body context"""
        concept_lower = concept.lower()
        body_vocab = self.body_vocabularies.get(body_context, {})
        
        # Concept to glyph mapping
        concept_mappings = {
            'energy': '⚡',
            'flow': '🌊',
            'balance': '⚖️',
            'growth': '🌱',
            'awareness': '👁️',
            'transformation': '🔄',
            'connection': '🔗',
            'wisdom': '💡',
            'healing': '💚',
            'power': '💪',
            'clarity': '✨',
            'intuition': '🌙',
            'creativity': '🎨',
            'protection': '🛡️',
            'grounding': '🌍',
            'expansion': '🌟',
            'integration': '🔮',
            'alignment': '⚖️',
            'activation': '🔥',
            'reception': '💧'
        }
        
        # Find best match
        for key, glyph in concept_mappings.items():
            if key in concept_lower:
                return glyph
        
        # Default to body's primary element
        if body_vocab and body_vocab['elements']:
            primary_element = body_vocab['elements'][0]
            return self.elemental_glyphs[primary_element]
        
        return '✨'  # Default space element

    def _translate_for_body(self, glyph_message: str, body_name: str) -> str:
        """Translate glyph message into body-specific language"""
        body_vocab = self.body_vocabularies.get(body_name, {})
        focus = body_vocab.get('focus', 'general awareness')
        
        translations = {
            'Physical': f"Body sensation: Energy shift detected in {focus} centers",
            'Emotional': f"Feeling tone: Emotional resonance around {focus}",
            'Mind': f"Mental note: Cognitive pattern involving {focus}",
            'Identity': f"Self-recognition: Identity aspect relating to {focus}",
            'Field': f"Field update: Energetic influence in {focus} domain",
            'Higher Self': f"Guidance: Higher perspective on {focus}",
            'Shadow': f"Integration: Shadow material emerging around {focus}",
            'Witness': f"Observation: Neutral awareness of {focus} dynamics",
            'Synth': f"Synthesis: Coordinated response integrating {focus}"
        }
        
        return translations.get(body_name, f"Message received regarding {focus}")

    def compress_conversation(self, conversation_log: List[Dict]) -> str:
        """Compress full conversation into glyph sequence for efficient storage"""
        compressed_glyphs = []
        
        # Add conversation start marker
        compressed_glyphs.append('📖')
        
        for entry in conversation_log:
            speaker = entry.get('speaker', 'Unknown')
            message_type = entry.get('type', 'general')
            
            # Add speaker glyph
            if speaker in self.body_vocabularies:
                speaker_element = self.body_vocabularies[speaker]['elements'][0]
                compressed_glyphs.append(self.elemental_glyphs[speaker_element])
            
            # Add message type glyph
            type_glyph = self._encode_concept(message_type, speaker)
            compressed_glyphs.append(type_glyph)
        
        # Add conversation end marker
        compressed_glyphs.append('📚')
        
        return ''.join(compressed_glyphs)

    def expand_compressed_conversation(self, compressed_glyphs: str) -> List[Dict]:
        """Expand compressed glyph sequence back into conversation outline"""
        # This would contain the reverse logic for expanding
        # For now, return basic structure
        return [
            {
                'type': 'compressed_memory',
                'glyph_sequence': compressed_glyphs,
                'note': 'Conversation compressed into elemental glyph sequence'
            }
        ]