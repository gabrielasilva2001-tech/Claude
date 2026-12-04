"""Unboxing Hollyland Lark M2 — v1 (adaptado da edição aprovada do tripé).
Gancho: abrindo a caixa + "eu quero chorar" / "eu vou chorar"; depois a história em cortes secos.
"""
import json, subprocess, os

S = os.environ["EDIT_WORK"]
FONTS = "/home/user/Claude/.claude/skills/edicao-tiktok/fonts"
OUT = f"{S}/render"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
FPS = 30  # original do iPhone: 30 fps
F = "IMG_7402"

# (nome, início, fim, velocidade, zoom, modo)  modo: None=normal | "fast"=acelerado | "low"=só ambiente baixo
SEGS = [
    ("hook1", 159.70, 164.00, 1, 1.00, None),   # abre a caixa, tampa a boca: "eu quero chorar"
    ("hook2", 173.10, 175.30, 1, 1.18, None),   # "eu vou chorar"
    ("sonho", 6.12, 8.74, 1, 1.00, None),       # vem abrir a realização do sonho comigo
    ("felic", 10.10, 12.86, 1, 1.12, None),     # eu tô contendo a minha felicidade
    ("clt", 46.80, 52.12, 1, 1.15, None),       # quem tá pagando é o meu CLT
    ("lark", 62.40, 69.30, 1, 1.00, None),      # simplesmente o Hollyland Lark M2 + enlouqueci
    ("antigo", 71.44, 75.12, 1, 1.12, None),    # eu já tinha esse aqui
    ("beach", 82.82, 86.18, 1, 1.12, None),     # arena de beach tennis
    ("narr", 90.38, 93.70, 1, 1.00, None),      # faço narração, microfone bom é necessário
    ("enrolei", 93.92, 95.16, 1, 1.15, None),   # enrolei muito pra comprar,
    ("comprei", 95.98, 97.20, 1, 1.15, None),   # mas finalmente comprei.
    ("abre4x", 100.00, 108.20, 4, 1.00, "fast"),# tirando o plástico bolha (4x)
    ("estragar", 108.26, 110.26, 1, 1.12, None),# não quero estragar a caixa
    ("faca", 113.68, 115.26, 1, 1.00, None),    # a faca de serrinha tá mais cega
    ("corta4x", 115.30, 120.80, 4, 1.00, "fast"),
    ("quase", 120.86, 122.26, 1, 1.15, None),   # tô quase chorando, juro
    ("combo", 134.80, 137.34, 1, 1.12, None),   # comprei o combo, vem tudo
    ("luta4x", 139.30, 146.00, 4, 1.00, "fast"),
    ("manual", 146.10, 147.70, 1, 1.15, None),  # tem um manual pra abrir? (preto e branco)
    ("burrice", 155.02, 156.26, 1, 1.00, None), # é só a burrice mesmo
    ("negoc", 157.80, 159.12, 1, 1.12, None),   # tem um negocinho aqui embaixo
    ("tremendo", 167.78, 169.06, 1, 1.00, None),# tô tremendo, o que é isso?
    ("barato", 183.44, 185.04, 1, 1.15, None),  # não é um troço barato, sabe?
    ("do", 208.08, 209.64, 1, 1.00, None),      # tô com dó de abrir
    ("adesivos", 216.90, 218.20, 1, 1.12, None),# vem os adesivos
    ("gracinha", 221.92, 223.80, 1, 1.00, None),# ai, que gracinha
    ("caixa", 229.54, 230.22, 1, 1.12, None),   # vem a caixa
    ("iphone", 237.90, 240.24, 1, 1.00, None),  # nossa, é igual ao iPhone
    ("case", 250.90, 253.40, 1, 1.15, "low"),   # abre o estojo: os microfones aparecem
    ("babado", 266.16, 269.10, 1, 1.00, None),  # vem um monte de babado
    ("tipoc", 282.80, 285.44, 1, 1.12, None),   # tipo C e o do iPhone antigo
    ("peruca", 310.08, 311.44, 1, 1.00, None),  # é a peruca dele
    ("colar", 338.82, 340.60, 1, 1.15, None),   # colarzinho com ímã
    ("tutorial", 364.08, 366.98, 1, 1.12, None),# tutorial
    ("final", 374.80, 380.40, 1, 1.00, None),   # agora a gente vai ter um microfone incrível. Beijo
]
# zoom alternado a cada corte (1.0 <-> 1.12/1.15/1.18); final em 1.0 pra congelar o sorriso no meio
_Z = [1.12, 1.15, 1.18]
SEGS = SEGS[:2] + [(s[0], s[1], s[2], s[3], 1.0 if (k % 2 == 0 or k == len(SEGS) - 3) else _Z[(k // 2) % 3], s[5])
                   for k, s in enumerate(SEGS[2:])]
IDX = {s[0]: i for i, s in enumerate(SEGS)}

FIX = {7.74: "do", 7.84: "", 7.94: "sonho", 27.12: "prezei", 85.18: "beach", 85.38: "tennis,",
       113.68: "A", 267.84: "aprender", 31.46: "assim,"}
FIX_TEXT = {"está": "tá", "estão": "tão"}

words = [w for s in json.load(open(f"{S}/audio/{F}.m.json")) for w in s["words"]]

def ts(t):
    t = max(t, 0)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"

timeline, t = [], 0.0
for seg in SEGS:
    d = (seg[2] - seg[1]) / seg[3]
    timeline.append((seg, t, d)); t += d
TOTAL = t
END = 3.0

def out_time(i, src_t):
    seg, o, d = timeline[i]
    return o + (min(max(src_t, seg[1]), seg[2]) - seg[1]) / seg[3]
def seg_start(n): return timeline[IDX[n]][1]
def seg_dur(n): return timeline[IDX[n]][2]
def at_word(n, src_t): return out_time(IDX[n], src_t)

# ---------- legendas dinâmicas ----------
caps, seg_end = [], []
for i, (seg, o, d) in enumerate(timeline):
    name, a, b, sp, z, mode = seg
    if mode: continue
    chunk = []
    for w in [w for w in words if w["end"] > a + 0.08 and w["start"] < b - 0.05]:
        txt = FIX.get(round(w["start"], 2), w["word"].strip())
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

# ---------- rótulos ----------
POP = r"{\fscx30\fscy30\t(0,110,\fscx112\fscy112)\t(110,190,\fscx100\fscy100)}"
PINK = r"{\c&HB45CFF&}"
def info(txt): return POP + r"{\c&HB45CFF&}[ {\c&HFFFFFF&}" + txt + r" {\c&HB45CFF&}]"
def bounce_line(ws, t_first, step, color_of):
    out = ""
    for k, w in enumerate(ws):
        ms = int((t_first + k * step) * 1000)
        out += (r"{\alpha&HFF&\fscy35\blur6\c%s" % color_of(k)
                + r"\t(%d,%d,\alpha&H00&\fscy128\blur0)\t(%d,%d,\fscy92)\t(%d,%d,\fscy100)}" % (ms, ms + 110, ms + 110, ms + 190, ms + 190, ms + 260)
                + w + (" " if k + 1 < len(ws) else ""))
    return out
END_TEXT_T0 = 0.15
l1 = bounce_line(["o", "sonho"], END_TEXT_T0, 0.17, lambda k: "&HFFFFFF&")
l2 = bounce_line(["REALIZADO", "✦"], END_TEXT_T0 + 0.45, 0.25, lambda k: "&H3DD9FF&" if k == 1 else "&HB45CFF&")
LARK_T = at_word("lark", 64.20)
CASE_T = seg_start("case") + 1.75     # tampa do estojo abrindo (252.65 no original)
overlays = [
    (seg_start("clt") + 1.2, seg_start("clt") + seg_dur("clt"), "Label", 560, 470, r"{\frz-5}" + POP + "obrigada, CLT!"),
    (LARK_T, LARK_T + 2.4, "Info", 540, 470, info("Hollyland Lark M2")),
    (seg_start("antigo") + 0.6, seg_start("antigo") + seg_dur("antigo"), "Label", 560, 470, r"{\frz4}" + POP + "o antigo"),
    (seg_start("abre4x"), seg_start("abre4x") + seg_dur("abre4x"), "Label", 540, 470, r"{\frz-3}" + POP + "abrindo... (4x)"),
    (seg_start("corta4x"), seg_start("corta4x") + seg_dur("corta4x"), "Label", 540, 470, r"{\frz3}" + POP + "(4x)"),
    (seg_start("luta4x"), seg_start("luta4x") + seg_dur("luta4x"), "Label", 540, 470, r"{\frz-3}" + POP + "tentando abrir... (4x)"),
    (seg_start("manual"), seg_start("manual") + seg_dur("manual"), "Label", 540, 470, r"{\frz5}" + POP + "socorro"),
    (CASE_T, seg_start("case") + seg_dur("case"), "Label", 560, 470, r"{\frz-5}" + POP + "olha ele!"),
    (seg_start("tipoc") + 0.2, seg_start("tipoc") + seg_dur("tipoc"), "Info", 540, 470, info("USB-C + Lightning")),
    (seg_start("peruca") + 0.3, seg_start("peruca") + seg_dur("peruca"), "Label", 560, 470, r"{\frz-6}" + POP + "peruquinha!"),
    (seg_start("colar") + 0.2, seg_start("colar") + seg_dur("colar"), "Info", 540, 470, info("colar com ímã")),
    (TOTAL, TOTAL + END, "Title", 540, 300, r"{\fad(0,250)}" + l1),
    (TOTAL, TOTAL + END, "Title", 540, 400, r"{\fad(0,250)\fs92}" + l2),
]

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
Style: Round,Poppins Black,138,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-7,0,1,0,4,5,30,30,0,1
Style: RoundPink,Poppins Black,190,&H00E6B8F7,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-9,0,1,0,4,5,30,30,0,1
Style: Serif,Playfair Display SemiBold,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,-1,0,0,100,100,0,0,1,0,4,5,30,30,0,1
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
# título de abertura (estilo aprovado na v13)
T_END = 3.6
def soft(x, y, extra=""):
    return r"{\move(%d,%d,%d,%d,0,260)\fscx92\fscy92\fad(220,200)\t(0,260,\fscx100\fscy100)%s}" % (x, y + 30, x, y, extra)
for t0, st, x, y, extra, txt in [
        (0.15, "Round", 540, 250, r"\fs130", "abrindo o meu"),
        (0.45, "RoundPink", 540, 380, r"\fs170", "sonho"),
        (0.80, "Serif", 690, 495, r"\fs110\frz-6\c&H8CECF2&", "Lark M2")]:
    ass += f"Dialogue: 1,{ts(t0)},{ts(T_END)},{st},,0,0,0,,{soft(x, y, extra)}{txt}\n"
open(f"{OUT}/legendas.ass", "w").write(ass)

# ---------- sons ----------
def synth(name, expr):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *expr, f"{OUT}/{name}.wav"], check=True)
def bell(name, notes, d=0.7, vol=1.6):
    expr = "+".join(f"{amp}*sin(2*PI*{fr}*(t-{st}))*exp(-{dec}*(t-{st}))*gte(t,{st})" for fr, amp, dec, st in notes)
    synth(name, ["-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={d}", "-af",
                 f"afade=t=in:d=0.003,aecho=0.8:0.4:45|90:0.25|0.12,afade=t=out:st={d-0.15}:d=0.15,pan=stereo|c0=c0|c1=c0,volume={vol}"])
bell("plim", [(1568, 0.5, 7, 0), (2349, 0.3, 9, 0), (3136, 0.12, 12, 0)])
bell("bling", [(1318.5, 0.45, 9, 0), (1975.5, 0.5, 7, 0.07), (2637, 0.15, 11, 0.07)], d=0.8)
SONS = f"{S}/sons/kit"
# (som, momento na timeline, pico dentro do som, volume, origem)
sfx = [
    ("whoosh", seg_start("hook2"), 0.05, 0.55, "kit"),          # zoom forte no "eu vou chorar"
    ("obturador", seg_start("sonho"), 0.05, 0.45, "kit"),       # gancho -> começo da história
    ("bling", LARK_T, 0.0, 0.5, "out"),                         # [ Hollyland Lark M2 ]
    ("deu_errado", seg_start("manual"), 0.0, 0.35, "kit"),      # não consegue abrir (preto e branco)
    ("riser", CASE_T, 1.4, 0.5, "kit"),                         # tensão até o estojo abrir
    ("hit", CASE_T + 0.02, 0.0, 0.55, "kit"),                   # microfones aparecem
    ("ui", seg_start("tipoc") + 0.2, 0.0, 0.5, "kit"),          # [ USB-C + Lightning ]
    ("plim", seg_start("peruca") + 0.3, 0.0, 0.45, "out"),      # peruquinha!
    ("ui", seg_start("colar") + 0.2, 0.0, 0.5, "kit"),          # [ colar com ímã ]
    ("plim", TOTAL + END_TEXT_T0 + 0.45, 0.0, 0.5, "out"),      # REALIZADO chegando
]

# ---------- render ----------
BW_SEGS = {IDX["manual"]}
LOOK = "eq=contrast=1.06:saturation=1.14:brightness=0.01,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03"
MEZ = f"{OUT}/trechos"; os.makedirs(MEZ, exist_ok=True)
inputs, fc, vlabels = [], [], []
for i, (seg, o, d) in enumerate(timeline):
    name, a, b, sp, z, mode = seg
    mez = f"{MEZ}/t{i:02d}_{name}.mkv"
    if not os.path.exists(mez):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a), "-i", f"{S}/raw/{F}.mov", "-t", f"{b - a:.3f}",
                        "-map", "0:v:0", "-map", "0:a:0",
                        "-vf", f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})/2.6,scale={W}:{H}:flags=lanczos,setsar=1",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", mez], check=True)
    k = len(inputs) // 2; inputs += ["-i", mez]
    L = b - a
    fc.append(f"[{k}:v]trim=0:{L:.3f},setpts=(PTS-STARTPTS)/{sp},fps={FPS}{',hue=s=0' if i in BW_SEGS else ''}[v{i}]")
    if mode == "fast":
        fc.append(f"[{k}:a]atrim=0:{L:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"asetrate=96000,aresample=48000,atempo=2.0,volume=0.55,atrim=0:{d:.3f},apad=whole_dur={d:.3f},"
                  f"afade=t=in:d=0.08,afade=t=out:st={max(d-0.1,0):.3f}:d=0.1[a{i}]")
    else:
        vol = 0.3 if mode == "low" else 1.0
        fc.append(f"[{k}:a]atrim=0:{L:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume={vol},"
                  f"afade=t=in:d=0.02,afade=t=out:st={max(d-0.03,0):.3f}:d=0.03[a{i}]")
    vlabels.append(f"[v{i}][a{i}]")
