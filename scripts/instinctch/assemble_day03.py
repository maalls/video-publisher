#!/usr/bin/env python3
# Assemble day02 Short: 6 images Ken Burns + voix + sous-titres mot a mot.
# Usage: assemble_day02.py img1.png img2.png ... img6.png
# Sortie: /home/instinct/instinct-ch/day03/day03.mp4 (1080x1920 30fps, duree = voix)
import subprocess, sys, os, json
# numpy uniquement dans le venv whisper

DAY = "/home/instinct/instinct-ch/day03"
VOICE = f"{DAY}/voice.wav"
OUT = f"{DAY}/day03.mp4"
ASS = f"{DAY}/subs.ass"
VENV_PY = "/home/instinct/instinct-ch/venv/bin/python"

def sh(args, **kw):
    return subprocess.run(args, capture_output=True, text=True, check=True, **kw)

def dur(path):
    return float(sh(["ffprobe","-v","error","-show_entries","format=duration",
                     "-of","csv=p=0",path]).stdout.strip())

def make_ass():
    """Whisper word timestamps -> ASS karaoke (groupes de 3 mots, mot courant surligne)."""
    code = r'''
import subprocess, numpy as np, json, sys
raw = subprocess.run(["ffmpeg","-nostdin","-v","error","-i",sys.argv[1],"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True,check=True).stdout
audio = np.frombuffer(raw, dtype=np.float32)
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cuda", device_index=2, compute_type="float16")
segs, info = m.transcribe(audio, language="en", word_timestamps=True)
words = []
for s in segs:
    for w in (s.words or []):
        t = w.word.strip()
        if t: words.append({"w": t, "a": round(w.start,2), "b": round(w.end,2)})
print(json.dumps(words))
'''
    r = subprocess.run([VENV_PY, "-c", code, VOICE], capture_output=True, text=True,
                       check=True, env={**os.environ, "LD_LIBRARY_PATH": "/usr/local/lib/ollama/cuda_v12"})
    words = json.loads(r.stdout.strip().splitlines()[-1])
    print(f"whisper: {len(words)} mots")
    # groupes de 3 mots max, coupe sur ponctuation
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w["w"].endswith((".", ",", "!", "?", ":")):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    def ts(t):
        h = int(t//3600); m_ = int(t%3600//60); s = t%60
        return f"{h}:{m_:02d}:{s:05.2f}"
    def esc(t):
        return t.replace("\\", "\\\\").replace("{", "(").replace("}", ")")
    head = """[Script Info]
Title: day03 subs
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,DejaVu Sans,72,&H00FFFFFF,&H000019FF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,0,2,60,60,300,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for g in groups:
        for i, w in enumerate(g):
            txt = ""
            for j, u in enumerate(g):
                if txt: txt += " "
                if j == i:
                    txt += "{\\c&H0000D7FF&}" + esc(u["w"]) + "{\\c&H00FFFFFF&}"
                else:
                    txt += esc(u["w"])
            lines.append(f"Dialogue: 0,{ts(w['a'])},{ts(w['b'])},Sub,,0,0,0,,{txt}")
    open(ASS, "w").write(head + "\n".join(lines) + "\n")
    return len(words)

def main():
    imgs = sys.argv[1:]
    assert len(imgs) == 6, "6 images requises"
    T = dur(VOICE)
    n = 6
    fade = 0.4
    d = (T + (n-1)*fade) / n   # duree de chaque segment avant raccords
    print(f"voix {T:.2f}s -> {n} segments de {d:.3f}s, fondus {fade}s")
    nw = make_ass()

    fc = []
    # Ken Burns: zoom lent alterne
    frames = int(round(d*30))
    for i in range(n):
        if i % 2 == 0:
            z = "min(zoom+0.0009,1.12)"
        else:
            z = "if(eq(on,1),1.12,max(zoom-0.0009,1.0))"
        fc.append(f"[{i}]scale=2160:3840,zoompan=z='{z}':d={frames}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30,setsar=1[v{i}]")
    # chaine xfade
    prev = "v0"
    off = d - fade
    for i in range(1, n):
        out = f"x{i}" if i < n-1 else "xv"
        fc.append(f"[{prev}][v{i}]xfade=transition=fade:duration={fade}:offset={off:.3f}[{out}]")
        prev = out
        off += d - fade
    fc.append(f"[xv]ass={ASS}[vout]")
    cmd = ["ffmpeg","-nostdin","-y"]
    for im in imgs:
        cmd += ["-loop","1","-t",f"{d:.3f}","-i",im]
    cmd += ["-i", VOICE,
            "-filter_complex", ";".join(fc),
            "-map","[vout]","-map",f"{n}:a",
            "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p","-r","30",
            "-c:a","aac","-b:a","128k","-shortest",OUT]
    sh(cmd)
    T2 = dur(OUT)
    print(f"OK {OUT} duree={T2:.2f}s ({len(imgs)} plans, {nw} mots sous-titres)")
    print(json.dumps({"video": OUT, "duree_s": round(T2,2), "mots": nw}))

if __name__ == "__main__":
    main()
