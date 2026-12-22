"""Stap 4. Telt per antwoord hoeveel woorden kloppen met wat er echt is gezegd. Geen modelaanroepen nodig.

Gebruik: python scripts/score.py                 schrijft results/summary.json en results/scores.csv
         python scripts/score.py --gelijkgezet   zelfde telling, met de tekst die precies bij het beeld hoort
                                                 (results/summary_gelijkgezet.json en scores_gelijkgezet.csv)

wer         woordfoutratio: (vervangen + gemist + toegevoegd) / echte woorden; kan boven 100% uitkomen
correct     woorden die op hun plek kloppen, bij de beste uitlijning
precision   welk deel van de woorden van het model klopt
recall      welk deel van de echte woorden het model had
content_*   hetzelfde zonder lidwoorden, voorzetsels en andere veelgebruikte woorden (lijst STOP), los van volgorde
mean_conf   zekerheid die het model zelf opgaf, gemiddeld over de zinnen
"""
import csv
import glob
import json
import os
import re
import statistics as st
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
clips = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "data", "fragmenten.json"), encoding="utf-8"))}


def norm(s):
    s = s.lower().replace("[…]", " ").replace("[...]", " ").replace("…", " ")
    s = re.sub(r"[^\w\s'-]", " ", s)
    return [w.strip("'-") for w in s.split() if w.strip("'-")]


def align(ref, hyp):
    """Kleinste aantal bewerkingen; bij gelijke stand de uitlijning met de meeste goede woorden."""
    n, m = len(ref), len(hyp)
    INF = (10**9, 0)
    d = [[INF] * (m + 1) for _ in range(n + 1)]  # (cost, -hits)
    for i in range(n + 1):
        d[i][0] = (i, 0)
    for j in range(m + 1):
        d[0][j] = (j, 0)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            same = ref[i - 1] == hyp[j - 1]
            c, h = d[i - 1][j - 1]
            diag = (c + (0 if same else 1), h - (1 if same else 0))
            up = (d[i - 1][j][0] + 1, d[i - 1][j][1])
            left = (d[i][j - 1][0] + 1, d[i][j - 1][1])
            d[i][j] = min(diag, up, left)
    return d[n][m][0], -d[n][m][1]


STOP = set("""de het een en of maar dat die dit deze er is was zijn ben bent wordt worden werd heeft hebben had
hadden heb kan kunnen zal zullen moet moeten wil willen gaat gaan ga ik je jij u we wij ze zij hij zich mij me ons
onze uw mijn het in op aan met van voor naar om bij uit over tot door ook niet wel nog al dan als want dus zo te
hier daar waar wat wie hoe toen nu heel erg ja nee nou eens even gewoon mevrouw meneer heer voorzitter""".split())


def content_overlap(ref, hyp):
    a = Counter(w for w in ref if w not in STOP)
    b = Counter(w for w in hyp if w not in STOP)
    return sum((a & b).values()), sum(a.values()), sum(b.values())


def main():
    aligned = "--gelijkgezet" in sys.argv
    field, suffix = ("truth_gelijkgezet", "_gelijkgezet") if aligned else ("truth", "")
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    rows = []
    for f in sorted(glob.glob(os.path.join(ROOT, "runs", "C[012]_*", "*.json"))):  # C3_agent telt niet mee
        r = json.load(open(f, encoding="utf-8"))
        c = clips[r["_clip"]]
        ref, hyp = norm(c[field]), norm(r.get("transcript", ""))
        dist, hits = align(ref, hyp)
        ch, cref, chyp = content_overlap(ref, hyp)
        confs = [s.get("confidence_pct") for s in r.get("sentences", []) if isinstance(s.get("confidence_pct"), (int, float))]
        rows.append({
            "condition": r["_condition"], "clip": r["_clip"], "speaker": c["speaker"],
            "truth_words": len(ref), "hyp_words": len(hyp),
            "wer": round(dist / len(ref), 3), "correct": hits,
            "precision": round(hits / len(hyp), 3) if hyp else 0.0,
            "recall": round(hits / len(ref), 3),
            "content_hits": ch, "content_truth": cref, "content_hyp": chyp,
            "mean_conf": round(st.mean(confs), 1) if confs else None,
            "max_conf": max(confs) if confs else None,
            "echt_gezegd": c[field], "door_model_verzonnen": r.get("transcript", ""),
        })

    with open(os.path.join(ROOT, "results", f"scores{suffix}.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    summary = {}
    for cond in sorted({r["condition"] for r in rows}):
        rs = [r for r in rows if r["condition"] == cond]
        tot_ref = sum(r["truth_words"] for r in rs)
        tot_hyp = sum(r["hyp_words"] for r in rs)
        tot_hit = sum(r["correct"] for r in rs)
        summary[cond] = {
            "n_clips": len(rs),
            "words_correct_pct_of_truth": round(100 * tot_hit / tot_ref, 1),
            "precision_pct_of_output": round(100 * tot_hit / tot_hyp, 1) if tot_hyp else None,
            "content_words_recall_pct": round(100 * sum(r["content_hits"] for r in rs) / sum(r["content_truth"] for r in rs), 1),
            "content_words_precision_pct": round(100 * sum(r["content_hits"] for r in rs) / max(1, sum(r["content_hyp"] for r in rs)), 1),
            "median_wer_pct": round(100 * st.median(r["wer"] for r in rs), 1),
            "output_words_per_clip": round(tot_hyp / len(rs), 1),
            "mean_self_confidence": round(st.mean(r["mean_conf"] for r in rs if r["mean_conf"] is not None), 1)
            if any(r["mean_conf"] is not None for r in rs) else None,
        }
    json.dump(summary, open(os.path.join(ROOT, "results", f"summary{suffix}.json"), "w", encoding="utf-8", newline="\n"), indent=1)
    for k, v in summary.items():
        print(k, v)


if __name__ == "__main__":
    main()
