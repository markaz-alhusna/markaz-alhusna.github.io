"""Sira, madrasa, lesson 1 — full visual track (timed to the script, voice added later)."""
import subprocess, glob, os, sys, json, re, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx4 as g, sounds

U = "/mnt/user-data/uploads"
VER = sys.argv[1]
OUT = f"/home/claude/v8/{VER}"; P = "/home/claude/v8/pre"; G = f"{OUT}/g"; A = f"{OUT}/a"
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
paras = json.load(open("/home/claude/v8/l8_paras.json"))
VDIR = f"/home/claude/markaz-alhusna.github.io/sira/assets/voice/l08_{VER}"
vparts = json.load(open(f"/home/claude/markaz-alhusna.github.io/sira/l08_{VER}.json"))["parts"]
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
VFILE[39] = _cat([_ito, 0.45, VFILE[39]], f"{OUT}/cat_itogi.mp3")
HOLD = {k: v * SC for k, v in {0: 2.0, 14: 1.0, 16: 6.0, 21: 1.5, 26: 0.8, 27: 0.8, 31: 1.0, 32: 1.0, 33: 1.0, 38: 6.0, 42: 1.0, 43: 1.0, 45: 7.0}.items()}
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
add(LEAD + span(0, 1), "clip", n="U8_02", title=("СИРА · УРОК 8", "Год слона", ""), snd="wind:0.4")
add(pdur(2), "clip", n="U8_04", snd="wind:0.4")
add(pdur(3), "clip", n="B15", section=("ЧАСТЬ 1", "Как началась эта история"), snd="night:0.3")
add(pdur(4), "clip", n="U8_01", snd="wind:0.3")
add(pdur(5), "clip", n="U8_01", reverse=True, snd="wind:0.3")
add(pdur(6), "clip", n="B14", snd="wind:0.3")
add(pdur(7), "clip", n="U7_06", snd="wind:0.4")
add(pdur(8), "clip", n="U8_02", reverse=True, section=("ЧАСТЬ 2", "Абд аль-Мутталиб и Абраха"), snd="wind:0.45")
add(pdur(9), "clip", n="B26", snd="wind:0.3")
add(pdur(10), "clip", n="U7_03", snd="wind:0.3")
add(pdur(11), "clip", n="U2_05", snd="room:0.35")
add(pdur(12), "clip", n="U2_05", reverse=True, snd="room:0.35")
add(pdur(13), "clip", n="B24", snd="wind:0.3")
add(pdur(14), "card", bg="B18", card=("quote", "СЛОВА АБД АЛЬ-МУТТАЛИБА", "Я хозяин верблюдов. А у Дома есть Господь, и Он его защитит.", None), snd="night:0.2")
add(pdur(15), "clip", n="B29", snd="night:0.3")
add(pdur(16), "card", bg="B18", card=("question", "Как вы думаете, почему Абд аль-Мутталиб был так спокоен за Каабу, хотя войска у него не было?"), snd="night:0.25")
add(pdur(17), "clip", n="U5_03", snd="wind:0.35")
add(pdur(18), "clip", n="U6_08", snd="wind:0.3")
add(pdur(19), "clip", n="U8_03", section=("ЧАСТЬ 3", "Слон не пошёл"), snd="wind:0.35")
add(pdur(20), "clip", n="U8_05", snd="wind:0.35")
add(pdur(21), "card", bg="U8_03", card=("quote", "ЗАДУМАЙТЕСЬ", "Животное отказалось идти на Дом Аллаха. А человек пошёл.", None), snd="wind:0.2")
add(pdur(22), "clip", n="U8_07", snd="wind:0.45")
add(pdur(23), "clip", n="U8_08", snd="wind:0.35")
add(pdur(24), "clip", n="U8_08", reverse=True, snd="wind:0.35")
add(pdur(25), "clip", n="B22", snd="room:0.3")
add(span(26, 27), "card", bg="U8_06", card=("quote", "СУРА «СЛОН», 1–5", "Разве ты не видел, как поступил твой Господь с владельцами слона? Разве Он не сделал их козни тщетными? И послал на них птиц стаями, которые бросали в них камни из обожжённой глины. И сделал Он их подобными изъеденным листьям.", None), snd="wind:0.12")
add(pdur(28), "clip", n="B23", snd="wind:0.3")
add(pdur(29), "clip", n="U1_01", snd="room:0.3")
add(pdur(30), "clip", n="U3_01", section=("ЧАСТЬ 4", "Год слона"), snd="wind:0.3")
add(pdur(31), "clip", n="B17", feature=(570, "примерно год слона по христианскому летосчислению"), flabel="ГОД СЛОНА", snd="wind:0.3")
add(pdur(32), "card", bg="B28", card=("quote", "ХАДИС", "Она не заупрямилась, это не в её нраве. Её удержал Тот, Кто удержал слона.", "аль-Бухари"), snd="wind:0.2")
add(pdur(33), "card", bg="B15", card=("quote", "ХАДИС", "Поистине, Аллах удержал от Мекки слона и дал власть над ней Своему Посланнику и верующим.", "аль-Бухари, Муслим"), snd="night:0.2")
add(pdur(34), "clip", n="U8_09", section=("ЧАСТЬ 5", "Абдуллах и Амина"), snd="night:0.3")
add(pdur(35), "clip", n="B21", snd="room:0.35")
add(pdur(36), "clip", n="U8_09", reverse=True, snd="night:0.3")
add(pdur(37), "clip", n="U6_01", snd="night:0.3")
add(pdur(38), "card", bg="B18", card=("question", "Как вы думаете, почему Аллах сделал так, что лучший из людей вырос без отца?"), snd="night:0.25")
add(span(39, 42), "card", bg="U6_08", card=("list", "ИТОГИ УРОКА", [
    "Аллах защищает Свой Дом. Ни войско, ни слон не могут победить того, кого защищает Аллах.",
    "Даже во времена джахилии в трудную минуту курайшиты просили помощи у Аллаха.",
    "Гордец, который посягает на священное, получает наказание от Аллаха.",
    "Событие со слоном стало знаком: в этот год родится последний Пророк ﷺ."]), snd="wind:0.25")
add(pdur(43), "clip", n="B16", snd="wind:0.3")
add(span(44, 45), "clip", n="B27", end=("В СЛЕДУЮЩЕМ УРОКЕ", "Рождение и детство Пророка ﷺ", "Ассаляму алейкум ва рахматуллахи ва баракятух"), snd="night:0.3")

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
    F0 = ONLY[0]; final = f"/home/claude/v/Сира_мадраса_урок08_{'девочки' if VER == 'girls' else 'мальчики'}.mp4"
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
final = f"/home/claude/v/Сира_мадраса_урок08_{'девочки' if VER == 'girls' else 'мальчики'}.mp4"
ff("-i", f"{OUT}/video.mp4", "-i", f"{OUT}/audio.wav", "-filter_complex", f"[0:v]setpts=PTS/{SP},fps={FPS}[v];[1:a]atempo={SP}[a]",
   "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "23",
   "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
print("total", round(TOTAL, 1))