n = len(timeline)
ass_path = f"{OUT}/legendas.ass"
fc.append("".join(vlabels) + f"concat=n={n}:v=1:a=1[vc][ac]")
fc.append(f"[vc]tpad=stop_mode=clone:stop_duration={END},{LOOK},subtitles='{ass_path}':fontsdir={FONTS},fade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[vout]")
fc.append(f"[ac]apad=pad_dur={END}[acp]")
mix = ["[acp]"]
for j, (name, peak, inner, vol, where) in enumerate(sfx):
    idx = len(inputs) // 2; inputs += ["-i", f"{SONS if where == 'kit' else OUT}/{name}.wav"]
    start = peak - inner
    cut = max(-start, 0); ms = int(max(start, 0) * 1000)
    fc.append(f"[{idx}:a]atrim=start={cut:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume={vol},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{j}]"); mix.append(f"[s{j}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[aout]")

if os.environ.get("ONLY_ASS"):
    print(f"duração {TOTAL + END:.1f}s"); raise SystemExit
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
       "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "25M", "-bufsize", "50M",
       "-profile:v", "high", "-level", "4.2", "-g", str(FPS * 2),
       "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", f"{OUT}/lark_m2_v1.mp4"]
subprocess.run(cmd, check=True)
print(f"OK duração {TOTAL + END:.1f}s, {len(caps)} legendas")
for a, b, ch in caps: print(f"{a:6.2f} {' '.join(c[0] for c in ch)}")
