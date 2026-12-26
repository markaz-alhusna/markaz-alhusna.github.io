"""Sira, madrasa, lesson 1 — full visual track (timed to the script, voice added later)."""
import subprocess, glob, os, sys, json, re, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx4 as g, sounds

U = "/mnt/user-data/uploads"
VER = sys.argv[1]
OUT = f"/home/claude/v10/{VER}"; P = "/home/claude/v10/pre"; G = f"{OUT}/g"; A = f"{OUT}/a"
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
paras = json.load(open("/home/claude/v10/l10_paras.json"))
VDIR = f"/home/claude/markaz-alhusna.github.io/sira/assets/voice/l10_{VER}"
vparts = json.load(open(f"/home/claude/markaz-alhusna.github.io/sira/l10_{VER}.json"))["parts"]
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
HOLD = {k: v * SC for k, v in {0: 2.0, 7: 1.0, 11: 6.0, 16: 1.0, 25: 1.0, 29: 6.0, 38: 6.0, 41: 0.4, 44: 0.4, 48: 1.0, 49: 1.0, 50: 1.0, 51: 1.0, 55: 7.0}.items()}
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
def shots(d, specs, **kw):
    """Split one timeline step into several different shots; overlays go on the first shot only."""
    n = len(specs)
    for j, sp in enumerate(specs):
        nm, rv = (sp, False) if isinstance(sp, str) else sp
        add(d / n, "clip", n=nm, reverse=rv, **(kw if j == 0 else {"snd": kw["snd"]}))

shots(LEAD + span(0, 1), ["B13", "U10_01"], title=("СИРА · УРОК 10", "Женитьба на Хадидже", ""), snd="wind:0.3")
shots(pdur(2), ["B26", "U9_03"], snd="wind:0.3")
shots(pdur(3), ["U10_01", "B17"], section=("ЧАСТЬ 1", "Хадиджа, дочь Хувайлида"), snd="wind:0.3")
shots(pdur(4), ["U7_04", "U1_06"], snd="room:0.35")
add(pdur(5), "clip", n="U10_04", term=("Мудараба", "Один даёт деньги и товар, другой торгует, а прибыль делят по договору."), snd="room:0.3")
shots(pdur(6), ["U10_03", "U9_03", "B16"], snd="wind:0.35")
add(pdur(7), "clip", n="U9_07", snd="wind:0.3")
shots(pdur(8), ["U10_04", "U4_05"], snd="wind:0.3")
shots(pdur(9), ["U4_03", "U9_08"], snd="night:0.3")
add(pdur(10), "card", bg="U5_07", card=("list", "ДЕТИ ПРОРОКА ОТ ХАДИДЖИ", [
    "Сыновья: аль-Касим и Абдуллах, умерли маленькими.",
    "Дочери: Зайнаб, Рукайя, Умм Кульсум и Фатима."]), snd="wind:0.25")
