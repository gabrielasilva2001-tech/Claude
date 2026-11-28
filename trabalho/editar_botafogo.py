"""Arrume-se comigo: jogo do Botafogo sendo flamenguista (v3).
Adaptado de .claude/skills/edicao-tiktok/scripts/editar_exemplo_tripe.py.
v3, pedidos dela: sem rótulos/textos soltos em cima; sem acelerar (corte rápido no lugar);
cortar logo que ela termina de falar; tirar partes sem fala; gancho no estilo das referências dela
(texto pequeno + palavra grande em serifada itálica + texto pequeno, como o "FIT CHECK / look básico").
Transcrição: whisper large-v3 (audio/*.l.json), tempos ajustados pelos silêncios reais.
"""
import json, subprocess, os, re

S = os.path.dirname(os.path.abspath(__file__))
PROXY = f"{S}/proxy"
OUT = f"{S}/render"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
FONTS = os.path.abspath(f"{S}/../.claude/skills/edicao-tiktok/fonts")
VERSAO = "v3"

# (arquivo, início, fim, legenda?)  — cortes colados na fala; "corte rápido" = trechos curtos de ação, sem legenda
SEGS = [
    ("IMG_7054", 2.68, 5.15, True),    # arrume-se comigo... flamenguista
    ("IMG_7055", 4.52, 6.26, True),    # cabelo já tá pronto
    ("IMG_7055", 24.92, 28.40, True),  # tava dormindo, se desfez, coisa rápida
    ("IMG_7055", 28.88, 30.20, True),  # vou trocar de roupa com vocês
    ("IMG_7055", 38.60, 40.50, True),  # não tem muito segredo
    ("IMG_7056", 5.54, 6.93, True),    # tô queimada
    ("IMG_7057", 5.14, 8.20, True),    # clima tenso entre os brothers
    ("IMG_7057", 9.04, 9.76, True),    # a diferença
    ("IMG_7057", 22.30, 22.85, False), # corte rápido: desodorante
    ("IMG_7057", 31.00, 31.55, False), # corte rápido: camiseta na mão
    ("IMG_7057", 34.80, 35.35, False), # corte rápido: vestindo
    ("IMG_7057", 37.30, 37.95, False), # corte rápido: vestida
    ("IMG_7057", 68.24, 69.28, True),  # vou deixar a blusa assim
    ("IMG_7057", 69.94, 72.32, True),  # esconder a barriga
    ("IMG_7060", 0.66, 1.06, True),    # já
    ("IMG_7060", 2.06, 5.86, True),    # fui no Nilton Santos em 2024
    ("IMG_7060", 6.99, 7.93, True),    # tô indo mais uma vez
    ("IMG_7060", 8.80, 10.58, True),   # vamos ficar no "Firezone" (sem legenda: confirmar)
    ("IMG_7060", 11.44, 12.90, True),  # beber e comer à vontade
    ("IMG_7061", 0.36, 1.76, True),    # eu acho muito bom
    ("IMG_7061", 2.94, 6.22, True),    # aproveitar pra gravar vídeo sobre isso
    ("IMG_7061", 6.98, 11.80, True),   # as pessoas ficam loucas nos comentários
    ("IMG_7061", 21.06, 26.34, True),  # imaginação nos comentários
    ("IMG_7061", 30.92, 31.82, True),  # renovar meu cacho
    ("IMG_7062", 0.68, 5.12, True),    # de tênis...
    ("IMG_7062", 57.20, 57.75, False), # corte rápido: babyliss
    ("IMG_7062", 63.00, 63.55, False), # corte rápido: babyliss
    ("IMG_7062", 71.00, 71.85, False), # corte rápido: joga o cabelo pronto
    ("IMG_7062", 77.04, 78.36, True),  # fala sério, eu combino
    ("IMG_7064", 3.04, 5.66, True),    # blush
    ("IMG_7065", 1.60, 4.25, True),    # colares, anéis
    ("IMG_7065", 5.12, 6.60, True),    # negócio no olho
    ("IMG_7065", 11.27, 11.88, True),  # e no pé
    ("IMG_7065", 12.84, 14.40, True),  # meu pandinha mesmo
    ("IMG_7065", 27.49, 30.32, True),  # combino mais com preto e branco (fim: corta quando termina de falar)
]
ZC = [1.12, 1.15, 1.18]  # zoom alternado a cada corte (1.0 <-> 1.12-1.18)
ZOOM = [1.0 if n % 2 == 0 else ZC[(n // 2) % 3] for n in range(len(SEGS))]
FILES = sorted({s[0] for s in SEGS})

# correções (arquivo, início original da palavra) -> texto ("" = sem legenda)
FIX = {
    ("IMG_7060", 9.52): "", ("IMG_7060", 8.28): "", ("IMG_7060", 8.92): "", ("IMG_7060", 9.2): "",  # "vamos ficar no Firezone": confirmar
    ("IMG_7061", 31.3): "cacho",
    ("IMG_7065", 11.76): "",            # "fiz/fui" duvidoso
    ("IMG_7060", 6.46): "Tô", ("IMG_7054", 2.56): "Arrume-se", ("IMG_7054", 2.94): "",
    ("IMG_7055", 6.16): "", ("IMG_7064", 5.58): "",
}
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
                for s0, s1 in sil:
                    if s0 <= na < s1 - 0.05: na = s1
                    if s0 + 0.05 < nb < s1: nb = s0
                nb = max(nb, na + 0.08)
            ws.append(dict(word=w["word"], start=na, end=nb, key=key))
    words[f] = ws

def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

timeline, t = [], 0.0
for seg in SEGS:
    d = seg[2] - seg[1]
    timeline.append((seg, t, d)); t += d
TOTAL = t

def out_time(i, src_t):
    seg, o, d = timeline[i]
    return o + min(max(src_t, seg[1]), seg[2]) - seg[1]

# ---------- legenda da fala (aprovada: 2-3 palavras, palavra falada em amarelo) ----------
caps, seg_end, used = [], [], set()
for i, (seg, o, d) in enumerate(timeline):
    f, a, b, legenda = seg
    if not legenda: continue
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

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins SemiBold,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,2,2,80,80,620,1
Style: HookSmall,Poppins SemiBold,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H70000000,0,0,0,0,100,100,6,0,1,0,3,5,60,60,0,1
Style: HookBig,Playfair Display SemiBold,132,&H00FFFFFF,&H00FFFFFF,&H00000000,&H70000000,0,-1,0,0,100,100,0,0,1,0,4,5,40,40,0,1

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

# ---------- gancho (referência dela: pequeno / GRANDE serifada itálica / pequeno) ----------
HOOK_END = timeline[0][2]
fade = r"{\fad(120,150)}"
ass += f"Dialogue: 1,{ts(0)},{ts(HOOK_END)},HookSmall,,0,0,0,,{{\\pos(540,250)}}{fade}ARRUME-SE COMIGO\n"
ass += (f"Dialogue: 1,{ts(0.08)},{ts(HOOK_END)},HookBig,,0,0,0,,{{\\pos(540,345)}}{fade}"
        r"{\fscx92\fscy92\t(0,180,\fscx100\fscy100)}flamenguista" "\n")
ass += f"Dialogue: 1,{ts(0.16)},{ts(HOOK_END)},HookSmall,,0,0,0,,{{\\pos(540,445)}}{fade}no jogo do Botafogo\n"
open(f"{OUT}/legendas.ass", "w").write(ass)

# ---------- render ----------
inputs, fc, vlabels = [], [], []
LOOK = "eq=contrast=1.06:saturation=1.14:brightness=0.01,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03"
for i, (seg, o, d) in enumerate(timeline):
    f, a, b, legenda = seg
    z = ZOOM[i]
    k = i; inputs += ["-threads", "1", "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f"{PROXY}/{f}.mp4"]
    cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
    x = (W - cw) // 2
    fc.append(f"[{k}:v]setpts=PTS-STARTPTS,crop={cw}:{ch}:{x}:(ih-{ch})/2.6,scale={W}:{H},fps=30,setsar=1,trim=duration={d:.3f}[v{i}]")
    fc.append(f"[{k}:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,atrim=duration={d:.3f},apad=whole_dur={d:.3f},"
              f"afade=t=in:d=0.02,afade=t=out:st={max(d-0.03,0):.3f}:d=0.03[a{i}]")
    vlabels.append(f"[v{i}][a{i}]")
ass_path = f"{OUT}/legendas.ass".replace(":", r"\:")
fc.append("".join(vlabels) + f"concat=n={len(timeline)}:v=1:a=1[vc][ac]")
fc.append(f"[vc]{LOOK},subtitles='{ass_path}':fontsdir={FONTS}[vout]")
fc.append(f"[ac]loudnorm=I=-14:TP=-1.5:LRA=11[aout]")

if os.environ.get("ONLY_ASS"):
    print(f"duração {TOTAL:.1f}s")
else:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
           "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", f"{OUT}/botafogo_{VERSAO}.mp4"]
    subprocess.run(cmd, check=True)
    print(f"OK duração {TOTAL:.1f}s")
for a, b, ch in caps: print(f"{a:6.2f}-{b:6.2f} {' '.join(c[0] for c in ch)}")
