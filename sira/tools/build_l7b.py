"""Sira, madrasa, lesson 1 — full visual track (timed to the script, voice added later)."""
import subprocess, glob, os, sys, json, re, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx4 as g, sounds

U = "/mnt/user-data/uploads"
VER = sys.argv[1]
OUT = f"/home/claude/v7/{VER}"; P = "/home/claude/v7/pre"; G = f"{OUT}/g"; A = f"{OUT}/a"
for d in (OUT, P, G, A): os.makedirs(d, exist_ok=True)
X = 1.4       # crossfade
CPS = 14.6    # voice speed, chars per second (measured on Ekaterina, v3)
FPS = 30
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS)]
LOOK = "scale=1920:1080:flags=lanczos,unsharp=5:5:0.55:5:5:0.0,eq=contrast=1.03:saturation=1.05,noise=alls=3:allf=t"

def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def src(name, k=0): return sorted(glob.glob(f"{U}/*-{name}.MP4"))[k]

# ---------- paragraph timing from the voice ----------
paras = json.load(open("/home/claude/v7/l7_paras.json"))
VDIR = f"/home/claude/markaz-alhusna.github.io/sira/assets/voice/l07_{VER}"
vparts = json.load(open(f"/home/claude/markaz-alhusna.github.io/sira/l07_{VER}.json"))["parts"]
VFILE = {int(p["id"][1:]): f"{VDIR}/part{k}.mp3" for k, p in enumerate(vparts)}
for i, (_, t) in enumerate(paras):
    if t.startswith("@AYAH"):
        ids = t.split()[1:]; Q = "/home/claude/markaz-alhusna.github.io/sira/assets/quran"
        qf = f"{Q}/{'_'.join(ids)}.mp3"
        if not os.path.exists(qf): ff("-i", "concat:" + "|".join(f"{Q}/{x}.mp3" for x in ids), "-c", "copy", qf)
        VFILE[i] = qf
SC = 1 / 1.12   # no final speed-up (Quran recitation must keep its tempo); girls' voice parts are sped up 1.12x individually
if VER == "girls":
    os.makedirs(f"{OUT}/vs", exist_ok=True)
    for i, f in list(VFILE.items()):
        if "/quran/" in f: continue
        o = f"{OUT}/vs/{os.path.basename(f)}"
        if not os.path.exists(o): ff("-i", f, "-af", "atempo=1.12", "-c:a", "libmp3lame", "-b:a", "192k", o)
        VFILE[i] = o
# ---- 25.12: spoken «Итоги урока.» before the summary ----
def _cat(parts, out):
    if os.path.exists(out): return out
    ins, fc, labs = [], [], []
    for j, p in enumerate(parts):
        if isinstance(p, float): ins += ["-f", "lavfi", "-t", f"{p}", "-i", "anullsrc=r=44100:cl=mono"]
        else: ins += ["-i", p]
        fc.append(f"[{j}:a]aresample=44100,aformat=channel_layouts=mono[c{j}]"); labs.append(f"[c{j}]")
    ff(*ins, "-filter_complex", ";".join(fc) + ";" + "".join(labs) + f"concat=n={len(parts)}:v=0:a=1", "-c:a", "libmp3lame", "-b:a", "192k", out)
    return out
_FX = "/home/claude/markaz-alhusna.github.io/sira/assets/fix/hajar"
_ito = f"{_FX}/{VER[0]}_itogi.mp3"
if VER == "girls":
    _o = f"{OUT}/vs/itogi.mp3"
    if not os.path.exists(_o): ff("-i", _ito, "-af", "atempo=1.12", "-c:a", "libmp3lame", "-b:a", "192k", _o)
    _ito = _o
