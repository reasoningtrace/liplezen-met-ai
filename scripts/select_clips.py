"""Extra. Zo zijn de fragmenten gekozen: per venster de beste 12 seconden met een groot gezicht en veel spraak.

Volgorde: download.py, transcribe.py, select_clips.py. Schrijft work/gezichten.json en work/keuze.json.
Verandert niets aan data/fragmenten.json. Omdat transcribe.py de woordtijden nu gelijkzet met het beeld,
kan de keuze iets afwijken van de elf vaste fragmenten.
Bij wilders_a raakte de gezichtsdetectie in de war door andere camerabeelden; dat begin is op het oog gekozen.
"""
import glob
import json
import os

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "work")
CLIPLEN = 12.0
MANUAL = {"wilders_a": 66.0}


def detect(path):
    """Vijf keer per seconde: waar staan grote gezichten van voren?"""
    casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    step, i, rows = int(round(fps / 5)), 0, []
    while cap.grab():
        if i % step == 0:
            _, fr = cap.retrieve()
            g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
            fs = casc.detectMultiScale(g, scaleFactor=1.1, minNeighbors=6, minSize=(70, 70))
            rows.append({"t": round(i / fps, 2), "faces": sorted([list(map(int, x)) for x in fs], key=lambda b: -b[2])[:3]})
        i += 1
    return rows


def dominant(r, minw):
    f = r["faces"]
    return bool(f) and f[0][2] >= minw and (len(f) == 1 or f[1][2] < 0.6 * f[0][2])


def choose(rows, words):
    best = None
    for minw in (90, 70):
        if best:
            break
        for start in np.arange(2.0, 90 - CLIPLEN - 1, 0.5):
            sel = [r for r in rows if start <= r["t"] < start + CLIPLEN]
            if not sel:
                continue
            ok = [r for r in sel if dominant(r, minw)]
            frac = len(ok) / len(sel)
            xs = [r["faces"][0][0] + r["faces"][0][2] / 2 for r in ok]
            stable = (max(xs) - min(xs) < 400) if xs else False  # geen wissel naar een andere camera
            nw = sum(1 for w in words if start + 0.3 <= w["s"] and w["e"] <= start + CLIPLEN - 0.3)
            if frac >= 0.9 and stable and nw >= 20 and (not best or nw + 20 * frac > best[0]):
                best = (nw + 20 * frac, float(start))
    return best[1] if best else None


if __name__ == "__main__":
    os.makedirs(WORK, exist_ok=True)
    cache = os.path.join(WORK, "gezichten.json")
    faces = json.load(open(cache)) if os.path.exists(cache) else {}
    keuze = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "raw", "*.mp4"))):
        wid = os.path.basename(f)[:-4]
        if wid not in faces:
            faces[wid] = detect(f)
        words = json.load(open(os.path.join(WORK, "whisper", f"{wid}.json"), encoding="utf-8"))["words"]
        keuze[wid] = MANUAL.get(wid, choose(faces[wid], words))
        print(wid, "begin", keuze[wid] if keuze[wid] is not None else "geen geschikt stuk gevonden", flush=True)
    json.dump(faces, open(cache, "w"))
    json.dump(keuze, open(os.path.join(WORK, "keuze.json"), "w"), indent=1)
