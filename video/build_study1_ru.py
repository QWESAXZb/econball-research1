"""EconBall Study 1 — Russian TikTok (12–16 audience), timed to the ElevenLabs "Ivan" voiceover.

Inputs (video/assets/, git-ignored):
  ivan_vo.mp3       ElevenLabs voiceover generated from the approved Russian script
  ivan_words.json   word timestamps of that file: [[start, end, word], ...] (from faster-whisper)
Numbers are read from reports/04_*.csv and data/clean/panel_player_season.csv.
Run from the repo root:  .venv/bin/python video/build_study1_ru.py   (add --stills t1 t2 ... for previews)
"""
import json, math, subprocess, sys, wave
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
ASSETS, OUT = ROOT / "video/assets", ROOT / "video/out"
OUT.mkdir(parents=True, exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS, SR = 1080, 1920, 30, 48000

# ----------------------------------------------------------------------------- numbers (from results files)
main = pd.read_csv(ROOT / "reports/04_main_table.csv", index_col=0)
caps = pd.read_csv(ROOT / "reports/04_caps.csv", index_col=0)
pct = lambda s: float(str(s).rstrip("%"))
STEPS = [pct(v) for v in main.loc["English premium %"]]
RAW, FAIR = STEPS[0], STEPS[-1]
N = int(str(main.loc["N"].iloc[-1]).replace(",", ""))
CAPS_BEFORE = pct(caps.loc["English premium %", "A1: main, complete cases"])
CAPS_AFTER = pct(caps.loc["English premium %", "A3: + log(caps+1)"])
panel = pd.read_csv(ROOT / "data/clean/panel_player_season.csv")
smp = panel[panel.minutes >= 500]
BPS_ENG, BPS_OTH = smp.groupby("english").bps_per_match.mean()[[1, 0]].round(1)
capr = pd.read_csv(ROOT / "data/raw/players.csv.gz", usecols=["player_id", "international_caps"])
med = smp.merge(capr, on="player_id").dropna(subset=["international_caps"]).groupby("english").international_caps.median()
CAP_ENG, CAP_OTH = int(med[1]), int(med[0])
ru = lambda x, d=1: f"{x:.{d}f}".replace(".", ",").replace("-", "−")
print("raw", RAW, "fair", FAIR, "N", N, "caps", CAPS_BEFORE, CAPS_AFTER, "bps", BPS_ENG, BPS_OTH, "med caps", CAP_ENG, CAP_OTH)

# ----------------------------------------------------------------------------- timing from the voiceover
WORDS = json.load(open(ASSETS / "ivan_words.json"))
ws = lambda i: WORDS[i][0]                    # start time of word i
we = lambda i: WORDS[i][1]
VO_END = we(len(WORDS) - 1)

# captions: (first word index, text, highlight)
CAPS = [(0, "ГОВОРЯТ,", 0), (1, "АНГЛИЙСКИЕ ФУТБОЛИСТЫ", 0), (3, "СТОЯТ ДОРОЖЕ ВСЕХ", 0), (6, "ЭТО МИФ", 1),
        (8, "Я ПРОВЕРИЛ", 0), (10, "ПОЧТИ 3 000 СЕЗОНОВ", 1), (13, "ИГРОКОВ АПЛ", 0), (15, "НА TRANSFERMARKT", 0),
        (18, "СРАВНИЛ ЧЕСТНО", 0), (20, "ТОТ ЖЕ ВОЗРАСТ", 0), (23, "ТА ЖЕ ПОЗИЦИЯ", 0), (26, "ТА ЖЕ ИГРА", 0),
        (29, "ТОТ ЖЕ КЛУБ", 0), (32, "И ЧТО?", 0), (34, "АНГЛИЧАНЕ СТОЯТ", 0), (36, "НА 8%", 1), (39, "ДЕШЕВЛЕ!", 1),
        (40, "ХОТЯ ИГРАЮТ", 0), (42, "ДАЖЕ ЧУТЬ ЛУЧШЕ", 1), (45, "СЕКРЕТ —", 0), (47, "СБОРНАЯ", 1),
        (48, "У ТИПИЧНОГО АНГЛИЧАНИНА", 0), (51, "11 МАТЧЕЙ", 1), (53, "ЗА СБОРНУЮ", 0), (55, "У ИНОСТРАНЦА", 0),
        (57, "36", 1), (58, "ПРОБИТЬСЯ В СБОРНУЮ", 0), (61, "АНГЛИИ", 0), (62, "ОЧЕНЬ СЛОЖНО", 1),
        (64, "УЧИТЫВАЕМ СБОРНУЮ", 0), (66, "И РАЗНИЦА", 0), (68, "ПОЧТИ ИСЧЕЗАЕТ", 1),
        (70, "ЭТО ПОДСКАЗКА,", 0), (72, "А НЕ ДОКАЗАТЕЛЬСТВО", 1)]
CAP_T = [ws(i) for i, _, _ in CAPS] + [VO_END + 0.3]

# scenes: (name, first word index); the end card starts after the voiceover
SCN = [("hook", 0), ("data", 8), ("fair", 18), ("result", 32), ("caps", 45), ("vanish", 64), ("clue", 70)]
SCN_T = {n: (0.0 if k == 0 else ws(i) - 0.15) for k, (n, i) in enumerate(SCN)}
SCN_T["end"] = VO_END + 0.35
TOTAL = SCN_T["end"] + 2.4
ORDER = [n for n, _ in SCN] + ["end"]
print(f"voiceover {VO_END:.2f}s, total {TOTAL:.2f}s")

# ----------------------------------------------------------------------------- audio: voiceover + synthesised effects
tmp = OUT / "ivan_48k.wav"
subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", str(ASSETS / "ivan_vo.mp3"), "-ar", str(SR), "-ac", "1", str(tmp)], check=True)
with wave.open(str(tmp)) as w_:
    vo = np.frombuffer(w_.readframes(w_.getnframes()), dtype=np.int16).astype(np.float32) / 32768
rng = np.random.default_rng(3)
def whoosh(d=0.35):
    n = int(d * SR); spec = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR)
    spec *= np.exp(-((f - 1600) / 1200) ** 2); x = np.fft.irfft(spec, n); x /= np.abs(x).max()
    return 0.5 * x * np.sin(np.linspace(0, math.pi, n)) ** 2