VFILE[16] = _cat([_ito, 0.45, VFILE[16]], f"{OUT}/cat_itogi.mp3")
HOLD = {k: v * SC for k, v in {0: 2.0, 4: 1.5, 5: 1.0, 8: 1.5, 15: 6.0, 18: 1.0, 19: 1.0, 21: 7.0}.items()}
GAP = 0.6 * SC
def vd(i): return dur(VFILE[i]) if i in VFILE else 0.8
def pdur(i): return vd(i) + GAP + HOLD.get(i, 0)
def span(a, b): return sum(pdur(i) for i in range(a, b + 1))

# ---------- clip preparation: trim edges, smooth slow-motion (motion interpolation), 1080p look ----------
def prep(name, k=0, slot=10.0, reverse=False):
    s = src(name, k); L = dur(s) - 0.6
    f = max(1.0, min(2.2, slot / L))
    key = hashlib.md5(f"{s}{f:.2f}{reverse}".encode()).hexdigest()[:8]
    out = f"{P}/{name}_{k}_{key}.mp4"
    if not os.path.exists(out):
        rv = "reverse," if reverse else ""
        ff("-ss", "0.3", "-t", f"{L:.2f}", "-i", s, "-vf",
           f"{rv}setpts={f:.3f}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,{LOOK}",
           "-an", *ENC, out)
    return out

def still(name, t, k=0):
    p = f"{P}/{name}_{k}_{t}.png"
    if not os.path.exists(p): ff("-ss", str(t), "-i", src(name, k), "-frames:v", "1", "-vf", "scale=2880:1620:flags=lanczos", p)
    return p

# ---------- timeline ----------
LEAD = 1.5
T = []
def add(d, kind, **kw): T.append(dict(d=d, kind=kind, **kw))
add(LEAD + span(0, 1), "clip", n="U7_03", title=("СИРА · УРОК 7", "Курайшиты и первые идолы", ""), snd="wind:0.35")
add(pdur(2), "clip", n="B13", snd="wind:0.3")
add(pdur(3), "clip", n="U7_03", reverse=True, section=("ЧАСТЬ 1", "Род курайшитов"), snd="wind:0.35")
add(pdur(4), "card", bg="U7_01", card=("list", "ПОЧЁТНЫЕ ДЕЛА В РУКАХ КУСАЙЯ", [
    "Ключи Каабы и служба при ней",
    "Поить паломников водой Замзам",
    "Рифада — угощение паломников",
    "Дом совета",
    "Знамя на войне"]), snd="room:0.3")
add(pdur(5), "clip", n="U7_02", term=("Абд аль-Мутталиб", "Дедушка Пророка ﷺ. Запомните это имя."), snd="room:0.35")
add(pdur(6), "clip", n="U7_04", snd="room:0.35")
add(pdur(7), "clip", n="B26", snd="wind:0.3")
add(pdur(8), "clip", n="B15", feature=(360, "идолов в Каабе — откуда они?"), flabel="ВОПРОС", snd="night:0.3")
add(pdur(9), "clip", n="U7_06", section=("ЧАСТЬ 2", "Появление идолопоклонства в Мекке"), snd="wind:0.4")
add(pdur(10), "clip", n="U7_07", snd="night:0.35")
add(pdur(11), "clip", n="B28", snd="wind:0.35")
add(pdur(12), "clip", n="U7_05", snd="wind:0.35")
add(pdur(13), "clip", n="B18", snd="night:0.3")
add(pdur(14), "clip", n="B14", snd="wind:0.3")
add(pdur(15), "card", bg="B29", card=("question", "Как вы думаете, почему никто не остановил Амра, когда он привёз первых идолов? Ведь все знали религию Ибрахима."), snd="night:0.25")
add(span(16, 18), "card", bg="U7_03", card=("list", "ИТОГИ УРОКА", [
    "Дуа Ибрахима было принято: из его потомства вырос целый народ.",
    "Не всё, что делают люди вокруг, нужно повторять. Сначала узнаём, что сказал Аллах и Его Посланник ﷺ.",
    "Многобожие начинается с малого. Всякое поклонение мы отдаём только Аллаху."]), snd="wind:0.25")
