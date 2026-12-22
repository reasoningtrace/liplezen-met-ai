"""Stap 2. Knipt uit raw/ de elf fragmenten van 12 seconden en maakt de beelden die het model kreeg.

Gebruik: python scripts/cut_clips.py            (alles)
         python scripts/cut_clips.py jetten_a   (alleen dit fragment)
Leest de vaste begintijden en gezichtsposities uit data/fragmenten.json en schrijft per fragment in clips/<id>/:
  silent.mp4           12 seconden zonder geluid
  grids/grid_01..06    150 uitsneden van het gezicht (12,5 per seconde, 224x224), in zes rasters van 5x5
  context_frame.jpg    een volledig beeld, alleen gebruikt in de proeven met context
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIPLEN = 12.0


def cut(c):
    src = os.path.join(ROOT, "raw", f"{c['id']}.mp4")
    d = os.path.join(ROOT, "clips", c["id"])
    os.makedirs(os.path.join(d, "grids"), exist_ok=True)
    silent = os.path.join(d, "silent.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(c["start"]), "-i", src, "-t", str(CLIPLEN),
                    "-an", "-c:v", "libx264", "-crf", "18", silent], check=True)
    fx, fy, fw = (c["gezicht"][k] for k in ("midden_x", "midden_y", "breedte"))
    half = int(fw * 0.85)
    y0, y1 = int(fy - half * 0.8), int(fy + half * 1.2)
    x0, x1 = int(fx - half), int(fx + half)
    cap = cv2.VideoCapture(silent)
    frames, i = [], 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        if i % 2 == 0:  # 25 beelden per seconde wordt 12,5
            crop = fr[max(0, y0):y1, max(0, x0):x1]
            frames.append(cv2.resize(crop, (224, 224), interpolation=cv2.INTER_CUBIC))
        i += 1
    for g in range(0, len(frames), 25):
        chunk = frames[g:g + 25]
        while len(chunk) < 25:
            chunk.append(np.zeros_like(frames[0]))
        img = np.vstack([np.hstack(chunk[r * 5:(r + 1) * 5]) for r in range(5)])
        cv2.imwrite(os.path.join(d, "grids", f"grid_{g // 25 + 1:02d}.png"), img)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", "6", "-i", silent, "-frames:v", "1",
                    os.path.join(d, "context_frame.jpg")], check=True)
    return len(frames)


if __name__ == "__main__":
    only = set(sys.argv[1:])
    for c in json.load(open(os.path.join(ROOT, "data", "fragmenten.json"), encoding="utf-8")):
        if not only or c["id"] in only:
            print(c["id"], cut(c), "uitsneden", flush=True)
