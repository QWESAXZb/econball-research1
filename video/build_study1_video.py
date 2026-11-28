"""Build the EconBall Study 1 TikTok video (1080x1920, 30 fps).

Every number shown or spoken is read from the project's results files:
  reports/04_main_table.csv  -> the five gap steps and N
  reports/04_caps.csv        -> the caps comparison (same rows with/without caps)
  data/clean/panel_player_season.csv + data/raw/players.csv.gz -> median caps

Voiceover: macOS `say` (voice Daniel). Sound effects are synthesised here (no samples).
Run from the repo root:  .venv/bin/python video/build_study1_video.py
"""
import math, re, subprocess, wave
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "video" / "out"
OUT.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SR = 1080, 1920, 30, 48000

# ----------------------------------------------------------------------------- numbers
main = pd.read_csv(ROOT / "reports/04_main_table.csv", index_col=0)
caps = pd.read_csv(ROOT / "reports/04_caps.csv", index_col=0)
pct = lambda s: float(str(s).rstrip("%"))
STEPS = [pct(v) for v in main.loc["English premium %"]]          # raw, age, perf, pos+season, club
N_MAIN = main.loc["N"].iloc[-1]                                   # "2,948"
CAPS_BEFORE = pct(caps.loc["English premium %", "A1: main, complete cases"])
CAPS_AFTER = pct(caps.loc["English premium %", "A3: + log(caps+1)"])
N_CAPS = caps.loc["N", "A3: + log(caps+1)"]

panel = pd.read_csv(ROOT / "data/clean/panel_player_season.csv")
caps_raw = pd.read_csv(ROOT / "data/raw/players.csv.gz", usecols=["player_id", "international_caps"])
s = panel[panel.minutes >= 500].merge(caps_raw, on="player_id", how="left").dropna(subset=["international_caps"])
MED = s.groupby("english").international_caps.median()
MED_ENG, MED_OTH = int(MED[1]), int(MED[0])
f1 = lambda x: f"{abs(x):.1f}"
print("steps", STEPS, "N", N_MAIN, "caps", CAPS_BEFORE, CAPS_AFTER, N_CAPS, "median caps", MED_ENG, MED_OTH)

# ----------------------------------------------------------------------------- script
# (scene, spoken text, caption text)
LINES = [
    ("hook", "Everyone says English footballers cost more.", "Everyone says English footballers cost more."),
    ("hook", "The data says the opposite.", "The data says the opposite."),
    ("data", "I took Transfermarkt values for Premier League players aged thirty or under, over ten seasons.",
     "Transfermarkt values · Premier League players aged 30 or under · 10 seasons"),
    ("chart", f"A straight comparison: English players are valued {f1(STEPS[0])} percent lower.",
     f"Straight comparison: English players valued {f1(STEPS[0])}% lower"),
    ("chart", f"But that's not fair yet. Compare players of the same age: still {f1(STEPS[1])} percent lower.",
     f"Not fair yet. Same age: still {f1(STEPS[1])}% lower"),
    ("chart", f"Same performance, and the gap grows, to {abs(STEPS[2]):g} percent, because English players actually play slightly better.",
     f"Same performance: the gap grows to {f1(STEPS[2])}%. English players actually play slightly better"),
    ("chart", f"Same position and season: {f1(STEPS[3])} percent.", f"Same position & season: {f1(STEPS[3])}%"),
    ("chart", f"And comparing players at the same club: {f1(STEPS[4])} percent lower.",
     f"Same club: {f1(STEPS[4])}% lower"),
    ("caps", f"Why? International caps. The typical English player has {MED_ENG}. The typical foreign player has {MED_OTH}. "
             "England's squad is just harder to get into.",
     f"Why? International caps. Typical English player: {MED_ENG}. Typical foreign player: {MED_OTH}. "
     "England's squad is harder to get into."),
    ("caps", "Compare players with similar caps, and the gap almost disappears.",
     "Compare players with similar caps: the gap almost disappears"),
    ("catch", "One catch: caps are measured today, not at the time of each valuation. So it's a clue, not proof.",
     "Catch: caps are measured today, not at each valuation. A clue, not proof."),
    ("end", "Full report: link in bio.", "Full report: link in bio"),
]
LABELS = {"hook": "", "data": "THE DATA", "chart": "THE RAW GAP", "caps": "THE REASON", "catch": "THE CATCH", "end": ""}

