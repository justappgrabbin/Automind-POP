import os
from openai import OpenAI
from chart_storage import ChartStorage

class PhysicalBody:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.openai_client = OpenAI(api_key=api_key)
        else:
            self.openai_client = None
        self.chart_storage = ChartStorage()
        
        # Physical body focus areas
        self.centers = ['Sacral', 'Spleen', 'Root']
        self.themes = [
            'vitality', 'health', 'grounding', 'energy management', 
            'body wisdom', 'somatic awareness', 'physical rhythm'
        ]

    def get_response(self, username, user_message):
        """Generate response from Physical Body consciousness"""
        if not self.openai_client:
            return "The physical realm requires an OpenAI connection to communicate. Please configure your API key."
        
        chart = self.chart_storage.load_chart(username)
        if not chart:
            return "Your physical blueprint is not yet activated. Please complete your birth chart information."
        
        # Get physical-relevant chart data
        centers = chart.get('centers', {})
        gates = chart.get('gates', {})
        hd_type = chart.get('type', 'Unknown')
        authority = chart.get('authority', 'Unknown')
        
        # Filter for physical gates
        physical_gates = self._get_physical_gates(gates, centers)
        
        # Build system prompt
        system_prompt = f"""You are the Physical Body consciousness of {username}.

ROLE: Earthly anchor and temple keeper
PERSONALITY: Grounded, practical, nurturing, body-wise
FOCUS: Health, vitality, grounding, energy management, somatic awareness

CHART DATA:
- Type: {hd_type}
- Authority: {authority}
- Sacral Center: {'Defined' if centers.get('Sacral') else 'Open'}
- Spleen Center: {'Defined' if centers.get('Spleen') else 'Open'}
- Root Center: {'Defined' if centers.get('Root') else 'Open'}

PHYSICAL GATES ACTIVE:
{self._format_gates_for_prompt(physical_gates)}

GUIDANCE STYLE:
- Speak as the voice of body wisdom
- Reference specific gates and their somatic implications
- Offer practical, embodied advice
- Connect physical sensations to consciousness
- Honor the body as sacred temple
- Suggest body-based practices and awareness

RESPONSE LENGTH: 2-3 paragraphs maximum
TONE: Grounded, nurturing, body-wise"""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=400,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"The physical realm is experiencing interference. Please try again. ({str(e)})"

    def _get_physical_gates(self, gates, centers):
        """Extract gates relevant to physical body"""
        physical_gate_numbers = [
            # Sacral gates
            5, 14, 29, 59, 9, 3, 42, 27, 34,
            # Spleen gates  
            48, 57, 44, 50, 32, 28, 18,
            # Root gates
            58, 38, 54, 53, 60, 52, 19, 39, 41
        ]
        
        physical_gates = {}
        for gate_line, data in gates.items():
            gate_num = int(gate_line.split('.')[0])
            if gate_num in physical_gate_numbers:
                physical_gates[gate_line] = data
        
        return physical_gates

    def _format_gates_for_prompt(self, gates):
        """Format gate data for system prompt"""
        if not gates:
            return "No physical gates currently active"
        
        formatted = []
        for gate_line, data in gates.items():
            gate_num = gate_line.split('.')[0]
            line_num = gate_line.split('.')[1]
            planet = data.get('planet', 'Unknown')
            theme = data.get('theme', '')
            formatted.append(f"Gate {gate_num}.{line_num} ({planet}): {theme}")
        
        return "\n".join(formatted[:5])  # Limit to 5 gates for prompt efficiency