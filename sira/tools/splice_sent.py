"""Replace whole sentences inside a voiced paragraph, keeping the paragraph length unchanged.

usage: python3 splice_sent.py PART.mp3 PART_STT.json SNIPPET.mp3 SNIPPET_STT.json SENT_INDEXES|all
The original is kept once as PART_orig.mp3; the splice always starts from that original.
"""
import json, os, re, shutil, subprocess, sys
import numpy as np

SR = 44100


def load(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def save(x, f):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "libmp3lame", "-b:a", "192k", f], input=x.astype(np.float32).tobytes(), check=True)


def words(f):
    return [w for w in json.load(open(f))["words"]
            if w.get("type") == "word" and re.search(r"\w", w["text"]) and w["end"] > w["start"]]


def quiet(x, a, b):
    fr = int(.01 * SR); best = None
    for j in range(int(a * SR), max(int(a * SR) + 1, int(b * SR) - fr), int(.002 * SR)):
        e = np.mean(x[j:j + fr] ** 2)
        if best is None or e < best[0]: best = (e, j + fr // 2)
    return best[1]


def vrms(x):
    f = int(.02 * SR)
    e = np.array([np.mean(x[i:i + f] ** 2) for i in range(0, len(x) - f, f)])
    e = e[e > np.percentile(e, 40)]
    return np.sqrt(e.mean())


def tempo(y, fac):
    if fac <= 1.001: return y
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"atempo={fac:.4f}", "-f", "f32le", "-"], input=y.astype(np.float32).tobytes(),
                       capture_output=True).stdout
    return np.frombuffer(r, np.float32).copy()


def sentences(ws):
    out, cur = [], []
    for i, w in enumerate(ws):
        cur.append(i)
        if re.search(r"[.!?]»?$", w["text"]): out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def main(part, part_stt, snip, snip_stt, which):
    bak = part.replace(".mp3", "_orig.mp3")
    if not os.path.exists(bak): shutil.copy(part, bak)
    x = load(bak); ow = words(part_stt); S = sentences(ow)
    if which == "all": i0, i1 = 0, len(ow) - 1
    else:
        idx = [int(v) for v in which.split(",")]; i0, i1 = S[idx[0]][0], S[idx[-1]][-1]
    a = quiet(x, ow[i0 - 1]["end"], ow[i0]["start"]) if i0 > 0 else 0
    b = quiet(x, ow[i1]["end"], ow[i1 + 1]["start"]) if i1 + 1 < len(ow) else len(x)
    lead = (ow[i0]["start"] - a / SR) if i0 > 0 else ow[0]["start"]
    tail = b / SR - ow[i1]["end"]
    y = load(snip); yw = words(snip_stt)
    c = max(0, int((yw[0]["start"] - 0.05) * SR)); d = min(len(y), int((yw[-1]["end"] + 0.08) * SR))
    seg = y[c:d] * (vrms(x[a:b]) / vrms(y[c:d]))
    target = b - a
    L0 = int(max(0.06, lead - 0.05) * SR)
    if L0 + len(seg) + int(.12 * SR) > target:
        L0 = int(.06 * SR)
        room = target - L0 - int(.12 * SR)
        if len(seg) > room: seg = tempo(seg, min(1.12, len(seg) / room))
    mid = np.concatenate([np.zeros(L0), seg, np.zeros(max(0, target - L0 - len(seg)))])[:target]
    fl = int(.03 * SR); F = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, fl))
    mid[:fl] *= F; mid[-fl:] *= F[::-1]
    left = x[:a].copy(); right = x[b:].copy()
    if len(left) > fl: left[-fl:] *= F[::-1]
    if len(right) > fl: right[:fl] *= F
    out = np.concatenate([left, mid, right]); save(out, part)
    print(os.path.basename(part), "length change ms:", round((len(out) - len(x)) / SR * 1000))


if __name__ == "__main__":
    main(*sys.argv[1:6])