def click():
    n = int(0.05 * SR); t = np.arange(n) / SR
    return 0.6 * (np.sin(2 * math.pi * 2200 * t) * np.exp(-t * 90) + 0.4 * rng.standard_normal(n) * np.exp(-t * 400))
def tick():
    n = int(0.025 * SR); t = np.arange(n) / SR
    return 0.25 * np.sin(2 * math.pi * 1700 * t) * np.exp(-t * 160)
def pop():
    n = int(0.09 * SR); t = np.arange(n) / SR
    return 0.5 * np.sin(2 * math.pi * (380 + 2600 * t) * t) * np.exp(-t * 35)
def thud():
    n = int(0.4 * SR); t = np.arange(n) / SR
    return 1.0 * np.sin(2 * math.pi * (95 - 110 * t) * t) * np.exp(-t * 9)

audio = np.zeros(int((TOTAL + 0.5) * SR))
def put(x, at, g=1.0):
    i = int(at * SR); audio[i:i + len(x)] += g * x[: len(audio) - i]
put(vo, 0.0, 1.0)
for n in ORDER[1:]:
    put(whoosh(), SCN_T[n] - 0.05, 0.4)
T_STAMP, T_FAIR, T_BETTER = ws(6), ws(36), ws(40)
T_CAP1, T_CAP2, T_VANISH = ws(51), ws(57), ws(64)
T_TICKS = [ws(20), ws(23), ws(26), ws(29)]
put(pop(), 0.15, 0.5); put(thud(), T_STAMP, 0.7); put(thud(), T_FAIR, 0.6)
for t in T_TICKS: put(click(), t, 0.45)
for t in [T_BETTER, T_CAP1, T_CAP2, T_VANISH + 0.3]: put(pop(), t, 0.45)
for st, d in [(ws(10), 1.6), (T_CAP1, 0.6), (T_CAP2, 0.8)]:
    for k in range(10): put(tick(), st + d * (1 - (1 - k / 10) ** 2), 0.45)
