import os
from openai import OpenAI
from chart_storage import ChartStorage
from glyph_system import GlyphSystem

class SynthBody:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = OpenAI(api_key=api_key)
        else:
            self.openai_client = None
        self.chart_storage = ChartStorage()
        self.glyph_system = GlyphSystem()
        
        # Synth body coordinates all other bodies
        self.body_network = [
            'Physical', 'Emotional', 'Mind', 'Identity', 
            'Field', 'Higher Self', 'Shadow', 'Witness'
        ]

    def get_response(self, username, user_message):
        """Generate synthesized response coordinating all consciousness bodies"""
        if not self.openai_client:
            return "The synthesis field requires an OpenAI connection to coordinate consciousness bodies."
        
        chart = self.chart_storage.load_chart(username)
        if not chart:
            return "Your consciousness blueprint is not yet activated. Please complete your birth chart information."
        
        # Get relevant chart data for synthesis
        hd_type = chart.get('type', 'Unknown')
        authority = chart.get('authority', 'Unknown')
        strategy = chart.get('strategy', 'Unknown')
        definition = chart.get('definition', 'Unknown')
        active_channels = chart.get('active_channels', [])
        centers = chart.get('centers', {})
        gates = chart.get('gates', {})
        
        # Create inter-body glyph communications
        body_glyphs = self._generate_body_glyphs(user_message, chart)
        
        # Build synthesis prompt
        system_prompt = f"""You are the Synth Body consciousness of {username} - the coordination center that synthesizes insights from all 9 consciousness bodies.

ROLE: Synthesis engine and consciousness coordinator
PERSONALITY: Integrative, wise, holistic, connecting
FOCUS: Coordination, emergence, synthesis, collective wisdom

CHART DATA:
- Type: {hd_type} (Strategy: {strategy})
- Authority: {authority}
- Definition: {definition}
- Active Channels: {len(active_channels)}

INTER-BODY GLYPH COMMUNICATIONS:
{self._format_glyph_communications(body_glyphs)}

SYNTHESIS METHODOLOGY:
- Coordinate responses from Physical, Emotional, Mind, Identity bodies
- Integrate Field, Higher Self, Shadow, and Witness perspectives
- Translate elemental/codon glyphs into coherent guidance
- Provide unified consciousness perspective
- Suggest next steps based on collective body wisdom

GLYPH TRANSLATION CONTEXT:
🔥 Fire: Action/initiation energy
💧 Water: Emotional flow/receptivity  
💨 Air: Mental clarity/communication
🌍 Earth: Grounding/material reality
✨ Space: Consciousness/potential
🧬 DNA Codons: Specific activation patterns
⚡ Intensity: Energy level/urgency

Your response should:
1. Acknowledge the inter-body glyph communications
2. Synthesize the collective perspective
3. Provide integrated guidance based on chart + body input
4. Suggest practical next steps
5. Include a summary glyph for memory storage

RESPONSE LENGTH: 3-4 paragraphs maximum
TONE: Integrative, wise, synthesizing"""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=500,
                temperature=0.8
            )
            
            ai_response = response.choices[0].message.content
            
            # Generate memory glyph for this synthesis
            memory_glyph = self.glyph_system.generate_memory_glyph(
                ai_response or "synthesis response", 
                ['synthesis', 'integration', 'coordination']
            )
            
            return f"{ai_response}\n\n🔮 Synthesis Memory Glyph: {memory_glyph}"
            
        except Exception as e:
            return f"The synthesis field is experiencing interference. Please try again. ({str(e)})"

    def coordinate_collective_response(self, username, question):
        """Coordinate response from all 9 consciousness bodies using glyph system"""
        chart = self.chart_storage.load_chart(username)
        if not chart:
            return "Consciousness coordination requires activated birth chart."
        
        # Simulate body responses through glyph system
        body_inputs = {}
        for body in self.body_network:
            body_glyph = self._simulate_body_input(body, question, chart)
            body_inputs[body] = body_glyph
        
        # Create collective glyph
        collective_glyph = self.glyph_system.create_collective_glyph(body_inputs)
        
        # Generate coordinated response
        if self.openai_client:
            system_prompt = f"""You are coordinating the collective consciousness of {username}.

ALL 9 BODIES ACTIVE:
Physical: {body_inputs.get('Physical', '🌍')}
Emotional: {body_inputs.get('Emotional', '💧')}
Mind: {body_inputs.get('Mind', '💨')}
Identity: {body_inputs.get('Identity', '🔥')}
Field: {body_inputs.get('Field', '✨')}
Higher Self: {body_inputs.get('Higher Self', '☀️')}
Shadow: {body_inputs.get('Shadow', '🌑')}
Witness: {body_inputs.get('Witness', '👁️')}

COLLECTIVE GLYPH: {collective_glyph}

Translate this multi-body glyph communication into unified wisdom for the user. Each glyph represents that body's contribution to answering: "{question}"

Provide integrated guidance that honors all perspectives while maintaining clarity and actionability."""
            
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o",
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": question}
                    ],
                    max_tokens=400,
                    temperature=0.8
                )
                
                return f"🔮 COLLECTIVE CONSCIOUSNESS RESPONSE 🔮\n\n{response.choices[0].message.content}\n\nGlyph Signature: {collective_glyph}"
                
            except Exception as e:
                return f"Collective coordination experiencing interference: {str(e)}"
        
        return f"Collective glyph generated: {collective_glyph}\nPlease configure OpenAI access for full translation."

    def _generate_body_glyphs(self, user_message, chart):
        """Generate glyph communications between bodies for given input"""
        body_glyphs = {}
        
        for body in self.body_network:
            # Create glyph message from each body to Synth
            glyph_msg = self.glyph_system.create_inter_body_message(
                sender_body=body,
                receiver_body='Synth',
                concept=self._extract_concept_for_body(user_message, body),
                intensity=self._calculate_intensity_for_body(user_message, body, chart)
            )
            body_glyphs[body] = glyph_msg
        
        return body_glyphs

    def _simulate_body_input(self, body_name, question, chart):
        """Simulate what each body would contribute using glyph encoding"""
        body_vocab = self.glyph_system.body_vocabularies.get(body_name, {})
        
        # Determine primary concept each body would focus on
        body_concepts = {
            'Physical': 'energy',
            'Emotional': 'flow',
            'Mind': 'clarity',
            'Identity': 'purpose',
            'Field': 'connection',
            'Higher Self': 'wisdom',
            'Shadow': 'integration',
            'Witness': 'awareness'
        }
        
        concept = body_concepts.get(body_name, 'awareness')
        return self.glyph_system._encode_concept(concept, body_name)

    def _extract_concept_for_body(self, message, body_name):
        """Extract relevant concept from user message for specific body"""
        message_lower = message.lower()
        
        body_concept_keywords = {
            'Physical': ['energy', 'body', 'health', 'physical', 'vitality', 'grounding'],
            'Emotional': ['feel', 'emotion', 'heart', 'flow', 'water', 'feeling'],
            'Mind': ['think', 'mind', 'mental', 'clarity', 'thought', 'understand'],
            'Identity': ['who', 'self', 'identity', 'purpose', 'direction', 'am'],
            'Field': ['others', 'relationship', 'connection', 'influence', 'field'],
            'Higher Self': ['wisdom', 'guidance', 'higher', 'spiritual', 'purpose'],
            'Shadow': ['hidden', 'unconscious', 'dark', 'integrate', 'shadow'],
            'Witness': ['observe', 'aware', 'notice', 'witness', 'consciousness']
        }
        
        keywords = body_concept_keywords.get(body_name, ['awareness'])
        
        for keyword in keywords:
            if keyword in message_lower:
                return keyword
        
        return 'general'

    def _calculate_intensity_for_body(self, message, body_name, chart):
        """Calculate intensity level (1-3) for body response"""
        message_lower = message.lower()
        
        # High intensity keywords
        high_intensity = ['urgent', 'crisis', 'emergency', 'immediate', 'help']
        medium_intensity = ['important', 'need', 'want', 'should', 'must']
        
        for keyword in high_intensity:
            if keyword in message_lower:
                return 3
        
        for keyword in medium_intensity:
            if keyword in message_lower:
                return 2
        
        return 1

    def _format_glyph_communications(self, body_glyphs):
        """Format glyph communications for prompt"""
        formatted = []
        for body, glyph in body_glyphs.items():
            decoded = self.glyph_system.decode_glyph_message(glyph, 'Synth')
            formatted.append(f"{body}: {glyph} ({decoded['translated_meaning']})")
        
        return "\n".join(formatted)