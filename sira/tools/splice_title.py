import json, subprocess, sys
# usage: splice_title.py FINAL TIMELINE PATCHDIR SPEED
final, tlf, pdir, sp = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
X = 1.4
tl = json.load(open(tlf)); st, du = tl["starts"], tl["durs"]
w1 = (st[1] + du[1] - 0.1) / sp
fc = (f"[1:v][2:v]xfade=transition=fade:duration={X}:offset={du[0]:.3f},setpts=PTS/{sp},fps=30[p];"
      f"[0:v][p]overlay=0:0:eof_action=pass:enable='lte(t,{w1:.3f})'[o]")
out = final.replace(".mp4", "_new.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", final, "-i", f"{pdir}/seg00.mp4", "-i", f"{pdir}/seg01.mp4",
                "-filter_complex", fc, "-map", "[o]", "-map", "0:a", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out], check=True)
subprocess.run(["mv", "-f", out, final], check=True)
print("ok", final, round(w1, 2))
