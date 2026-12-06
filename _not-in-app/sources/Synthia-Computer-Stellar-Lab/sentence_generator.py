import random
from chart_storage import ChartStorage

class SentenceGenerator:
    def __init__(self):
        self.chart_storage = ChartStorage()
        
        # Shadow sentence templates by gate themes
        self.shadow_templates = {
            "Self-Expression": [
                "The shadow whispers: 'Your creative voice is {distortion}, yet beneath lies {gift}'",
                "In the depths of expression, {shadow_aspect} masks your true {authentic_power}",
                "Your creative force carries the wound of {limitation} but births {transformation}"
            ],
            "Direction": [
                "The compass of your soul spins with {confusion}, seeking the {clarity} within",
                "Your path seems {uncertain}, yet each step reveals {deeper_wisdom}",
                "Direction emerges not from {external_guidance} but from {inner_knowing}"
            ],
            "Innovation": [
                "The pressure to {innovate} creates {stress}, hiding your natural {breakthrough_capacity}",
                "Innovation flows when you release {forcing} and trust {organic_emergence}",
                "Your unique solutions arise from {accepting_chaos} rather than {demanding_order}"
            ],
            "Behavior": [
                "Your patterns of {self_obsession} conceal the beauty of {authentic_being}",
                "Behavior shifts when {self_judgment} transforms into {self_acceptance}",
                "The way you move through life reflects {inner_state} more than {outer_circumstances}"
            ],
            "Power": [
                "True power emerges when {ego_drive} surrenders to {natural_authority}",
                "Your relationship with power carries {ancestral_wounds} seeking {healing}",
                "Power used from {fear} destroys, power from {love} creates"
            ],
            "Crisis": [
                "Crisis appears as {enemy} but serves as {teacher} of resilience",
                "In the darkness of {emotional_turmoil}, your light learns to {shine_brighter}",
                "What feels like {ending} is often {beginning} in disguise"
            ],
            "Shock": [
                "The thunder of {unexpected_change} awakens {dormant_strength}",
                "Shock disrupts {false_security} to reveal {authentic_foundation}",
                "Your nervous system learns {resilience} through each {initiation}"
            ],
            "Stillness": [
                "In the prison of {restless_mind}, stillness offers {liberation}",
                "Your depth emerges not from {constant_motion} but from {peaceful_presence}",
                "Stillness reveals {wisdom} that activity {obscures}"
            ]
        }
        
        # Gift/Siddhi sentence templates
        self.gift_templates = {
            "Self-Expression": [
                "Your authentic voice carries the frequency of {divine_creativity}",
                "Through pure expression, you channel {cosmic_inspiration}",
                "Your creative gifts serve {collective_evolution}"
            ],
            "Direction": [
                "Your inner compass aligns with {universal_flow}",
                "Direction becomes {effortless_navigation} through life's currents",
                "You embody {magnetic_guidance} for others seeking their path"
            ],
            "Innovation": [
                "Innovation flows through you as {divine_download}",
                "Your breakthroughs serve {planetary_awakening}",
                "You channel {future_frequencies} into present reality"
            ],
            "Behavior": [
                "Your being radiates {authentic_presence}",
                "Every gesture carries {consciousness} and {grace}",
                "Your behavior becomes {living_meditation}"
            ],
            "Power": [
                "You wield {sacred_authority} with {compassionate_wisdom}",
                "Your power serves {collective_empowerment}",
                "Authority flows through you as {divine_will}"
            ]
        }
        
        # Line-specific themes
        self.line_themes = {
            1: {"theme": "Investigation", "shadow": "Insecurity", "gift": "Foundation"},
            2: {"theme": "Hermit", "shadow": "Withdrawal", "gift": "Natural Genius"},
            3: {"theme": "Martyr", "shadow": "Chaos", "gift": "Adaptation"},
            4: {"theme": "Opportunist", "shadow": "Exhaustion", "gift": "Network"},
            5: {"theme": "Heretic", "shadow": "Seduction", "gift": "Practical Solutions"},
            6: {"theme": "Role Model", "shadow": "Pessimism", "gift": "Objective Wisdom"}
        }

    def generate_shadow_sentence(self, username):
        """Generate personalized shadow sentence based on user's chart"""
        chart = self.chart_storage.load_chart(username)
        if not chart:
            return "Your chart awaits activation. Please ensure your birth information is complete."
        
        gates = chart.get('gates', {})
        if not gates:
            return "The gates of consciousness are preparing to speak. Chart data processing..."
        
        # Select a significant gate (Sun, Earth, or random active gate)
        significant_gates = [
            gate_line for gate_line, data in gates.items() 
            if data.get('planet') in ['Sun', 'Earth']
        ]
        
        if not significant_gates:
            significant_gates = list(gates.keys())
        
        selected_gate = random.choice(significant_gates)
        gate_data = gates[selected_gate]
        
        # Get gate theme and line
        gate_num = int(selected_gate.split('.')[0])
        line_num = int(selected_gate.split('.')[1])
        
        # Get theme from HDKit
        hdkit_gate_info = self.chart_storage.hdkit.get_gate_info(gate_num)
        theme = hdkit_gate_info.get('theme', 'Mystery')
        
        # Get line theme
        line_info = self.line_themes.get(line_num, {})
        
        # Generate sentence
        templates = self.shadow_templates.get(theme, self.shadow_templates.get('Self-Expression'))
        template = random.choice(templates)
        
        # Fill template with personalized data
        sentence = self._personalize_sentence(template, gate_data, line_info, chart)
        
        return {
            'sentence': sentence,
            'gate': f"Gate {gate_num}.{line_num}",
            'theme': theme,
            'planet': gate_data.get('planet', 'Unknown'),
            'archetype': self._get_archetype(gate_num, line_num),
            'integration_practice': self._get_integration_practice(theme, line_info)
        }

    def generate_gift_sentence(self, username):
        """Generate gift/siddhi sentence for user"""
        chart = self.chart_storage.load_chart(username)
        if not chart:
            return "Your gifts await chart activation."
        
        gates = chart.get('gates', {})
        
        # Focus on conscious sun gate for gift
        sun_gate = None
        for gate_line, data in gates.items():
            if data.get('planet') == 'Sun' and data.get('layer') == 'conscious':
                sun_gate = gate_line
                break
        
        if not sun_gate:
            sun_gate = random.choice(list(gates.keys()))
        
        gate_data = gates[sun_gate]
        gate_num = int(sun_gate.split('.')[0])
        
        hdkit_gate_info = self.chart_storage.hdkit.get_gate_info(gate_num)
        theme = hdkit_gate_info.get('theme', 'Mystery')
        
        templates = self.gift_templates.get(theme, self.gift_templates.get('Self-Expression'))
        template = random.choice(templates)
        
        sentence = self._personalize_gift_sentence(template, gate_data, chart)
        
        return {
            'sentence': sentence,
            'gate': f"Gate {gate_num}",
            'theme': theme,
            'gift_frequency': theme.upper()
        }

    def generate_multiple_sentences(self, username, count=5):
        """Generate multiple shadow sentences for deep work"""
        sentences = []
        for _ in range(count):
            sentence_data = self.generate_shadow_sentence(username)
            sentences.append(sentence_data)
        return sentences

    def _personalize_sentence(self, template, gate_data, line_info, chart):
        """Fill template with personalized chart data"""
        replacements = {
            'distortion': line_info.get('shadow', 'confusion'),
            'gift': line_info.get('gift', 'wisdom'),
            'shadow_aspect': line_info.get('shadow', 'shadow'),
            'authentic_power': line_info.get('gift', 'authentic power'),
            'limitation': self._get_type_challenge(chart.get('type')),
            'transformation': self._get_type_gift(chart.get('type')),
            'confusion': 'uncertainty',
            'clarity': 'inner knowing',
            'uncertain': 'unclear',
            'deeper_wisdom': 'soul guidance',
            'external_guidance': 'outside direction',
            'inner_knowing': 'intuitive clarity',
            'innovate': 'create newness',
            'stress': 'pressure',
            'breakthrough_capacity': 'natural innovation',
            'forcing': 'pushing',
            'organic_emergence': 'natural flow',
            'accepting_chaos': 'embracing unknown',
            'demanding_order': 'controlling outcomes',
            'self_obsession': 'ego focus',
            'authentic_being': 'natural presence',
            'self_judgment': 'inner criticism',
            'self_acceptance': 'loving embrace',
            'inner_state': 'consciousness level',
            'outer_circumstances': 'external conditions',
            'ego_drive': 'personal agenda',
            'natural_authority': 'authentic power',
            'ancestral_wounds': 'inherited patterns',
            'healing': 'integration',
            'fear': 'contraction',
            'love': 'expansion',
            'enemy': 'adversary',
            'teacher': 'guide',
            'emotional_turmoil': 'feeling chaos',
            'shine_brighter': 'radiate truth',
            'ending': 'completion',
            'beginning': 'initiation',
            'unexpected_change': 'sudden shift',
            'dormant_strength': 'hidden power',
            'false_security': 'illusion of safety',
            'authentic_foundation': 'true ground',
            'resilience': 'adaptive strength',
            'initiation': 'awakening',
            'restless_mind': 'mental agitation',
            'liberation': 'freedom',
            'constant_motion': 'endless activity',
            'peaceful_presence': 'calm awareness',
            'wisdom': 'deep knowing',
            'obscures': 'hides'
        }
        
        for key, value in replacements.items():
            template = template.replace(f'{{{key}}}', value)
        
        return template

    def _personalize_gift_sentence(self, template, gate_data, chart):
        """Fill gift template with personalized data"""
        replacements = {
            'divine_creativity': 'cosmic creative force',
            'cosmic_inspiration': 'universal wisdom',
            'collective_evolution': 'humanity\'s awakening',
            'universal_flow': 'life\'s natural rhythm',
            'effortless_navigation': 'graceful movement',
            'magnetic_guidance': 'inspiring direction',
            'divine_download': 'cosmic transmission',
            'planetary_awakening': 'global consciousness shift',
            'future_frequencies': 'tomorrow\'s wisdom',
            'authentic_presence': 'true self expression',
            'consciousness': 'awareness',
            'grace': 'divine flow',
            'living_meditation': 'embodied presence',
            'sacred_authority': 'divine leadership',
            'compassionate_wisdom': 'loving intelligence',
            'collective_empowerment': 'shared strength',
            'divine_will': 'cosmic purpose'
        }
        
        for key, value in replacements.items():
            template = template.replace(f'{{{key}}}', value)
        
        return template

    def _get_archetype(self, gate_num, line_num):
        """Get archetype based on gate and line"""
        archetypes = {
            1: "The Creative",
            2: "The Receptive",
            10: "The Behavior of Self",
            13: "The Fellowship",
            25: "The Spirit of Self",
            51: "The Arousing Thunder"
        }
        return archetypes.get(gate_num, f"Gate {gate_num} Archetype")

    def _get_integration_practice(self, theme, line_info):
        """Get integration practice for shadow work"""
        practices = {
            "Self-Expression": "Practice authentic creative expression daily",
            "Direction": "Sit in stillness and feel your inner compass",
            "Innovation": "Allow solutions to emerge without forcing",
            "Behavior": "Observe your patterns with compassionate awareness",
            "Power": "Use your influence to empower others",
            "Crisis": "Find the gift hidden within challenges",
            "Shock": "Build resilience through conscious breathing",
            "Stillness": "Cultivate moments of deep inner silence"
        }
        return practices.get(theme, "Practice self-awareness and acceptance")

    def _get_type_challenge(self, hd_type):
        """Get challenge associated with HD type"""
        challenges = {
            "Manifestor": "control and anger",
            "Generator": "frustration and giving up",
            "Manifesting Generator": "impatience and skipping steps",
            "Projector": "bitterness and forcing",
            "Reflector": "disappointment and rushing decisions"
        }
        return challenges.get(hd_type, "resistance to natural flow")

    def _get_type_gift(self, hd_type):
        """Get gift associated with HD type"""
        gifts = {
            "Manifestor": "initiating and informing",
            "Generator": "sustainable creative power",
            "Manifesting Generator": "multi-dimensional mastery",
            "Projector": "guiding and seeing others",
            "Reflector": "wisdom and discrimination"
        }
        return gifts.get(hd_type, "authentic self-expression")