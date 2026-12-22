"""Extra. Schrijft uit wat er echt is gezegd: Whisper large-v3-turbo op het geluid, met een tijd per woord.

Alleen nodig als je zelf fragmenten kiest; de echte tekst van de elf fragmenten staat in data/fragmenten.json.
De woordtijden worden omgerekend naar de tijd van het beeld (zie download.py). In de oorspronkelijke proef
gebeurde dat niet; zie "De tijdverschuiving" in de README.
"""
import datetime as dt
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def audio_offset(wid):
    """Hoeveel seconden het geluid later begint dan het beeld (negatief: eerder)."""
    lines = open(os.path.join(ROOT, "raw", f"{wid}.pdt.txt")).read().split()
    t = {k: dt.datetime.fromisoformat(v.replace("Z", "+00:00")) for k, v in (x.split("=") for x in lines)}
    return (t["audio_pdt"] - t["video_pdt"]).total_seconds()


if __name__ == "__main__":
    import torch
    import whisper
    os.makedirs(os.path.join(ROOT, "work", "whisper"), exist_ok=True)
    model = whisper.load_model("large-v3-turbo", device="cuda" if torch.cuda.is_available() else "cpu")
    for f in sorted(glob.glob(os.path.join(ROOT, "raw", "*.mp4"))):
        wid = os.path.basename(f)[:-4]
        out = os.path.join(ROOT, "work", "whisper", f"{wid}.json")
        if os.path.exists(out):
            continue
        off = audio_offset(wid)
        r = model.transcribe(f, language="nl", word_timestamps=True, condition_on_previous_text=False)
        words = [{"w": w["word"].strip(), "s": round(w["start"] + off, 2), "e": round(w["end"] + off, 2)}
                 for seg in r["segments"] for w in seg.get("words", [])]
        with open(out, "w", encoding="utf-8") as h:
            json.dump({"text": r["text"].strip(), "words": words}, h, ensure_ascii=False, indent=1)
        print(wid, len(words), "woorden", flush=True)
