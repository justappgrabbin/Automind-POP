"""Executable research checks on supplied data; no claimed causal proof."""
import csv,random,statistics
from pathlib import Path

def permutation_test(file,group_column,value_column,iterations=1000,seed=321):
    with Path(file).open(newline='',encoding='utf-8-sig') as stream:
        rows=list(csv.DictReader(stream))
    if not rows or group_column not in rows[0] or value_column not in rows[0]:raise ValueError('Choose columns that exist in your CSV.')
    if len(rows)>10000:raise ValueError('Use at most 10,000 rows for this local test.')
    pairs=[]
    for row in rows:
        try:value=float(row[value_column])
        except (ValueError,TypeError):raise ValueError('Outcome column must contain numbers in every row.')
        import math
        if not math.isfinite(value):raise ValueError('Outcomes must be finite.')
        pairs.append((row[group_column],value))
    groups=sorted({g for g,v in pairs})
    if len(groups)!=2:raise ValueError('This test compares exactly two groups.')
    a=[v for g,v in pairs if g==groups[0]];b=[v for g,v in pairs if g==groups[1]]
    if min(len(a),len(b))<2:raise ValueError('Each group needs at least two observations.')
    observed=statistics.mean(a)-statistics.mean(b);values=a+b;rng=random.Random(seed);extreme=0
    iterations=max(100,min(5000,int(iterations)))
    for _ in range(iterations):
        shuffled=values.copy();rng.shuffle(shuffled)
        difference=statistics.mean(shuffled[:len(a)])-statistics.mean(shuffled[len(a):])
        extreme+=abs(difference)>=abs(observed)
    return {'groups':groups,'counts':[len(a),len(b)],'mean_difference':observed,'two_sided_permutation_p':(extreme+1)/(iterations+1),'iterations':iterations,'seed':seed,'interpretation':'Exploratory association under exchangeable labels. Does not establish causation or validate Human Design. Multiple tests require correction; choose the hypothesis before looking at outcomes.'}