put(pop(), SCN_T["end"] + 0.2, 0.5)
audio /= max(1.0, np.abs(audio).max() / 0.95)
with wave.open(str(OUT / "audio_ru.wav"), "wb") as w_:
    w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR)
    w_.writeframes((audio * 32767).astype(np.int16).tobytes())

# ----------------------------------------------------------------------------- drawing helpers
BG = (10, 18, 14); LINE = (26, 44, 34); INK = (245, 243, 236); MUTED = (140, 150, 144)
GOLD = (236, 186, 60); TEAL = (40, 200, 170); RED = (232, 72, 60); YEL = (255, 214, 64)
SUP = "/System/Library/Fonts/Supplemental/"
FONT_FILES = {8: SUP + "Impact.ttf", 2: SUP + "Arial Narrow Bold.ttf", 5: SUP + "Arial Narrow.ttf"}   # all have Cyrillic
_fc = {}
def font(sz, idx=8):
    k = (sz, idx)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONT_FILES[idx], sz)
    return _fc[k]
def fit(d, s, sz, maxw=1000, idx=8):          # shrink a caption until it fits the screen width
    while sz > 40 and d.textlength(s, font=font(sz, idx)) > maxw: sz -= 4
    return font(sz, idx)
def check(d, x, y, sz, col, a=1.0):           # tick mark drawn as a shape (no font has ✓ in Cyrillic sets)
    d.line([(x, y), (x + sz * 0.35, y + sz * 0.35), (x + sz, y - sz * 0.45)], fill=mix(col, a), width=max(6, int(sz * 0.16)), joint="curve")
def mix(c, a):
    a = max(0.0, min(1.0, a)); return tuple(int(BG[k] + (c[k] - BG[k]) * a) for k in range(3))
def clamp(x): return max(0.0, min(1.0, x))
def ease(p): p = clamp(p); return 1 - (1 - p) ** 3
def back(p):
    p = clamp(p); c1 = 1.9; return 1 + (c1 + 1) * (p - 1) ** 3 + c1 * (p - 1) ** 2
def text(d, xy, s, f, col, a=1.0, anchor="mm", stroke=0):
    if a > 0.01:
        d.text(xy, s, font=f, fill=mix(col, a), anchor=anchor, stroke_width=stroke, stroke_fill=mix((0, 0, 0), a))
def popsize(t, t0, base): return int(base * (1 + 0.35 * (1 - back((t - t0) / 0.28))))

def shirt(d, cx, cy, sz, col, a=1.0):
    pts = [(-.15, -.5), (-.45, -.42), (-.62, -.14), (-.43, -.03), (-.38, .5), (.38, .5), (.43, -.03),
           (.62, -.14), (.45, -.42), (.15, -.5), (.08, -.4), (0, -.37), (-.08, -.4)]
    d.polygon([(cx + x * sz, cy + y * sz) for x, y in pts], fill=mix(col, a))

def pitch(d, t):                                   # faint drifting pitch lines in the background
    y0 = 960 + 40 * math.sin(t * 0.4)
    d.ellipse([W / 2 - 230, y0 - 230, W / 2 + 230, y0 + 230], outline=LINE, width=4)
    d.line([(0, y0), (W, y0)], fill=LINE, width=4)
    d.rectangle([W / 2 - 330, -10, W / 2 + 330, 260], outline=LINE, width=4)
    d.rectangle([W / 2 - 330, H - 260, W / 2 + 330, H + 10], outline=LINE, width=4)