add(pdur(11), "card", bg="B18", card=("question", "Почему умная и богатая женщина выбрала именно его, а не знатных и богатых курайшитов?"), snd="night:0.25")
add(pdur(12), "clip", n="U1_04", section=("ЧАСТЬ 2", "Какой была Хадиджа"), snd="wind:0.3")
shots(pdur(13), ["U1_07", "B21"], snd="night:0.3")
add(pdur(14), "card", bg="B26", card=("quote", "ХАДИС", "Лучшей из женщин своего времени была Марьям, дочь Имрана, и лучшей из женщин своего времени была Хадиджа.", "аль-Бухари, Муслим"), snd="wind:0.2")
add(pdur(15), "card", bg="U1_03", card=("quote", "ХАДИС", "Передай ей приветствие от её Господа и от меня. И обрадуй её вестью о доме в раю из жемчуга, где не будет ни шума, ни усталости.", "аль-Бухари, Муслим"), snd="night:0.2")
add(pdur(16), "clip", n="U6_04", snd="wind:0.3")
add(pdur(17), "card", bg="B21", card=("quote", "ХАДИС", "Поистине, Аллах наделил меня любовью к ней.", "Муслим"), snd="room:0.2")
shots(pdur(18), ["U9_02", "B27"], snd="night:0.3")
add(pdur(19), "clip", n="U10_05", section=("ЧАСТЬ 3", "Восстановление Каабы"), snd="wind:0.4")
shots(pdur(20), ["U10_06", "B14"], snd="wind:0.35")
shots(pdur(21), ["B15", "U10_06"], snd="wind:0.35")
add(pdur(22), "clip", n="U10_08", snd="night:0.3")
shots(pdur(23), ["B29", "U7_07"], snd="night:0.3")
add(pdur(24), "clip", n="B13", snd="wind:0.3")
add(pdur(25), "clip", n="U1_07", snd="wind:0.3")
add(pdur(26), "clip", n="B14", term=("аль-Амин", "Надёжный. Так вся Мекка называла Пророка ﷺ."), snd="wind:0.3")
shots(pdur(27), ["U10_07", "B15"], snd="wind:0.3")
shots(pdur(28), ["B14", "U6_04"], snd="wind:0.3")
add(pdur(29), "card", bg="B18", card=("question", "Почему курайшиты, которые только что были готовы убивать друг друга, сразу согласились на его решение?"), snd="night:0.25")
add(pdur(30), "clip", n="U10_03", section=("ЧАСТЬ 4", "Союз благородных"), snd="wind:0.3")
add(pdur(31), "clip", n="U10_01", reverse=True, snd="wind:0.3")
add(pdur(32), "clip", n="B13", reverse=True, snd="wind:0.35")
shots(pdur(33), ["U9_08", "U4_03"], snd="night:0.3")
add(pdur(34), "clip", n="U1_03", term=("Хильф аль-Фудуль", "Союз благородных: заступаться за притесняемого."), snd="room:0.3")
add(pdur(35), "clip", n="U10_04", reverse=True, snd="room:0.3")
add(pdur(36), "card", bg="U9_02", card=("quote", "ХАДИС", "Они поклялись возвращать людям то, что им принадлежит, и не давать притеснителю одолеть притесняемого.", None), snd="room:0.2")
add(pdur(37), "card", bg="B26", card=("quote", "ХАДИС", "Помогай своему брату, будь он притеснителем или притесняемым… Удержи его от притеснения. Это и будет помощью ему.", "аль-Бухари"), snd="wind:0.2")
add(pdur(38), "card", bg="B18", card=("question", "Что нужно сделать, если на ваших глазах сильный обижает слабого?"), snd="night:0.25")
add(pdur(39), "clip", n="U10_09", section=("ЧАСТЬ 5", "Пророк, который не читал и не писал"), snd="room:0.3")
shots(pdur(40), ["U1_02", "U1_01"], snd="room:0.3")
add(pdur(41), "clip", n="U9_02", snd="room:0.3")
add(span(42, 43), "card", bg="U10_09", card=("quote", "СУРА «ПАУК», 48", "И ты не читал до него никакого Писания и не писал его своей правой рукой. Иначе засомневались бы приверженцы лжи.", None), snd="room:0.12")
add(pdur(44), "clip", n="U1_06", snd="room:0.3")
add(span(45, 46), "card", bg="U1_01", card=("quote", "СУРА «ОГРАДЫ», 157", "Тем, которые последуют за посланником, пророком неграмотным…", None), snd="room:0.12")
shots(pdur(47), ["U10_09", "U1_04"], snd="wind:0.3")
add(span(48, 52), "card", bg="U9_05", card=("list", "ИТОГИ УРОКА", [
    "Хадиджа выбрала мужа по правдивости и честности, а не по богатству и знатности.",
    "Пророк ﷺ любил Хадиджу и хранил ей верность всю жизнь, даже после её смерти.",
    "Мудрость может остановить войну: одно решение аль-Амина спасло Мекку.",
    "Мусульманин стоит на стороне притесняемого, а притеснителя удерживает от зла.",
    "Неграмотность Пророка ﷺ стала доказательством того, что Коран от Аллаха."]), snd="wind:0.25")
add(pdur(53), "clip", n="U9_07", snd="wind:0.3")
add(span(54, 55), "clip", n="B27", end=("В СЛЕДУЮЩЕМ УРОКЕ", "Начало пророчества", "Ассаляму алейкум ва рахматуллахи ва баракятух"), snd="night:0.3")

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

if ONLY: sys.exit(0)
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
    if not os.path.exists(out): ff(*ins, "-filter_complex", ";".join(fc), "-map", "[v]", *ENC, out)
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
final = f"/home/claude/v/Сира_мадраса_урок10_{'девочки' if VER == 'girls' else 'мальчики'}.mp4"
ff("-i", f"{OUT}/video.mp4", "-i", f"{OUT}/audio.wav", "-filter_complex", f"[0:v]setpts=PTS/{SP},fps={FPS}[v];[1:a]atempo={SP}[a]",
   "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
print("total", round(TOTAL, 1))
