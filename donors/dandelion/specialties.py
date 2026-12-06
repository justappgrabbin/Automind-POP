"""Specialties are separate from dimensional operating qualities.
Legacy keys retain existing checkpoints/history; they are not trait assignments.
"""
SPECIALTIES = {
 'Movement': {'slug':'human-design','title':'Human Design & Pattern Matching','focus':'Human Design structures, people, patterns, and relationships','traits':'attentive, pattern-seeking','folder':'human-design'},
 'Evolution': {'slug':'science','title':'Science & Research','focus':'questions, measurement, reproducible tests, and evidence','traits':'skeptical and open-minded','folder':'science'},
 'Being': {'slug':'social','title':'Social Communication','focus':'relationships, communication, collaboration, and experiments in economic value','traits':'social and cooperative; economics is exploratory','folder':'social'},
 'Design': {'slug':'creation','title':'Creation & Problem Solving','focus':'unusual possibilities, useful solutions, and working artifacts','traits':'inventive and willing to bring the others together','folder':'creation'},
}
QUALITIES=('Movement','Evolution','Being','Design')
def label(key): return SPECIALTIES[key]['title'] if key in SPECIALTIES else key