# ----------------------------------------------------------------------------- voiceover
VO = OUT / "vo"; VO.mkdir(exist_ok=True)
clips = []
for i, (_, spoken, _) in enumerate(LINES):
    aiff, wav = VO / f"l{i}.aiff", VO / f"l{i}.wav"
    subprocess.run(["say", "-v", "Daniel", "-r", "206", "-o", str(aiff), spoken], check=True)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(aiff), "-ar", str(SR), "-ac", "1", str(wav)], check=True)
    with wave.open(str(wav)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    clips.append(a)

# timeline: small gap inside a scene, bigger gap between scenes
t, starts, scene_start = 0.35, [], {}
for i, (scene, _, _) in enumerate(LINES):
    if i and scene != LINES[i - 1][0]:
        t += 0.45
    scene_start.setdefault(scene, t - (0 if i == 0 else 0.35))
    starts.append(t)
    t += len(clips[i]) / SR + 0.22
TOTAL = t + 2.2
scene_start["hook"] = 0.0
SCENES = list(dict.fromkeys(sc for sc, _, _ in LINES))
scene_end = {sc: (scene_start[SCENES[k + 1]] if k + 1 < len(SCENES) else TOTAL) for k, sc in enumerate(SCENES)}
L = lambda i: starts[i]                      # start time of line i
LD = lambda i: len(clips[i]) / SR            # duration of line i
print(f"total {TOTAL:.1f}s")

# event times
T_STRIKE = L(1)
T_STEP = [L(3), L(4) + 1.55, L(5), L(6), L(7)]
T_CAPS_ENG, T_CAPS_OTH = L(8) + 0.40 * LD(8), L(8) + 0.62 * LD(8)
T_CAPS_BAR = L(9)

# ----------------------------------------------------------------------------- audio
def env(n, a=0.01, r=0.2):
    x = np.ones(n); na, nr = int(a * SR), int(r * SR)
    x[:na] = np.linspace(0, 1, na); x[-nr:] *= np.linspace(1, 0, nr) ** 2
    return x

rng = np.random.default_rng(7)
def whoosh(d=0.45):
    n = int(d * SR); noise = rng.standard_normal(n)
    spec = np.fft.rfft(noise); f = np.fft.rfftfreq(n, 1 / SR)
    spec *= np.exp(-((f - 1400) / 1100) ** 2)                   # band-pass around 1.4 kHz
    x = np.fft.irfft(spec, n); x /= np.abs(x).max()
    shape = np.sin(np.linspace(0, math.pi, n)) ** 2
    return 0.5 * x * shape
def click():
    n = int(0.05 * SR); tt = np.arange(n) / SR
    return 0.6 * (np.sin(2 * math.pi * 2200 * tt) * np.exp(-tt * 90) + 0.4 * rng.standard_normal(n) * np.exp(-tt * 400))
def tick():
    n = int(0.025 * SR); tt = np.arange(n) / SR
    return 0.25 * np.sin(2 * math.pi * 1600 * tt) * np.exp(-tt * 160)
def pop():
    n = int(0.09 * SR); tt = np.arange(n) / SR
    return 0.5 * np.sin(2 * math.pi * (380 + 2600 * tt) * tt) * np.exp(-tt * 35)
def thud():
    n = int(0.35 * SR); tt = np.arange(n) / SR
    return 0.9 * np.sin(2 * math.pi * (110 - 120 * tt) * tt) * np.exp(-tt * 10)

audio = np.zeros(int((TOTAL + 0.5) * SR))
def put(x, at, gain=1.0):
    i = int(at * SR); audio[i:i + len(x)] += gain * x[: len(audio) - i]
for i, c in enumerate(clips):
    put(c, starts[i], 0.95)
for sc in SCENES[1:]:
    put(whoosh(), scene_start[sc] - 0.05, 0.45)
put(pop(), 0.12, 0.5); put(pop(), 0.22, 0.5)
put(thud(), T_STRIKE, 0.6)
for ts in T_STEP:
    put(click(), ts, 0.45)
put(pop(), T_CAPS_BAR + 0.1, 0.5)
COUNTERS = [(L(2) + 0.2, 1.6), (T_CAPS_ENG, 0.7), (T_CAPS_OTH, 0.9)]
for st, d in COUNTERS:
    for k in range(10):
        put(tick(), st + d * (1 - (1 - k / 10) ** 2), 0.5)
audio /= max(1.0, np.abs(audio).max() / 0.95)
with wave.open(str(OUT / "audio.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((audio * 32767).astype(np.int16).tobytes())

# ----------------------------------------------------------------------------- drawing helpers
BG = (11, 13, 16); INK = (236, 233, 224); MUTED = (128, 127, 122)
GOLD = (227, 180, 72); TEAL = (47, 196, 167); RED = (226, 96, 86)
FD = "/System/Library/Fonts/Supplemental/"
serif = lambda sz: ImageFont.truetype(FD + "STIXTwoText.ttf", sz)
serif_i = lambda sz: ImageFont.truetype(FD + "STIXTwoText-Italic.ttf", sz)
sans = lambda sz, idx=0: ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", sz, index=idx)
F = {"h1": serif(76), "h2": serif(58), "big": serif(190), "num": serif(64), "it": serif_i(50),
     "lab": sans(30, 2), "cap": sans(44, 5), "small": sans(32), "mid": sans(36, 5), "tiny": sans(26)}

def mix(c, a):
    a = max(0.0, min(1.0, a)); return tuple(int(BG[k] + (c[k] - BG[k]) * a) for k in range(3))
def clamp(x): return max(0.0, min(1.0, x))
def ease_out(p): p = clamp(p); return 1 - (1 - p) ** 3
def back(p):                                    # "swing": overshoot then settle
    p = clamp(p); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2
def appear(t, t0, d=0.45):                      # (alpha, y-offset) for a swing-in element
    p = (t - t0) / d
    return ease_out(p * 1.6), (1 - back(p)) * 70

def text(d, xy, s, font, col, a=1.0, anchor="mm"):
    if a > 0.01:
        d.text(xy, s, font=font, fill=mix(col, a), anchor=anchor)
def spaced(s): return "   ".join(" ".join(w) for w in s.split())
def wrap(s, font, width, d):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if d.textlength(trial, font=font) <= width: cur = trial
        else: lines.append(cur); cur = w_
    return lines + [cur]

def shirt(d, cx, cy, sz, col, a=1.0):
    pts = [(-.15, -.5), (-.45, -.42), (-.62, -.14), (-.43, -.03), (-.38, .5), (.38, .5), (.43, -.03),
           (.62, -.14), (.45, -.42), (.15, -.5), (.08, -.4), (0, -.37), (-.08, -.4)]
    d.polygon([(cx + x * sz, cy + y * sz) for x, y in pts], fill=mix(col, a))

def caption(d, t):
    for i, (_, _, cap) in enumerate(LINES):
        st, en = starts[i], starts[i] + LD(i)
        if st - 0.1 <= t <= en + 0.25:
            parts = re.split(r"(?<=[.?])\s+", cap) if len(cap) > 70 else [cap]
            weights = np.cumsum([len(p) for p in parts]) / sum(len(p) for p in parts)
            k = int(np.searchsorted(weights, clamp((t - st) / max(LD(i), 0.1)), side="right"))
            part = parts[min(k, len(parts) - 1)]
            a = min(ease_out((t - st + 0.1) / 0.2), ease_out((en + 0.25 - t) / 0.2))
            for j, ln in enumerate(wrap(part, F["cap"], 900, d)):
                text(d, (W / 2, 1590 + j * 58), ln, F["cap"], INK, a)
            return

# ----------------------------------------------------------------------------- scenes
def scene_hook(d, t):
    a, dy = appear(t, 0.05)
    text(d, (W / 2, 470 + dy), "English players", F["h1"], INK, a)
    text(d, (W / 2, 560 + dy), "cost more?", F["h1"], INK, a)
    a2, dy2 = appear(t, 0.12)
    shirt(d, 310, 960 + dy2, 250, GOLD, a2); shirt(d, 770, 960 + dy2, 250, TEAL, a2)
    text(d, (310, 1165), "English", F["small"], MUTED, a2); text(d, (770, 1165), "others", F["small"], MUTED, a2)
    a3, dy3 = appear(t, 0.2)
    text(d, (310, 780 + dy3), "£££", F["num"], GOLD, a3)
    if t >= T_STRIKE:
        p = ease_out((t - T_STRIKE) / 0.25)
        d.line([(240, 780), (240 + 140 * p, 780)], fill=RED, width=8)
        a4, dy4 = appear(t, T_STRIKE + 0.1)
        text(d, (W / 2, 1330 + dy4), "The data says", F["h2"], INK, a4)
        w_ = d.textlength("the opposite.", font=F["h2"])
        d.rounded_rectangle([W / 2 - w_ / 2 - 18, 1365 + dy4, W / 2 + w_ / 2 + 18, 1445 + dy4], 10, fill=mix((70, 56, 28), a4))
        text(d, (W / 2, 1405 + dy4), "the opposite.", F["h2"], GOLD, a4)

def counter(t, t0, dur, target):
    return int(round(target * ease_out((t - t0) / dur))) if t >= t0 else 0

def scene_data(d, t):
    t0 = COUNTERS[0][0]
    a, dy = appear(t, scene_start["data"] + 0.1)
    n = counter(t, t0, COUNTERS[0][1], int(str(N_MAIN).replace(",", "")))
    text(d, (W / 2, 760 + dy), f"{n:,}", F["big"], INK, a)
    text(d, (W / 2, 900 + dy), "player-seasons", F["it"], MUTED, a)
    for k, ln in enumerate(["Premier League", "aged 30 or under", "2016/17 – 2025/26", "Transfermarkt valuations"]):
        ak, dyk = appear(t, t0 + 0.35 + 0.3 * k)
        text(d, (W / 2, 1060 + 66 * k + dyk), ln, F["num"] if k == 0 else F["small"], INK if k == 0 else MUTED, ak)

SLOT_X = [150 + i * 195 for i in range(5)]
STEP_TITLE = ["Straight comparison", "Same age", "Same performance", "Same position & season", "Same club"]
SLOT_LAB = [["Straight", "gap"], ["Same", "age"], ["Same", "perform."], ["Same pos.", "& season"], ["Same", "club"]]
ZERO_Y, PX = 660, 42

def bar(d, x, val, col, a, w=120, label=None, label_col=INK):
    yb = ZERO_Y + abs(val) * PX
    if abs(val) > 0.05:
        d.rounded_rectangle([x - w / 2, ZERO_Y, x + w / 2, yb], 8, fill=mix(col, a))
    if label:
        text(d, (x, yb + 46), label, F["num"] if w > 150 else F["mid"], label_col, a)

def scene_chart(d, t):
    label = "THE RAW GAP" if t < L(4) else "MAKING IT FAIR"
    text(d, (W / 2, 260), spaced(label), F["lab"], MUTED, ease_out((t - scene_start["chart"]) / 0.4))
    a0 = ease_out((t - scene_start["chart"]) / 0.4)
    d.line([(70, ZERO_Y), (W - 70, ZERO_Y)], fill=mix(MUTED, a0), width=2)
    text(d, (70, ZERO_Y - 24), "0%", F["tiny"], MUTED, a0, anchor="lm")
    cur = max([k for k, ts in enumerate(T_STEP) if t >= ts], default=-1)
    for k in range(5):
        if t < T_STEP[k]:
            continue
        p = back((t - T_STEP[k]) / 0.5)
        start_val = STEPS[k - 1] if k else 0.0
        val = start_val + (STEPS[k] - start_val) * p
        on = k == cur
        x = SLOT_X[k] - (0 if k else 0)
        bar(d, x, val, GOLD, 1.0 if on else 0.35, label=f"{STEPS[k]:.1f}%", label_col=INK if on else MUTED)
        for j, ln in enumerate(SLOT_LAB[k]):
            text(d, (x, ZERO_Y - 104 + 40 * j), ln, F["small"], INK if on else MUTED, ease_out((t - T_STEP[k]) / 0.3))
    if cur >= 0:                                      # headline swings in on every switch
        a, dy = appear(t, T_STEP[cur], 0.4)
        text(d, (W / 2, 410 + dy), STEP_TITLE[cur], F["h2"], INK, a)
    if cur == 2:
        a, dy = appear(t, T_STEP[2] + 2.2)
        text(d, (W / 2, 1450 + dy), "English players play slightly better", F["it"], GOLD, a)

def scene_caps(d, t):
    st = scene_start["caps"]
    text(d, (W / 2, 260), spaced("THE REASON"), F["lab"], MUTED, ease_out((t - st) / 0.4))
    if t < T_CAPS_BAR - 0.2:
        a, dy = appear(t, st + 0.1)
        text(d, (W / 2, 400 + dy), "International caps", F["h1"], INK, a)
        text(d, (W / 2, 480 + dy), "(typical player)", F["it"], MUTED, a)
        shirt(d, 330, 820 + dy, 280, GOLD, a); shirt(d, 750, 820 + dy, 280, TEAL, a)
        text(d, (330, 1100 + dy), str(counter(t, T_CAPS_ENG, 0.7, MED_ENG)), F["big"], GOLD, a)
        text(d, (750, 1100 + dy), str(counter(t, T_CAPS_OTH, 0.9, MED_OTH)), F["big"], TEAL, a)
        text(d, (330, 1250 + dy), "English", F["small"], MUTED, a); text(d, (750, 1250 + dy), "others", F["small"], MUTED, a)
    else:
        a, dy = appear(t, T_CAPS_BAR - 0.15)
        text(d, (W / 2, 400 + dy), "Same players, similar caps", F["h2"], INK, a)
        text(d, (W / 2, 470 + dy), f"{N_CAPS} player-seasons", F["small"], MUTED, a)
        d.line([(200, ZERO_Y), (W - 200, ZERO_Y)], fill=mix(MUTED, a), width=2)
        p = back((t - T_CAPS_BAR - 0.6) / 0.8)
        val = CAPS_BEFORE + (CAPS_AFTER - CAPS_BEFORE) * p
        bar(d, W / 2, CAPS_BEFORE, GOLD, 0.25 * a, w=220)          # ghost of the "before" bar
        bar(d, W / 2, val, GOLD, a, w=220)
        text(d, (W / 2, ZERO_Y + abs(val) * PX + 70), f"{val:.1f}%", F["num"], INK, a)
        text(d, (W / 2, ZERO_Y + abs(CAPS_BEFORE) * PX + 60), f"before caps: {CAPS_BEFORE:.1f}%", F["small"], MUTED, a * ease_out((t - T_CAPS_BAR - 0.6) / 0.4))

def scene_catch(d, t):
    st = scene_start["catch"]
    text(d, (W / 2, 260), spaced("THE CATCH"), F["lab"], MUTED, ease_out((t - st) / 0.4))
    a, dy = appear(t, st + 0.15)
    text(d, (W / 2, 720 + dy), "Caps are a", F["h1"], INK, a)
    text(d, (W / 2, 810 + dy), "2026 snapshot", F["h1"], GOLD, a)
    a2, dy2 = appear(t, L(10) + 0.75 * LD(10))
    text(d, (W / 2, 1000 + dy2), "a clue, not proof.", F["it"], MUTED, a2)

def scene_endcard(d, t):
    st = scene_start["end"]
    a, dy = appear(t, st + 0.05)
    text(d, (W / 2, 740 + dy), "EconBall", F["big"], INK, a)
    text(d, (W / 2, 880 + dy), "Study 1 · Do English players cost more?", F["small"], MUTED, a)
    a2, dy2 = appear(t, st + 0.35)
    w_ = d.textlength("Full report: link in bio", font=F["h2"])
    d.rounded_rectangle([W / 2 - w_ / 2 - 24, 1030 + dy2, W / 2 + w_ / 2 + 24, 1120 + dy2], 12, fill=mix((70, 56, 28), a2))
    text(d, (W / 2, 1075 + dy2), "Full report: link in bio", F["h2"], GOLD, a2)

DRAW = {"hook": scene_hook, "data": scene_data, "chart": scene_chart, "caps": scene_caps, "catch": scene_catch, "end": scene_endcard}

def frame(t):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    sc = [s_ for s_ in SCENES if scene_start[s_] <= t][-1]
    DRAW[sc](d, t)
    out_a = clamp((scene_end[sc] - t) / 0.22) if sc != "end" else clamp((TOTAL - t) / 0.4)
    if out_a < 1:                                # fade the scene out before the switch
        img = Image.blend(Image.new("RGB", (W, H), BG), img, out_a); d = ImageDraw.Draw(img)
    caption(d, t)
    text(d, (W / 2, 1850), "EconBall", F["tiny"], MUTED, 0.6)
    return img

# ----------------------------------------------------------------------------- render
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--stills":     # quick preview frames
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(OUT / f"still_{ts:05.1f}.png")
        raise SystemExit
    dst = OUT / "study1_final.mp4"
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(OUT / "audio.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest", str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("wrote", dst)