add(pdur(19), "clip", n="U7_06", reverse=True, snd="wind:0.35")
add(span(20, 21), "clip", n="B27", end=("В СЛЕДУЮЩЕМ УРОКЕ", "Год слона", "Ассаляму алейкум ва рахматуллахи ва баракятух"), snd="night:0.3")

g.badge(f"{G}/badge.png")
starts, t0 = [], 0.0
for s in T: starts.append(t0); t0 += s["d"]
TOTAL = t0
segs = []
ONLY = [int(x) for x in os.environ.get("ONLY", "").split(",") if x]
if ONLY: OUT_SEG = f"{OUT}/patch"; os.makedirs(OUT_SEG, exist_ok=True)
else: OUT_SEG = OUT
for i, s in enumerate(T):
    if ONLY and i not in ONLY: continue
    L = s["d"] + (X if i < len(T) - 1 else 0)
    out = f"{OUT_SEG}/seg{i:02d}.mp4"; ins, fc = [], []
    if os.path.exists(out) and os.path.exists(f"{A}/amb{i:02d}.wav") and dur(out) > L - 0.2:
        segs.append(out); continue
    if s["kind"] in ("clip", "card"):
        name = s.get("n") or s["bg"]; k = s.get("k", 0)
        c = prep(name, k, L, s.get("reverse", False)); cd = dur(c)
        reps = int(L // cd) + 1
        if reps == 1:
            ins += ["-i", c]; base = "[0:v]null"
        else:
            r = prep_rev = f"{c[:-4]}_rev.mp4"
            if not os.path.exists(r): ff("-i", c, "-vf", "reverse", "-an", *ENC, r)
            seq = [c if j % 2 == 0 else r for j in range(reps)]
            for p in seq: ins += ["-i", p]
            base = "".join(f"[{j}:v]" for j in range(reps)) + f"concat=n={reps}:v=1:a=0"
        nin = reps + 1
        nf = int(L * FPS) + 2
        zin = (i % 2 == 0)
        z = f"1.0+0.06*on/{nf}" if zin else f"1.06-0.06*on/{nf}"
        zoom = f",zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS}"
        post = (",gblur=sigma=12,eq=brightness=-0.05:saturation=0.85" if s["kind"] == "card" else "") + zoom
        fc.append(f"{base}{post},trim=duration={L:.3f},setpts=PTS-STARTPTS,format=rgba[bz]")
        pi = reps; ins += ["-stream_loop", "-1", "-i", "/home/claude/v/particles.mp4"]
        op = 0.55 if s["kind"] == "card" else 0.3
        fc.append(f"color=c=0xF3E6C8:s=1920x1080:r={FPS}:d={L:.3f}[pc];[{pi}:v]scale=1920:1080,format=gray,trim=duration={L:.3f},setpts=PTS-STARTPTS,lutyuv=y='val*{op}'[pa];[pc][pa]alphamerge[pt];[bz][pt]overlay=0:0:shortest=1,format=rgba[b0]")
    else:
        p = still(s["n"], s["t"]); frames = int(L * FPS) + 2
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{L:.3f}", "-i", p]
        fc.append(f"[0:v]zoompan=z='1.0+0.07*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps={FPS},"
                  f"unsharp=5:5:0.4:5:5:0.0,noise=alls=3:allf=t,trim=duration={L:.3f},format=rgba[b0]")
        nin = 1
    ovs = []
    def png(tag): return f"{G}/{tag}{i:02d}.png"
    if s.get("title"): g.title_card(png("t"), *s["title"]); ovs.append((png("t"), 0.5, L - 2.2))
    if s.get("section"): g.section_card(png("s"), *s["section"]); ovs.append((png("s"), 0.6, min(L - 1.5, 6.5)))
    if s.get("feature"): g.feature_card(png("f"), *s["feature"], s.get("flabel", "ОСОБЕННОСТЬ СИРЫ")); ovs.append((png("f"), 0.6, L - 1.6))
    if s.get("term"): g.term_card(png("m"), *s["term"]); ovs.append((png("m"), 0.6, L - 1.6))
    if s.get("end"): g.end_card(png("e"), *s["end"]); ovs.append((png("e"), 0.8, 999))
    if s.get("card"):
        kind, *args = s["card"]
        {"quote": g.quote_card, "question": g.question_card, "dua": g.dua_card, "list": g.list_card}[kind](png("k"), *args)
        ovs.append((png("k"), 0.4, 999))
    k = 0
    slide = {pp: not (s.get("card") and pp.endswith(f"k{i:02d}.png")) for pp, _, _ in ovs}
    for j, (pp, st, en) in enumerate(ovs):
        idx = nin + j
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{L:.3f}", "-i", pp]
        fo = f",fade=t=out:st={en:.2f}:d=0.9:alpha=1" if en < L else ""
        fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={st}:d=0.9:alpha=1{fo}[o{j}]")
        yexp = f"'if(lt(t,{st}),28,max(0,28*(1-(t-{st})/1.2)))'" if slide[pp] else "0"
        fc.append(f"[b{k}][o{j}]overlay=x=0:y={yexp}:eval=frame[b{k+1}]"); k += 1
    bi = nin + len(ovs)
    ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{L:.3f}", "-i", f"{G}/badge.png"]
    fc.append(f"[b{k}][{bi}:v]overlay=0:0,fps={FPS},format=yuv420p[v]")
    ff(*ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-an", "-t", f"{L:.3f}", *ENC, out)
    sounds.make(s["snd"], L, f"{A}/amb{i:02d}.wav")
    segs.append(out); print(i, s["kind"], s.get("n") or s.get("bg"), round(L, 1), flush=True)

if ONLY:
    # 25.12 fix: segments from 28 on re-rendered with the right paragraph mapping; head kept from the delivered video
    json.dump({"starts": starts, "durs": [s["d"] for s in T], "total": TOTAL}, open(f"{OUT}/timeline.json", "w"))
    F0 = ONLY[0]; final = f"/home/claude/v/Сира_мадраса_урок07_{'девочки' if VER == 'girls' else 'мальчики'}.mp4"
    old = f"{OUT}/old_final.mp4"
    if not os.path.exists(old): os.rename(final, old)
    ins, fc, last = [], [], "1:v"
    ins += ["-i", old]
    for j, i in enumerate(ONLY): ins += ["-i", f"{OUT_SEG}/seg{i:02d}.mp4"]
    for j in range(1, len(ONLY)):
        off = starts[ONLY[j]] - starts[F0]
        fc.append(f"[{last}][{j+1}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[x{j}]"); last = f"x{j}"
    cut = starts[F0] + X
    fc.append(f"[{last}]trim=start={X},setpts=PTS-STARTPTS,fade=t=out:st={TOTAL-cut-2:.3f}:d=2[nw]")
    fc.append(f"[0:v]trim=end={cut:.3f},setpts=PTS-STARTPTS,fps={FPS}[hd]")
    fc.append("[hd][nw]concat=n=2:v=1:a=0,format=yuv420p[v]")
    ff(*ins, "-filter_complex", ";".join(fc), "-map", "[v]", *ENC, f"{OUT}/video.mp4")
    ins, fc, labs = [], [], []
    for i2, st in enumerate(starts):
        ins += ["-i", f"{A}/amb{i2:02d}.wav"]; ms = int(st * 1000)
        fc.append(f"[{i2}:a]adelay={ms}|{ms}[a{i2}]"); labs.append(f"[a{i2}]")
    fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0,volume=0.6[amb]")
    vlabs = []; t = LEAD; n0 = len(starts)
    for i2 in range(len(paras)):
        if i2 in VFILE:
            ins += ["-i", VFILE[i2]]; ms = int(t * 1000); j = n0 + len(vlabs)
            fc.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5,adelay={ms}|{ms}[v{i2}]"); vlabs.append(f"[v{i2}]")
        t += pdur(i2)
    fc.append(f"{''.join(vlabs)}amix=inputs={len(vlabs)}:normalize=0[voice]")
    fc.append(f"[voice][amb]amix=inputs=2:normalize=0,apad,atrim=0:{TOTAL:.3f},afade=t=out:st={TOTAL-2:.3f}:d=2[aout]")
    ff(*ins, "-filter_complex", ";".join(fc), "-map", "[aout]", "-ar", "48000", f"{OUT}/audio.wav")
    ff("-i", f"{OUT}/video.mp4", "-i", f"{OUT}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
    print("fixed", final, round(TOTAL, 1)); sys.exit(0)
json.dump({"starts": starts, "durs": [s["d"] for s in T], "total": TOTAL}, open(f"{OUT}/timeline.json", "w"))
# ---- video join in chunks (memory-safe) ----
CH = 6
chunks = []
for a in range(0, len(segs), CH):
    b = min(a + CH, len(segs)) - 1
    out = f"{OUT}/chunk{a:02d}.mp4"
    ins, fc, last = [], [], "0:v"
    for p in segs[a:b + 1]: ins += ["-i", p]
    for j in range(1, b - a + 1):
        off = starts[a + j] - starts[a]
        fc.append(f"[{last}][{j}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[x{j}]"); last = f"x{j}"
    fc.append(f"[{last}]null[v]")
    ff(*ins, "-filter_complex", ";".join(fc), "-map", "[v]", *ENC, out)
    chunks.append((a, out))
ins, fc, last = [], [], "0:v"
for _, p in chunks: ins += ["-i", p]
for j in range(1, len(chunks)):
    fc.append(f"[{last}][{j}:v]xfade=transition=fade:duration={X}:offset={starts[chunks[j][0]]:.3f}[y{j}]"); last = f"y{j}"
fc.append(f"[{last}]fade=t=in:st=0:d=1.2,fade=t=out:st={TOTAL-2:.3f}:d=2[v]")
ff(*ins, "-filter_complex", ";".join(fc), "-map", "[v]", *ENC, f"{OUT}/video.mp4")
# ---- audio ----
ins, fc, labs = [], [], []
for i2, st in enumerate(starts):
    ins += ["-i", f"{A}/amb{i2:02d}.wav"]; ms = int(st * 1000)
    fc.append(f"[{i2}:a]adelay={ms}|{ms}[a{i2}]"); labs.append(f"[a{i2}]")
fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0,volume=0.6[amb]")
vlabs = []; t = LEAD; n0 = len(starts)
for i2 in range(len(paras)):
    if i2 in VFILE:
        ins += ["-i", VFILE[i2]]; ms = int(t * 1000); j = n0 + len(vlabs)
        fc.append(f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5,adelay={ms}|{ms}[v{i2}]"); vlabs.append(f"[v{i2}]")
    t += pdur(i2)
fc.append(f"{''.join(vlabs)}amix=inputs={len(vlabs)}:normalize=0[voice]")
fc.append(f"[voice][amb]amix=inputs=2:normalize=0,apad,atrim=0:{TOTAL:.3f},afade=t=out:st={TOTAL-2:.3f}:d=2[aout]")
ff(*ins, "-filter_complex", ";".join(fc), "-map", "[aout]", "-ar", "48000", f"{OUT}/audio.wav")
SP = 1.0
final = f"/home/claude/v/Сира_мадраса_урок07_{'девочки' if VER == 'girls' else 'мальчики'}.mp4"
ff("-i", f"{OUT}/video.mp4", "-i", f"{OUT}/audio.wav", "-filter_complex", f"[0:v]setpts=PTS/{SP},fps={FPS}[v];[1:a]atempo={SP}[a]",
   "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
print("total", round(TOTAL, 1))
