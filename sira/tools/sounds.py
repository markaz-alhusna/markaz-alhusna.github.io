"""Synthesised nature ambience (free, no external files)."""
import subprocess

SR = 48000

def _run(expr_inputs, fc, out, D):
    cmd = ["ffmpeg", "-v", "error", "-y", *expr_inputs, "-filter_complex", fc, "-t", f"{D}", "-ar", str(SR), "-ac", "2", out]
    subprocess.run(cmd, check=True)

def wind(D, level=0.5):
    return (["-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.9:d={D}:seed=7",
             "-f", "lavfi", "-i", f"anoisesrc=color=pink:amplitude=0.4:d={D}:seed=11"],
            f"[0]lowpass=f=420,highpass=f=50,tremolo=f=0.13:d=0.55,volume={1.6*level}[a];"
            f"[1]bandpass=f=900:width_type=o:w=1.2,tremolo=f=0.21:d=0.7,volume={0.35*level}[b];"
            f"[a][b]amix=inputs=2:normalize=0")

def night(D, level=0.5):
    cr = ("0.05*sin(2*PI*4700*t)*gt(sin(2*PI*28*t),0.55)*lt(mod(t,1.4),0.42)"
          "+0.035*sin(2*PI*5200*t)*gt(sin(2*PI*33*t),0.6)*lt(mod(t+0.7,1.9),0.36)")
    return (["-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.6:d={D}:seed=3",
             "-f", "lavfi", "-i", f"aevalsrc='{cr}':s={SR}:d={D}"],
            f"[0]lowpass=f=300,highpass=f=40,tremolo=f=0.11:d=0.5,volume={0.9*level}[a];"
            f"[1]volume={1.0*level},aecho=0.6:0.5:60:0.3[b];[a][b]amix=inputs=2:normalize=0")

def fire(D, level=0.5):
    crack = "(random(0)*2-1)*gt(random(1),0.9985)"
    return (["-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.8:d={D}:seed=5",
             "-f", "lavfi", "-i", f"aevalsrc='{crack}':s={SR}:d={D}"],
            f"[0]lowpass=f=250,highpass=f=40,tremolo=f=3.1:d=0.25,volume={1.2*level}[a];"
            f"[1]highpass=f=1200,lowpass=f=6000,aecho=0.5:0.4:7:0.3,volume={2.2*level}[b];"
            f"[a][b]amix=inputs=2:normalize=0")

def room(D, level=0.5):
    return (["-f", "lavfi", "-i", f"anoisesrc=color=brown:amplitude=0.5:d={D}:seed=9"],
            f"[0]lowpass=f=200,highpass=f=35,volume={0.6*level}")

KINDS = {"wind": wind, "night": night, "fire": fire, "room": room}

def make(spec, D, out):
    """spec like 'wind:0.4+fire:0.3' → wav of length D with 1s fades."""
    parts = [p.split(":") for p in spec.split("+")]
    tmp = []
    for k, (name, lvl) in enumerate(parts):
        ins, fc = KINDS[name](D, float(lvl))
        t = f"{out}.{k}.wav"; _run(ins, fc, t, D); tmp.append(t)
    ins = sum([["-i", t] for t in tmp], [])
    fc = f"{''.join(f'[{i}]' for i in range(len(tmp)))}amix=inputs={len(tmp)}:normalize=0,afade=t=in:d=0.8,afade=t=out:st={D-0.8}:d=0.8"
    _run(ins, fc, out, D)
