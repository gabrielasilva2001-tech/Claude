"""Arrume-se comigo: jogo do Botafogo sendo flamenguista.
Adaptado de .claude/skills/edicao-tiktok/scripts/editar_exemplo_tripe.py (estilo aprovado).
Transcrição: whisper large-v3 (audio/*.l.json), tempos das palavras ajustados pelos silêncios reais.
"""
import json, subprocess, os, re

S = os.path.dirname(os.path.abspath(__file__))
PROXY = f"{S}/proxy"
OUT = f"{S}/render"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
FONTS = os.path.abspath(f"{S}/../.claude/skills/edicao-tiktok/fonts")

# (arquivo, início, fim, velocidade, zoom, mudo[, deslocamento x do recorte 0..1])
SEGS = [
    ("IMG_7054", 2.55, 6.70, 1, 1.00, False),   # 0 gancho: arrume-se comigo... flamenguista
    ("IMG_7060", 0.62, 1.10, 1, 1.12, False),   # 1 já
    ("IMG_7060", 2.02, 5.90, 1, 1.12, False),   # 2 fui no Nilton Santos em 2024
    ("IMG_7060", 6.95, 7.97, 1, 1.00, False),   # 3 estou indo mais uma vez
    ("IMG_7060", 8.75, 10.62, 1, 1.15, False),  # 4 vamos ficar no "Firezone" (sem legenda: confirmar)
    ("IMG_7060", 11.40, 12.95, 1, 1.00, False), # 5 beber e comer à vontade
    ("IMG_7061", 0.30, 1.80, 1, 1.12, False),   # 6 eu acho muito bom
    ("IMG_7061", 2.90, 6.25, 1, 1.00, False),   # 7 aproveitar pra gravar vídeo sobre isso
    ("IMG_7061", 6.95, 11.85, 1, 1.15, False),  # 8 as pessoas ficam loucas nos comentários
    ("IMG_7061", 21.00, 26.40, 1, 1.00, False), # 9 imaginação nos comentários
    ("IMG_7055", 4.50, 6.28, 1, 1.15, False),   # 10 cabelo já tá pronto
    ("IMG_7055", 24.90, 28.40, 1, 1.00, False), # 11 tava dormindo, se desfez
    ("IMG_7055", 28.88, 30.20, 1, 1.12, False), # 12 vou trocar de roupa com vocês
    ("IMG_7055", 38.60, 40.50, 1, 1.00, False), # 13 não tem muito segredo
    ("IMG_7056", 5.52, 6.95, 1, 1.15, False),   # 14 tô queimada
    ("IMG_7057", 5.12, 8.20, 1, 1.00, False),   # 15 clima tenso entre os brothers
    ("IMG_7057", 9.02, 9.78, 1, 1.18, False),   # 16 a diferença
    ("IMG_7057", 21.00, 37.50, 4, 1.00, True),  # 17 trocando de roupa (4x)
    ("IMG_7057", 68.22, 69.30, 1, 1.12, False), # 18 vou deixar a blusa assim
    ("IMG_7057", 69.92, 72.32, 1, 1.00, False), # 19 esconder a barriga
    ("IMG_7062", 0.65, 5.15, 1, 1.12, False),   # 20 de tênis...
    ("IMG_7061", 30.90, 31.85, 1, 1.00, False), # 21 renovar meu cacho
    ("IMG_7062", 56.00, 70.00, 4, 1.00, True),  # 22 cachos (4x)
    ("IMG_7062", 77.00, 78.40, 1, 1.12, False), # 23 fala sério, eu combino
    ("IMG_7064", 3.02, 5.68, 1, 1.00, False),   # 24 blush
    ("IMG_7065", 1.58, 4.25, 1, 1.12, False),   # 25 colares, anéis
    ("IMG_7065", 5.10, 6.62, 1, 1.00, False),   # 26 negócio no olho
    ("IMG_7065", 11.25, 11.90, 1, 1.12, False), # 27 e no pé
    ("IMG_7065", 12.80, 14.90, 1, 1.00, False), # 28 meu pandinha mesmo (mostra o tênis)
    ("IMG_7065", 27.48, 30.72, 1, 1.15, False, 0.62),  # 29 combino mais com preto e branco -> congela no sorriso
]
# ordem cronológica (pijama -> roupa -> vestida/cabelo -> make -> acessórios); índices acima = numeração antiga
ORDER = [0, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 1, 2, 3, 4, 5, 6, 7, 8, 9, 21, 20, 22, 23, 24, 25, 26, 27, 28, 29]
NEW = {old: new for new, old in enumerate(ORDER)}
SEGS = [SEGS[o] for o in ORDER]
ZC = [1.12, 1.15, 1.18]   # zoom alternado a cada corte
SEGS = [(sg[0], sg[1], sg[2], sg[3], 1.0 if n % 2 == 0 else ZC[(n // 2) % 3], sg[5], *sg[6:]) for n, sg in enumerate(SEGS)]
SEGS[-1] = SEGS[-1][:4] + (1.15,) + SEGS[-1][5:]
FILES = sorted({s[0] for s in SEGS})

# correções (arquivo, início original da palavra) -> texto ("" = sem legenda)
FIX = {
    ("IMG_7060", 9.52): "", ("IMG_7060", 8.28): "", ("IMG_7060", 8.92): "", ("IMG_7060", 9.2): "",  # "vamos ficar no Firezone": confirmar
    ("IMG_7061", 31.3): "cacho",
    ("IMG_7065", 11.76): "",            # "fiz/fui" duvidoso
    ("IMG_7060", 6.46): "Tô", ("IMG_7054", 2.56): "Arrume-se", ("IMG_7054", 2.94): "",
    ("IMG_7055", 6.16): "", ("IMG_7064", 5.58): "",
}
# tempos manuais quando o whisper estica a palavra por cima do silêncio
FIXT = {("IMG_7060", 0.8): (2.12, 2.40), ("IMG_7061", 1.52): (2.98, 3.55), ("IMG_7061", 20.34): (21.11, 21.25),
        ("IMG_7061", 20.96): (21.25, 21.35), ("IMG_7065", 1.26): (1.63, 2.35)}
FIX_TEXT = {"está": "tá", "Estou": "Tô"}

def silences(f):
    r = subprocess.run(["ffmpeg", "-i", f"{S}/audio/{f}.wav", "-af", "silencedetect=n=-35dB:d=0.35", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r)]
    return list(zip(st, en))

words = {}
for f in FILES:
    sil = silences(f)
    ws = []
    for s in json.load(open(f"{S}/audio/{f}.l.json")):
        for w in s["words"]:
            a, b = w["start"], w["end"]
            key = (f, round(a, 2))
            if key in FIXT:
                na, nb = FIXT[key]
            else:
                na, nb = a, b
                for s0, s1 in sil:   # palavra começando dentro de um silêncio -> começa quando a voz volta
                    if s0 <= na < s1 - 0.05: na = s1
                    if s0 + 0.05 < nb < s1: nb = s0
                nb = max(nb, na + 0.08)
            ws.append(dict(word=w["word"], start=na, end=nb, key=key))
    words[f] = ws

def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

timeline = []
t = 0.0
for seg in SEGS:
    d = (seg[2] - seg[1]) / seg[3]
    timeline.append((seg, t, d)); t += d
TOTAL = t
END = 3.0

def out_time(i, src_t):
    seg, o, d = timeline[i]
    return o + (min(max(src_t, seg[1]), seg[2]) - seg[1]) / seg[3]

# ---------- legendas dinâmicas ----------
caps, seg_end, used = [], [], set()
for i, (seg, o, d) in enumerate(timeline):
    f, a, b, sp, z, mute = seg[:6]
    if mute: continue
    chunk = []
    ws = [w for w in words[f] if w["key"] not in used and
          (a - 0.05 <= w["start"] < b - 0.05 or (w["start"] < a and w["end"] > a + 0.1))]
    for w in ws:
        used.add(w["key"])
        txt = FIX.get(w["key"], w["word"].strip())
        txt = FIX_TEXT.get(txt, txt)
        if not txt: continue
        chunk.append((txt, out_time(i, w["start"]), out_time(i, w["end"])))
        if len(chunk) >= 3 or txt[-1] in ",.?!":
            caps.append(chunk); seg_end.append(o + d); chunk = []
    if chunk: caps.append(chunk); seg_end.append(o + d)
fixed = []
for k, ch in enumerate(caps):
    a, b = ch[0][1], ch[-1][2]
    nxt = caps[k + 1][0][1] if k + 1 < len(caps) else TOTAL
    fixed.append((a, min(max(b + 0.15, a + 0.35), nxt, b + 0.4, seg_end[k]), ch))
caps = fixed

# ---------- títulos e rótulos ----------
def seg_start(i): return timeline[NEW[i]][1]   # índice antigo
def seg_dur(i): return timeline[NEW[i]][2]
POP = r"{\fscx30\fscy30\t(0,110,\fscx112\fscy112)\t(110,190,\fscx100\fscy100)}"
PINK = r"{\c&HB45CFF&}"

def bounce_line(ws, t_first, step, color_of):
    out = ""
    for k, w in enumerate(ws):
        ms = int((t_first + k * step) * 1000)
        out += (r"{\alpha&HFF&\fscy35\blur6\c%s" % color_of(k)
                + r"\t(%d,%d,\alpha&H00&\fscy128\blur0)\t(%d,%d,\fscy92)\t(%d,%d,\fscy100)}" % (ms, ms + 110, ms + 110, ms + 190, ms + 190, ms + 260)
                + w + (" " if k + 1 < len(ws) else ""))
    return out
END_TEXT_T0 = 0.15
l1 = bounce_line(["Combino", "mais", "com"], END_TEXT_T0, 0.17, lambda k: "&HFFFFFF&")
l2 = bounce_line(["PRETO", "E", "BRANCO", "✦"], END_TEXT_T0 + 0.6, 0.18, lambda k: "&H3DD9FF&" if k == 3 else "&HB45CFF&")
END_TEXT = [
    (TOTAL, TOTAL + END, "Title", 540, 300, r"{\fad(0,250)}" + l1),
    (TOTAL, TOTAL + END, "Title", 540, 390, r"{\fad(0,250)\fs86}" + l2),
]
INFO = lambda txt: POP + r"{\c&HB45CFF&}[ {\c&HFFFFFF&}" + txt + r" {\c&HB45CFF&}]"
overlays = [
    (seg_start(2) + 0.6, seg_start(2) + seg_dur(2), "Info", 540, 470, INFO("estádio Nilton Santos")),
    (seg_start(5) + 0.4, seg_start(5) + seg_dur(5), "Label", 560, 480, r"{\frz-5}" + POP + "à vontade!"),
    (seg_start(9) + 2.6, seg_start(9) + seg_dur(9), "Label", 540, 480, r"{\frz4}" + POP + "comenta aí!"),
    (seg_start(14) + 0.5, seg_start(14) + seg_dur(14), "Label", 540, 480, r"{\frz-4}" + POP + "queimada!"),
    (seg_start(17), seg_start(17) + seg_dur(17), "Label", 540, 470, r"{\frz-3}" + POP + "trocando... (4x)"),
    (seg_start(22), seg_start(22) + seg_dur(22), "Label", 540, 470, r"{\frz3}" + POP + "cachinhos... (4x)"),
    (seg_start(24) + 0.3, seg_start(24) + seg_dur(24), "Info", 540, 470, INFO("blush")),
    (seg_start(28) + 0.5, seg_start(28) + seg_dur(28), "Info", 540, 470, INFO("tênis panda")),
] + END_TEXT

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins SemiBold,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,2,2,80,80,620,1
Style: Title,Montserrat Thin Black,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,-1,0,0,100,100,-2,0,1,0,6,5,60,60,0,1
Style: Label,Caveat,104,&H00C8F4FF,&H00FFFFFF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,0,5,5,60,60,0,1
Style: Info,Poppins SemiBold,56,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for a, b, ch in caps:
    for j, (wtxt, wa, wb) in enumerate(ch):
        ea = a if j == 0 else wa
        eb = ch[j + 1][1] if j + 1 < len(ch) else b
        if eb <= ea: continue
        body = []
        for m, (t2, _, _) in enumerate(ch):
            t2 = t2.rstrip(".,") if m == len(ch) - 1 else t2
            body.append("{\\c&H3DD9FF&\\fscx108\\fscy108}" + t2 + "{\\c&HFFFFFF&\\fscx100\\fscy100}" if m == j else t2)
        pop = "{\\fscx85\\fscy85\\t(0,90,\\fscx100\\fscy100)}" if j == 0 else ""
        ass += f"Dialogue: 0,{ts(ea)},{ts(eb)},Cap,,0,0,0,,{pop}{' '.join(body)}\n"
for a, b, st, x, y, txt in overlays:
    ass += f"Dialogue: 1,{ts(a)},{ts(b)},{st},,0,0,0,,{{\\pos({x},{y})}}{txt}\n"
# gancho digitado letra por letra
TYPE_START, TYPE_STEP, TYPE_END = 0.20, 0.045, seg_dur(0) - 0.05
parts = [("&HFFFFFF&", "Flamenguista indo pro"), ("&HFFFFFF&", "\n"), ("&HB45CFF&", "JOGO DO "), ("&H3DD9FF&", "BOTAFOGO ✦")]
chars = [(c, ch) for c, txt in parts for ch in txt]
typed = [i for i, (c, ch) in enumerate(chars) if ch not in " \n"]
for k, n in enumerate(typed):
    a = TYPE_START + k * TYPE_STEP
    b = TYPE_START + (k + 1) * TYPE_STEP if k + 1 < len(typed) else TYPE_END
    body = ""
    for i, (c, ch) in enumerate(chars):
        tok = r"\N" if ch == "\n" else ch
        body += ("{\\c%s\\alpha&H00&}" % c if i <= n else "{\\alpha&HFF&}") + tok
    fade = r"{\fad(0,200)}" if k + 1 == len(typed) else ""
    ass += f"Dialogue: 1,{ts(a)},{ts(b)},Title,,0,0,0,,{{\\pos(540,330)}}{fade}{body}\n"
open(f"{OUT}/legendas.ass", "w").write(ass)

# ---------- sons (seguem a imagem) ----------
def synth(name, expr):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *expr, f"{OUT}/{name}.wav"], check=True)
def bell(name, notes, d=0.7, vol=1.6):
    expr = "+".join(f"{amp}*sin(2*PI*{fr}*(t-{st}))*exp(-{dec}*(t-{st}))*gte(t,{st})" for fr, amp, dec, st in notes)
    synth(name, ["-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={d}", "-af",
                 f"afade=t=in:d=0.003,aecho=0.8:0.4:45|90:0.25|0.12,afade=t=out:st={d-0.15}:d=0.15,pan=stereo|c0=c0|c1=c0,volume={vol}"])
bell("plim", [(1568, 0.5, 7, 0), (2349, 0.3, 9, 0), (3136, 0.12, 12, 0)])
bell("bling", [(1318.5, 0.45, 9, 0), (1975.5, 0.5, 7, 0.07), (2637, 0.15, 11, 0.07)], d=0.8)
sfx = [("bling", seg_start(2) + 0.6, 0.35),     # [ estádio Nilton Santos ]
       ("plim", seg_start(28) + 0.5, 0.35),     # [ tênis panda ]
       ("plim", TOTAL + END_TEXT_T0 + 0.6 + 2 * 0.18, 0.5)]  # "BRANCO" chegando

# ---------- render ----------
inputs, fc, vlabels = [], [], []
srcidx = {}
LOOK = "eq=contrast=1.06:saturation=1.14:brightness=0.01,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03"
for i, (seg, o, d) in enumerate(timeline):
    f, a, b, sp, z, mute = seg[:6]
    xc = seg[6] if len(seg) > 6 else 0.5
    k = len(inputs) // 8; inputs += ["-threads", "1", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f"{PROXY}/{f}.mp4"]
    cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
    x = int(min(max(xc * W - cw / 2, 0), W - cw))
    fc.append(f"[{k}:v]setpts=(PTS-STARTPTS)/{sp},crop={cw}:{ch}:{x}:(ih-{ch})/2.6,scale={W}:{H},fps=30,setsar=1[v{i}]")
    if mute:
        fc.append(f"[{k}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"asetrate=96000,aresample=48000,atempo=2.0,volume=0.55,atrim=0:{d:.3f},apad=whole_dur={d:.3f},"
                  f"afade=t=in:d=0.08,afade=t=out:st={max(d-0.1,0):.3f}:d=0.1[a{i}]")
    else:
        fc.append(f"[{k}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"afade=t=in:d=0.02,afade=t=out:st={max(d-0.03,0):.3f}:d=0.03[a{i}]")
    vlabels.append(f"[v{i}][a{i}]")
ass_path = f"{OUT}/legendas.ass".replace(":", r"\:")
fc.append("".join(vlabels) + f"concat=n={len(timeline)}:v=1:a=1[vc][ac]")
fc.append(f"[vc]tpad=stop_mode=clone:stop_duration={END},{LOOK},subtitles='{ass_path}':fontsdir={FONTS},fade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[vout]")
fc.append(f"[ac]apad=pad_dur={END}[acp]")
mix = ["[acp]"]
for j, (name, peak, vol) in enumerate(sfx):
    idx = len(timeline) + j; inputs += ["-i", f"{OUT}/{name}.wav"]
    ms = int(max(peak, 0) * 1000)
    fc.append(f"[{idx}:a]volume={vol},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{j}]"); mix.append(f"[s{j}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[aout]")

if os.environ.get("ONLY_ASS"):
    print(f"duração {TOTAL:.1f}s + {END}s")
else:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
           "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f"{OUT}/botafogo_v2.mp4"]
    subprocess.run(cmd, check=True)
    print(f"OK duração {TOTAL:.1f}s")
for a, b, ch in caps: print(f"{a:6.2f}-{b:6.2f} {' '.join(c[0] for c in ch)}")