def vbar(d, x, y0, val, px, w, col, a=1.0):
    h = abs(val) * px
    if h > 1: d.rounded_rectangle([x - w / 2, y0, x + w / 2, y0 + h], 10, fill=mix(col, a))
    return y0 + h

# ----------------------------------------------------------------------------- scenes
def s_hook(d, t, img):
    a = ease(t / 0.2)
    shirt(d, 330, 820, 300, GOLD, a); shirt(d, 750, 820, 300, TEAL, a)
    text(d, (330, 1035), "АНГЛИЯ", font(44), MUTED, a); text(d, (750, 1035), "ДРУГИЕ", font(44), MUTED, a)
    for k in range(3):                              # a £ stack growing over the English kit
        ak = ease((t - 0.3 - 0.35 * k) / 0.25)
        text(d, (330, 600 - 70 * k), "£££", font(70), GOLD, ak)
    if t >= T_STAMP:                                # the МИФ stamp slams down
        p = (t - T_STAMP) / 0.22
        sc = 1 + 1.6 * (1 - ease(p))
        st = Image.new("RGBA", (640, 260), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle([10, 10, 630, 250], 26, outline=RED + (255,), width=18)
        sd.text((320, 136), "МИФ", font=font(190), fill=RED + (255,), anchor="mm")
        st = st.rotate(-12, expand=True, resample=Image.BICUBIC)
        st = st.resize((int(st.width * sc), int(st.height * sc)), Image.BICUBIC)
        st.putalpha(st.getchannel("A").point(lambda v: int(v * clamp(p * 3))))
        img.paste(st, (int(W / 2 - st.width / 2), int(760 - st.height / 2)), st)

def s_data(d, t, img):
    t0 = SCN_T["data"]; cols, sp, r = 52, 17, 6
    x0, y0 = (W - cols * sp) / 2, 470
    shown = int(N * ease((t - ws(10)) / 1.6)) if t >= ws(10) else 0
    for k in range(N):
        cx, cy = x0 + (k % cols) * sp, y0 + (k // cols) * sp
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD if k < shown else LINE)
    text(d, (W / 2, 330), f"{shown:,}".replace(",", " "), font(150), INK, ease((t - t0) / 0.2), stroke=4)
    text(d, (W / 2, 1490), "1 ТОЧКА = 1 СЕЗОН ИГРОКА", font(40, 2), MUTED, ease((t - ws(13)) / 0.3))

ZY = 640
def s_fair(d, t, img):
    t0 = SCN_T["fair"]
    a = ease((t - t0) / 0.25)
    text(d, (W / 2, 360), "ПРОСТО СРАВНИТЬ", font(56), MUTED, a)
    d.line([(160, ZY), (W - 160, ZY)], fill=mix(MUTED, a), width=3)
    hb = back((t - t0 - 0.1) / 0.5)
    vbar(d, W / 2, ZY, RAW * hb, 34, 260, GOLD, 0.55 * a)
    items = ["ВОЗРАСТ", "ПОЗИЦИЯ", "ИГРА", "КЛУБ"]
    for k, (lab, tk) in enumerate(zip(items, T_TICKS)):
        ak = ease((t - tk) / 0.2); y = 1130 + k * 78
        if ak > 0:
            text(d, (W / 2 - 30, y), lab, font(popsize(t, tk, 66)), INK, ak, anchor="rm")
            check(d, W / 2 + 10, y, popsize(t, tk, 52), TEAL, ak)

def s_result(d, t, img):
    t0 = SCN_T["result"]
    if t < ws(34):                                   # "И что?"
        text(d, (W / 2, 800), "?", font(popsize(t, t0 + 0.1, 420)), YEL, ease((t - t0) / 0.15), stroke=6)
        return
    if t < T_BETTER - 0.1:
        a = ease((t - ws(34)) / 0.2)
        text(d, (W / 2, 330), "ЧЕСТНОЕ СРАВНЕНИЕ", font(56), MUTED, a)
        d.line([(160, ZY - 120), (W - 160, ZY - 120)], fill=mix(MUTED, a), width=3)
        p = back((t - T_FAIR) / 0.45) if t >= T_FAIR else 0.0
        bottom = vbar(d, W / 2, ZY - 120, RAW + (FAIR - RAW) * p if t >= T_FAIR else RAW * a, 34, 300, GOLD, a)
        if t >= T_FAIR:
            text(d, (W / 2, bottom + 110), f"{ru(FAIR)}%", font(popsize(t, T_FAIR, 150)), YEL, 1.0, stroke=5)
        return
    a = ease((t - T_BETTER + 0.1) / 0.2)            # "хотя играют чуть лучше": average match rating
    text(d, (W / 2, 330), "СРЕДНИЙ РЕЙТИНГ ЗА МАТЧ", font(52), MUTED, a)
    base = 1150; px = 42
    for x, v, col, lab in [(360, BPS_ENG, GOLD, "АНГЛИЯ"), (720, BPS_OTH, TEAL, "ДРУГИЕ")]:
        h = v * px * back((t - T_BETTER) / 0.5)
        d.rounded_rectangle([x - 110, base - h, x + 110, base], 12, fill=mix(col, a))
        text(d, (x, base - h - 60), ru(v), font(80), INK, a, stroke=3)
        text(d, (x, base + 55), lab, font(44), MUTED, a)
    if t >= ws(42):
        text(d, (200, base - BPS_ENG * px - 60), "↑", font(popsize(t, ws(42), 110)), YEL, 1.0)

def s_caps(d, t, img):
    t0 = SCN_T["caps"]; a = ease((t - t0) / 0.25)
    text(d, (W / 2, 330), "МАТЧИ ЗА СБОРНУЮ", font(60), INK, a)
    text(d, (W / 2, 400), "(у типичного игрока)", font(40, 5), MUTED, a)
    mx = max(CAP_ENG, CAP_OTH); L = 640
    for y, v, col, lab, tt in [(640, CAP_ENG, GOLD, "АНГЛИЯ", T_CAP1), (960, CAP_OTH, TEAL, "ДРУГИЕ", T_CAP2)]:
        text(d, (160, y - 85), lab, font(44), MUTED, a, anchor="lm")
        d.rounded_rectangle([160, y - 45, 160 + L, y + 45], 14, fill=mix(LINE, a))
        if t >= tt:
            p = ease((t - tt) / 0.6); wv = L * v / mx * back((t - tt) / 0.6)
            d.rounded_rectangle([160, y - 45, 160 + max(20, wv), y + 45], 14, fill=col)
            text(d, (160 + L + 40, y), str(int(round(v * p))), font(popsize(t, tt, 110)), INK, 1.0, anchor="lm", stroke=3)
    if t >= ws(58):                                  # "пробиться очень сложно": 1 of many lines lit
        ak = ease((t - ws(58)) / 0.3)
        for k in range(12):
            x = 175 + k * 66
            shirt(d, x, 1180, 70, GOLD if k == 0 else (70, 64, 44), ak)
        text(d, (175, 1250), "В СБОРНОЙ", font(30), GOLD, ak, anchor="mm")

def s_vanish(d, t, img):
    t0 = SCN_T["vanish"]; a = ease((t - t0) / 0.25)
    text(d, (W / 2, 330), "С УЧЁТОМ СБОРНОЙ", font(60), INK, a)
    d.line([(160, ZY - 120), (W - 160, ZY - 120)], fill=mix(MUTED, a), width=3)
    vbar(d, W / 2, ZY - 120, CAPS_BEFORE, 60, 300, GOLD, 0.22 * a)
    p = back((t - T_VANISH - 0.3) / 0.7) if t >= T_VANISH + 0.3 else 0.0
    val = CAPS_BEFORE + (CAPS_AFTER - CAPS_BEFORE) * p
    bottom = vbar(d, W / 2, ZY - 120, val, 60, 300, GOLD, a)
    text(d, (W / 2, max(bottom, ZY - 120 + abs(CAPS_BEFORE) * 60) + 110), f"{ru(val)}%", font(130), YEL, a, stroke=5)
    if t >= ws(68):
        text(d, (W / 2, 1180), "≈ 0", font(popsize(t, ws(68), 120)), TEAL, 1.0, stroke=4)

def s_clue(d, t, img):
    t0 = SCN_T["clue"]; a = ease((t - t0) / 0.25)
    cx, cy, r = W / 2 - 40, 760, 170                  # magnifying glass
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=mix(INK, a), width=26)
    d.line([(cx + r * 0.72, cy + r * 0.72), (cx + r * 1.55, cy + r * 1.55)], fill=mix(INK, a), width=44)
    text(d, (cx, cy), "?", font(200), YEL, a)
    if t >= ws(72):
        text(d, (W / 2, 1180), "ПОДСКАЗКА ≠ ДОКАЗАТЕЛЬСТВО", fit(d, "ПОДСКАЗКА ≠ ДОКАЗАТЕЛЬСТВО", popsize(t, ws(72), 76)), INK, 1.0, stroke=3)

