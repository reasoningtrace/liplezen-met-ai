"""Controle. Past een antwoord beter bij het eigen fragment dan bij een willekeurig ander fragment?

Gebruik: python scripts/shuffle.py [--gelijkgezet]
Husselt de fragmenten 20.000 keer door elkaar en telt hoe vaak de treffers dan minstens zo hoog zijn (p).
Vier proeven, twee keer (hele woorden, en alleen de eerste zes letters): samen acht toetsen.
"""
import json
import os
import random
import sys

from score import ROOT, content_overlap, norm

FIELD = "truth_gelijkgezet" if "--gelijkgezet" in sys.argv else "truth"
clips = {c["id"]: norm(c[FIELD]) for c in json.load(open(os.path.join(ROOT, "data", "fragmenten.json"), encoding="utf-8"))}
ids = list(clips)


def hits(ref, hyp, stem):
    if not stem:
        return content_overlap(ref, hyp)[0]
    from collections import Counter
    from score import STOP
    a, b = (Counter(w[:6] for w in x if w not in STOP) for x in (ref, hyp))
    return sum((a & b).values())


random.seed(1)
for stem in (False, True):
    print("eerste zes letters" if stem else "hele woorden")
    for cond in ("C0_guess", "C1_context", "C1_forced", "C2_blind"):
        out = {i: norm(json.load(open(os.path.join(ROOT, "runs", cond, i + ".json"), encoding="utf-8"))["transcript"]) for i in ids}
        m = {(i, j): hits(clips[j], out[i], stem) for i in ids for j in ids}
        own = sum(m[i, i] for i in ids)
        other = sum(v for (i, j), v in m.items() if i != j) / (len(ids) - 1)
        ge = 0
        for _ in range(20000):
            p = ids[:]
            random.shuffle(p)
            ge += sum(m[i, p[k]] for k, i in enumerate(ids)) >= own
        print(f"  {cond:11} eigen fragment {own:2d}  ander fragment gemiddeld {other:4.1f}  p = {ge / 20000:.3f}")
