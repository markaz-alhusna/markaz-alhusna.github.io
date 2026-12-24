"""Sira, madrasa, lesson 1 — full visual track (timed to the script, voice added later)."""
import subprocess, glob, os, sys, json, re, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gfx4 as g, sounds

U = "/mnt/user-data/uploads"
VER = sys.argv[1]
OUT = f"/home/claude/v9/{VER}"; P = "/home/claude/v9/pre"; G = f"{OUT}/g"; A = f"{OUT}/a"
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
paras = json.load(open("/home/claude/v9/l9_paras.json"))
VDIR = f"/home/claude/markaz-alhusna.github.io/sira/assets/voice/l09_{VER}"
vparts = json.load(open(f"/home/claude/markaz-alhusna.github.io/sira/l09_{VER}.json"))["parts"]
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
HOLD = {k: v * SC for k, v in {0: 2.0, 4: 1.0, 7: 1.0, 14: 6.0, 17: 1.0, 24: 1.0, 30: 1.0, 31: 6.0, 35: 1.0, 39: 6.0, 44: 1.0, 45: 1.0, 47: 7.0}.items()}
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
add(pdur(29), "clip", n="U3_01", section=("ЧАСТЬ 4", "Год слона"), snd="wind:0.3")
add(pdur(30), "clip", n="B17", feature=(570, "примерно год слона по христианскому летосчислению"), flabel="ГОД СЛОНА", snd="wind:0.3")
add(pdur(31), "card", bg="B28", card=("quote", "ХАДИС", "Она не заупрямилась, это не в её нраве. Её удержал Тот, Кто удержал слона.", "аль-Бухари"), snd="wind:0.2")
add(pdur(32), "card", bg="B15", card=("quote", "ХАДИС", "Поистине, Аллах удержал от Мекки слона и дал власть над ней Своему Посланнику и верующим.", "аль-Бухари, Муслим"), snd="night:0.2")
add(pdur(33), "clip", n="U8_09", section=("ЧАСТЬ 5", "Абдуллах и Амина"), snd="night:0.3")
add(pdur(34), "clip", n="B21", snd="room:0.35")
add(pdur(35), "clip", n="U8_09", reverse=True, snd="night:0.3")
add(pdur(36), "clip", n="U6_01", snd="night:0.3")
add(pdur(37), "card", bg="B18", card=("question", "Как вы думаете, почему Аллах сделал так, что лучший из людей вырос без отца?"), snd="night:0.25")
add(span(38, 41), "card", bg="U6_08", card=("list", "ИТОГИ УРОКА", [
    "Аллах защищает Свой Дом. Ни войско, ни слон не могут победить того, кого защищает Аллах.",
    "Даже во времена джахилии в трудную минуту курайшиты просили помощи у Аллаха.",
    "Гордец, который посягает на священное, получает наказание от Аллаха.",
    "Событие со слоном стало знаком: в этот год родится последний Пророк ﷺ."]), snd="wind:0.25")
add(pdur(42), "clip", n="B16", snd="wind:0.3")
add(span(43, 44), "clip", n="B27", end=("В СЛЕДУЮЩЕМ УРОКЕ", "Рождение и детство Пророка ﷺ", "Ассаляму алейкум ва рахматуллахи ва баракятух"), snd="night:0.3")

g.badge(f"{G}/badge.png")
starts, t0 = [], 0.0
for s in T: starts.append(t0); t0 += s["d"]
TOTAL = t0
tl = json.load(open(f"{OUT}/timeline.json")); starts = tl["starts"]; TOTAL = tl["total"]
LEAD = 1.5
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

X_ = 1.4
P_ = [int(x) for x in os.environ.get("PATCH", "").split(",") if x]
final = f"/home/claude/v/Сира_мадраса_урок09_{'девочки' if VER == 'girls' else 'мальчики'}.mp4"
tl_ = json.load(open(f"{OUT}/timeline.json")); st_, du_ = tl_["starts"], tl_["durs"]
ins2 = ["-i", f"{OUT}/video.mp4", "-i", f"{OUT}/audio.wav"]; fc2 = []
if P_:
    for k, i in enumerate(P_): ins2 += ["-i", f"{OUT}/patch/seg{i:02d}.mp4"]
    prev, acc = "[2:v]", du_[P_[0]]
    for k in range(1, len(P_)):
        lab = f"[x{k}]"; fc2.append(f"{prev}[{2+k}:v]xfade=transition=fade:duration={X_}:offset={acc:.3f}{lab}"); prev = lab; acc += du_[P_[k]]
    w0 = st_[P_[0]] + X_ + 0.1; w1 = st_[P_[-1]] + du_[P_[-1]] - 0.1
    fc2.append(f"{prev}setpts=PTS+{st_[P_[0]]:.3f}/TB[pp]")
    fc2.append(f"[0:v][pp]overlay=0:0:eof_action=pass:enable='between(t,{w0:.3f},{w1:.3f})'[v]")
else:
    fc2.append("[0:v]null[v]")
ff(*ins2, *(["-filter_complex", ";".join(fc2)] if P_ else []), "-map", "[v]" if P_ else "0:v", "-map", "1:a", *(["-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p"] if P_ else ["-c:v", "copy"]), "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", final)
print("fixed", final)