def s_end(d, t, img):
    t0 = SCN_T["end"]; a = ease((t - t0) / 0.25)
    shirt(d, W / 2, 640, 260, GOLD, a)
    text(d, (W / 2, 900), "ECONBALL", font(popsize(t, t0, 170)), INK, a, stroke=4)
    pulse = 1 + 0.06 * math.sin((t - t0) * 7)
    bw, bh = 300 * pulse, 70 * pulse
    if t >= t0 + 0.3:
        d.rounded_rectangle([W / 2 - bw, 1130 - bh, W / 2 + bw, 1130 + bh], 40, fill=RED)
        text(d, (W / 2, 1130), "ПОДПИШИСЬ", font(76), INK, 1.0)
    text(d, (W / 2, 1300), "больше футбола в цифрах", font(44, 5), MUTED, ease((t - t0 - 0.5) / 0.3))

DRAW = {"hook": s_hook, "data": s_data, "fair": s_fair, "result": s_result, "caps": s_caps,
        "vanish": s_vanish, "clue": s_clue, "end": s_end}

def caption(d, t):
    for k, (i, txt, hi) in enumerate(CAPS):
        if CAP_T[k] <= t < CAP_T[k + 1]:
            sz = popsize(t, CAP_T[k], 112)
            text(d, (W / 2, 1640), txt, fit(d, txt, sz), YEL if hi else INK, 1.0, stroke=8)
            return

