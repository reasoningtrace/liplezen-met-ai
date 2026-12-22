"""Stap 1. Haalt twaalf vensters van 90 seconden op uit het Kamerdebat van 17 november 2026 (Debat Direct).

Gebruik: python scripts/download.py          (alles)
         python scripts/download.py jetten_a (alleen dit venster)
Schrijft raw/<id>.mp4 (met geluid) en raw/<id>.pdt.txt (de starttijd van beeld en geluid).

Let op: beeld en geluid zijn twee losse stromen en beginnen niet precies tegelijk. In raw/<id>.mp4 staan ze
allebei op nul. Het verschil staat in het .pdt.txt-bestand en wordt verrekend in transcribe.py.
"""
import datetime as dt
import os
import subprocess
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "https://livestreaming.b67v2.tweedekamer.nl/2026-11-17/plenairezaal"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw")

# id, spreker, partij, begin van het venster (Nederlandse tijd), seconden
WINDOWS = [
    ("paternotte_a", "Jan Paternotte", "D66", "2026-11-17T17:29:30", 90),
    ("paternotte_b", "Jan Paternotte", "D66", "2026-11-17T17:46:00", 90),
    ("brekelmans_a", "Ruben Brekelmans", "VVD", "2026-11-17T21:02:30", 90),
    ("brekelmans_b", "Ruben Brekelmans", "VVD", "2026-11-17T21:43:00", 90),
    ("bontenbal_a", "Henri Bontenbal", "CDA", "2026-11-17T22:38:00", 90),
    ("bontenbal_b", "Henri Bontenbal", "CDA", "2026-11-17T23:05:00", 90),
    ("jetten_a", "Rob Jetten", "D66, minister-president", "2026-11-17T23:17:30", 90),
    ("jetten_b", "Rob Jetten", "D66, minister-president", "2026-11-18T00:01:20", 90),
    ("yesilgoz_a", "Dilan Yesilgoz-Zegerius", "VVD, vicepremier", "2026-11-18T00:25:40", 90),
    ("yesilgoz_b", "Dilan Yesilgoz-Zegerius", "VVD, vicepremier", "2026-11-18T00:33:40", 90),
    ("klaver_a", "Jesse Klaver", "Pro", "2026-11-17T17:09:30", 90),
    ("wilders_a", "Geert Wilders", "PVV", "2026-11-17T19:03:00", 90),
]


def ts(s):
    return s + ".0000000+01:00"


def add_seconds(iso, sec):
    t = dt.datetime.fromisoformat(iso) + dt.timedelta(seconds=sec)
    return t.strftime("%Y-%m-%dT%H:%M:%S")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def grab_track(stream, start, end, out):
    q = urllib.parse.urlencode({"start": ts(start), "end": ts(end), "sourcetimestamps": 1, "returnType": "hls"})
    playlist = fetch(f"{BASE}/Stream({stream})/prog_index.m3u8?{q}").decode()
    init, segs, pdt = None, [], None
    for line in playlist.splitlines():
        if line.startswith("#EXT-X-MAP:"):
            init = line.split('URI="')[1].rstrip('"')
        elif line.startswith("#EXT-X-PROGRAM-DATE-TIME:") and pdt is None:
            pdt = line.split(":", 1)[1]
        elif line and not line.startswith("#"):
            segs.append(line)
    with open(out, "wb") as f:
        f.write(fetch(init))
        for s in segs:
            f.write(fetch(s))
    return pdt, len(segs)


def one(w):
    wid, _, _, start, dur = w
    final = os.path.join(RAW, f"{wid}.mp4")
    if os.path.exists(final):
        return f"{wid}: bestaat al"
    end = add_seconds(start, dur)
    v = os.path.join(RAW, f"{wid}.v.mp4")
    a = os.path.join(RAW, f"{wid}.a.mp4")
    pdt_v, nv = grab_track("05", start, end, v)
    pdt_a, na = grab_track("06", start, end, a)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a",
                    "-c", "copy", final], check=True)
    os.remove(v)
    os.remove(a)
    with open(os.path.join(RAW, f"{wid}.pdt.txt"), "w") as f:
        f.write(f"video_pdt={pdt_v}\naudio_pdt={pdt_a}\n")
    return f"{wid}: {nv} stukken beeld, {na} stukken geluid, begin {pdt_v}"


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    only = set(sys.argv[1:])
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(one, [w for w in WINDOWS if not only or w[0] in only]):
            print(r, flush=True)