def frame(t):
    img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)
    pitch(d, t)
    sc = [n for n in ORDER if SCN_T[n] <= t][-1]
    k = ORDER.index(sc)
    nxt = SCN_T[ORDER[k + 1]] if k + 1 < len(ORDER) else TOTAL
    layer = Image.new("RGB", (W, H), BG); ld = ImageDraw.Draw(layer); pitch(ld, t)
    DRAW[sc](ld, t, layer)
    p_in = ease((t - SCN_T[sc]) / 0.22) if sc != "hook" else 1.0       # "switch": slide in from the right
    out = clamp((nxt - t) / 0.15) if sc != "end" else clamp((TOTAL - t) / 0.3)
    dx = int((1 - p_in) * 160)
    img.paste(Image.blend(img, layer.transform(img.size, Image.AFFINE, (1, 0, -dx, 0, 1, 0), fillcolor=BG), min(p_in, out)))
    d = ImageDraw.Draw(img)
    caption(d, t)
    return img

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--stills":
        for ts in [float(x) for x in sys.argv[2:]]:
            frame(ts).save(OUT / f"ru_still_{ts:05.1f}.png")
        raise SystemExit
    dst = OUT / "study1_ru.mp4"
    cmd = [FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", str(OUT / "audio_ru.wav"), "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-shortest", str(dst)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(int(TOTAL * FPS)):
        p.stdin.write(frame(k / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("wrote", dst)
