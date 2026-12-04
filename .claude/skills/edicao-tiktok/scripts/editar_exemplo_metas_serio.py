"""Edição "metas 2026" v2 — formato sério/impacto, falando pra câmera no sofá.
Mudanças pedidas na v1: cortes mais justos, mais foco nas frases importantes (push-in lento + palavra-chave rosa),
sons profissionais de corte (kit cinematográfico Mixkit), SEM filtro de cor / preto e branco (imagem original),
anos corrigidos na legenda (lista feita em 2024, cumprida em 2025).
"""
import json, subprocess, os, difflib, re, sys
import numpy as np

S = "/home/user/work"
FONTS = "/home/user/Claude/.claude/skills/edicao-tiktok/fonts"
SRC = f"{S}/raw/IMG_7410.mov"
OUT = f"{S}/render"; MEZ = f"{OUT}/trechos2"
os.makedirs(MEZ, exist_ok=True)
W, H, FPS = 1080, 1920, 30
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v4"
ONLY_ASS = "--ass" in sys.argv
MK = f"{S}/sons/mk"   # Mixkit (licença gratuita Mixkit Sound Effects: uso em vídeo, sem atribuição)

# zoom: (fator, centro x, centro y) em fração do quadro 4K vertical; fator 2.0 = pixel nativo (sem ampliar)
ZA = (1.60, 0.42, 0.50)
ZB = (1.90, 0.42, 0.47)
ZC = (2.00, 0.42, 0.45)
def push(z0, z1, cy=0.46): return ("push", z0, z1, 0.42, cy)   # aproximação lenta durante a frase (foco)

# (início, fim, enquadramento, legenda)
P = [
    (172.22, 176.56, push(1.55, 1.80, 0.48), "Eu não cumpri com quase nenhuma das minhas metas para 2026, e sabe o que é mais engraçado?"),
    (176.74, 180.70, ZC, "Eu já tô pensando nas minhas metas para 2027, e não tem nenhum problema nisso."),
    (223.30, 225.22, ZA, "Em 2024 eu fiz a mesma coisa,"),                  # correção: ela fala 2023
    (226.24, 229.20, ZB, "e eu consegui cumprir com quase tudo em 2025."),  # correção: ela fala 2024
    (232.22, 235.10, ZA, "Em 2025 não ia ser diferente, fiz a lista,"),
    (235.38, 236.25, ZB, "coloquei no papel"),
    (236.66, 239.26, push(1.80, 2.00, 0.45), "e simplesmente não cumpri a maioria delas."),
    (270.72, 276.46, ZA, "E tá tudo bem. A gente tem que parar de achar que essas metas não cumpridas são fracassos que a gente teve."),
    (287.92, 292.68, ZB, "Às vezes as coisas mudam, as nossas prioridades mudam, o cenário muda,"),
    (317.38, 319.62, ZA, "tudo pode acontecer de uma forma diferente."),
    (335.28, 338.70, ZB, "Mas isso não significa que em 2027 eu não vou fazer minha listinha de metas,"),
    (339.04, 341.30, ZA, "porque eu sinto que isso faz com que"),
    (341.52, 343.92, push(1.75, 1.98, 0.46), "renove as esperanças dentro de mim."),
    (345.79, 346.90, ZA, "Eu consigo visualizar"),
    (347.09, 350.56, ZB, "inúmeras outras possibilidades de coisas que eu ainda quero ser,"),
    (350.87, 352.36, ZA, "quero fazer e quero me tornar."),
    (354.24, 358.86, ZB, "isso é uma coisa que faz parte de mim, é uma tradição que eu tenho e que eu me sinto bem fazendo."),
    (368.27, 371.16, ZA, "Eu não vejo essa lista como um fracasso, muito menos"),
    (371.62, 377.72, push(1.80, 2.00, 0.45), "uma obrigação de cumprir essas metas que eu estabeleci no ano passado, porque eu não sou a mesma Gabriela."),
    (394.18, 401.16, ZA, "Até porque se eu chegar lá no final de 2027 e perceber que eu também não consegui cumprir com as metas que eu estabeleci agora em dezembro de 2026,"),
    (401.58, 406.96, ZC, "tá tudo certo. Porque muito provavelmente eu devo ter conquistado inúmeras outras coisas que eu não imaginava."),
    (407.38, 410.40, ZA, "Por exemplo, em 2025 eu jamais imaginei que eu ia conhecer a neve."),
    (415.58, 418.54, ZB, "Em 2025 eu jamais imaginei que eu iria voltar para o Rio de Janeiro."),
    (418.89, 422.64, ZA, "Em 2025 eu jamais pensei que eu iria estar tão focada em mim."),
    (427.52, 433.60, push(1.65, 1.90, 0.47), "São coisas que eu não coloquei na lista, mas que aconteceram e foram muito boas."),
    (535.80, 541.00, push(1.80, 2.00, 0.45), "O importante é entender que você não precisa se punir porque a vida não saiu exatamente como você planejou."),
    (570.96, 576.54, ZA, "Então sim, eu vou fazer a minha listinha pra 2027, por mais que desse ano não tenha saído como eu planejei,"),
    (576.83, 578.70, ZC, "porque uma coisa não tem nada a ver com a outra."),
    (642.40, 647.35, push(1.75, 2.00, 0.45), "Porque não cumprir as metas que eu planejei pra um ano não me faz perder a vontade de planejar o próximo."),
]
END = 3.2
# palavras-chave (rosa) — destaque das frases importantes
KEY = {"nenhuma", "maioria", "bem.", "fracassos", "esperanças", "tradição", "fracasso,", "obrigação", "mesma", "Gabriela.",
       "certo.", "neve.", "Rio", "focada", "boas.", "punir", "nada", "outra.", "vontade", "próximo."}

# ---------- cortes mais justos: tira respiros/pausas internas pela energia da fala ----------
AUD = np.load(f"{S}/audio/a16k.npy")
def voiced_runs(a, b, thr=-48, min_gap=0.26, pre=0.05, post=0.09):
    s = AUD[int(a * 16000):int(b * 16000)]; w = 160
    db = np.array([20 * np.log10(np.sqrt((s[i:i + w] ** 2).mean()) + 1e-6) for i in range(0, len(s) - w + 1, w)])
    v = db > thr; runs = []; k = 0
    while k < len(v):
        if v[k]:
            j = k
            while j < len(v) and v[j]: j += 1
            runs.append([a + k * 0.01, a + j * 0.01]); k = j
        else: k += 1
    if not runs: return [(a, b)]
    merged = [runs[0]]
    for r in runs[1:]:
        if r[0] - merged[-1][1] < min_gap: merged[-1][1] = r[1]
        else: merged.append(r)
    merged = [r for r in merged if r[1] - r[0] > 0.06]
    out = [(max(a, r[0] - pre), min(b, r[1] + post)) for r in merged]
    return out

SUB = []   # (src_a, src_b, piece, frame)
for i, (a, b, fr, _) in enumerate(P):
    runs = voiced_runs(a, b)
    for k, (ra, rb) in enumerate(runs):
        f = fr
        if fr[0] != "push" and k % 2 == 1:   # pulo dentro da frase: muda um pouco o enquadramento
            z, cx, cy = fr; f = (z / 1.12 if z >= 1.8 else z * 1.12, cx, cy - 0.015)
        SUB.append((ra, rb, i, f))

def ts(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

# timeline de saída
timeline, t = [], 0.0
for sb in SUB:
    d = sb[1] - sb[0]; timeline.append((sb, t, d)); t += d
TOTAL = t
piece_out = {}
for sb, o, d in timeline:
    i = sb[2]; s0, e0 = piece_out.get(i, (o, o)); piece_out[i] = (min(s0, o), o + d)
def seg_start(i): return piece_out[i][0]
def seg_end(i): return piece_out[i][1]
def src2out(i, st):
    """tempo da fonte -> saída (dentro do trecho i); se cair num corte, vai para o próximo pedaço."""
    best = None
    for sb, o, d in timeline:
        if sb[2] != i: continue
        if sb[0] <= st <= sb[1]: return o + st - sb[0]
        if st < sb[0] and best is None: best = o
    return best if best is not None else seg_end(i)

WS = [w for s in json.load(open(f"{S}/audio/a.m.json")) for w in s["words"]]
norm = lambda s: re.sub(r"[^\wà-ú]", "", s.lower())
def word_time(i, word, nth=1):
    a, b = P[i][0], P[i][1]; k = 0
    for w in WS:
        if a - 0.05 <= w["start"] < b and norm(w["word"]) == norm(word):
            k += 1
            if k == nth: return src2out(i, w["start"])
    raise SystemExit(f"palavra {word} não achada no trecho {i}")

# ---------- legendas ----------
caps = []
for i, (a, b, fr, text) in enumerate(P):
    mine = text.split()
    wh = [w for w in WS if a - 0.05 <= w["start"] < b - 0.03]
    sm = difflib.SequenceMatcher(None, [norm(x) for x in mine], [norm(w["word"]) for w in wh], autojunk=False)
    tm = [None] * len(mine)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            w = wh[blk.b + k]; tm[blk.a + k] = (max(w["start"], a), min(w["end"], b))
    anchors = [(-1, (a, a))] + [(k, x) for k, x in enumerate(tm) if x] + [(len(mine), (b, b))]
    for (k0, x0), (k1, x1) in zip(anchors, anchors[1:]):
        n = k1 - k0
        for k in range(k0 + 1, k1):
            tm[k] = (x0[1] + (x1[0] - x0[1]) * (k - k0 - 1) / max(n - 1, 1), x0[1] + (x1[0] - x0[1]) * (k - k0) / max(n - 1, 1))
    chunk = []
    for k, wtxt in enumerate(mine):
        s0, s1 = tm[k]
        o0 = src2out(i, s0); o1 = max(src2out(i, min(s1, b)), o0 + 0.05)
        chunk.append((wtxt, o0, o1))
        if len(chunk) >= 3 or wtxt[-1] in ",.?!":
            caps.append((chunk, seg_end(i))); chunk = []
    if chunk: caps.append((chunk, seg_end(i)))
fixed = []
for k, (ch, send) in enumerate(caps):
    a, b = ch[0][1], ch[-1][2]
    nxt = caps[k + 1][0][0][1] if k + 1 < len(caps) else TOTAL
    fixed.append((a, min(max(b + 0.15, a + 0.35), nxt, b + 0.4, send), ch))
caps = fixed

# ---------- textos ----------
POP = r"{\fscx30\fscy30\t(0,110,\fscx112\fscy112)\t(110,190,\fscx100\fscy100)}"
PINKC = r"{\c&HB45CFF&}"
def info(txt): return r"{\fad(150,150)\fscx80\fscy80\t(0,160,\fscx100\fscy100)}" + PINKC + "[ " + r"{\c&HFFFFFF&}" + txt + " " + PINKC + "]"
def bounce_line(words, t_first, step, color_of):
    out = ""
    for k, w in enumerate(words):
        ms = int((t_first + k * step) * 1000)
        out += (r"{\alpha&HFF&\fscy35\blur6\c%s" % color_of(k)
                + r"\t(%d,%d,\alpha&H00&\fscy128\blur0)\t(%d,%d,\fscy92)\t(%d,%d,\fscy100)}" % (ms, ms + 110, ms + 110, ms + 190, ms + 190, ms + 260)
                + w + (" " if k + 1 < len(words) else ""))
    return out
END_T0 = 0.2
l1 = bounce_line(["metas", "não", "cumpridas"], END_T0, 0.17, lambda k: "&HFFFFFF&")
l2 = bounce_line(["NÃO", "SÃO", "FRACASSOS", "✦"], END_T0 + 0.65, 0.2, lambda k: "&H3DD9FF&" if k == 3 else "&HB45CFF&")
FRACASSOS_T = TOTAL + END_T0 + 0.65 + 2 * 0.2

T_NEVE, T_RIO, T_MIM = word_time(21, "neve."), word_time(22, "Rio"), word_time(23, "focada")
LIST_END = seg_end(24)
overlays = [
    (seg_start(3) + 0.1, seg_end(3), "Info", 540, 470, info("correção: lista de 2024, cumprida em 2025")),
    (seg_start(6) + 0.1, seg_end(6), "Info", 540, 470, info("a maioria ficou no papel")),
    (seg_start(7) + 0.05, seg_start(7) + 2.4, "Label", 560, 470, r"{\frz-4}" + POP + "e tá tudo bem"),
    (word_time(16, "tradição"), seg_end(16), "Label", 540, 470, r"{\frz3}" + POP + "minha tradição"),
    (word_time(18, "mesma"), seg_end(18), "Label", 560, 470, r"{\frz-4}" + POP + "outra Gabriela"),
    (seg_start(21), LIST_END, "Info", 540, 330, info("fora da lista")),
    (T_NEVE, LIST_END, "Label", 520, 440, r"{\frz-3}" + POP + "conhecer a neve"),
    (T_RIO, LIST_END, "Label", 560, 540, r"{\frz2}" + POP + "voltar pro Rio"),
    (T_MIM, LIST_END, "Label", 520, 640, r"{\frz-2}" + POP + "focar em mim"),
    (TOTAL, TOTAL + END, "Title", 540, 300, r"{\fad(0,250)}" + l1),
    (TOTAL, TOTAL + END, "Title", 540, 385, r"{\fad(0,250)\fs76}" + l2),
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
Style: Title,Montserrat Thin Black,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,-1,0,0,100,100,-2,0,1,0,6,5,40,40,0,1
Style: Label,Caveat,104,&H00C8F4FF,&H00FFFFFF,&H00000000,&H78000000,-1,0,0,0,100,100,0,0,1,0,5,5,60,60,0,1
Style: Round,Poppins Black,138,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-7,0,1,0,4,5,30,30,0,1
Style: RoundPink,Poppins Black,190,&H00E6B8F7,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-9,0,1,0,4,5,30,30,0,1
Style: Serif,Playfair Display SemiBold,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,-1,0,0,100,100,0,0,1,0,4,5,30,30,0,1
Style: Info,Poppins SemiBold,52,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,4,5,40,40,0,1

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
            key = t2 in KEY
            t2 = t2.rstrip(".,") if m == len(ch) - 1 else t2
            if m == j and key: body.append("{\\c&HB45CFF&\\fscx118\\fscy118}" + t2 + "{\\c&HFFFFFF&\\fscx100\\fscy100}")
            elif m == j: body.append("{\\c&H3DD9FF&\\fscx108\\fscy108}" + t2 + "{\\c&HFFFFFF&\\fscx100\\fscy100}")
            elif key: body.append("{\\c&HE6B8F7&}" + t2 + "{\\c&HFFFFFF&}")
            else: body.append(t2)
        pop = "{\\fscx85\\fscy85\\t(0,90,\\fscx100\\fscy100)}" if j == 0 else ""
        ass += f"Dialogue: 0,{ts(ea)},{ts(eb)},Cap,,0,0,0,,{pop}{' '.join(body)}\n"
for a, b, st, x, y, txt in overlays:
    ass += f"Dialogue: 1,{ts(a)},{ts(b)},{st},,0,0,0,,{{\\pos({x},{y})}}{txt}\n"
T_END = 3.6
def soft(x, y, extra=""):
    return r"{\move(%d,%d,%d,%d,0,260)\fscx92\fscy92\fad(220,200)\t(0,260,\fscx100\fscy100)%s}" % (x, y + 30, x, y, extra)
for t0, st, x, y, extra, txt in [
        (0.15, "Round", 540, 270, r"\fs128", "eu não cumpri"),
        (0.45, "RoundPink", 540, 390, r"\fs150", "minhas metas"),
        (0.80, "Serif", 690, 505, r"\fs118\frz-6\c&H8CECF2&", "de 2026")]:
    ass += f"Dialogue: 1,{ts(t0)},{ts(T_END)},{st},,0,0,0,,{soft(x, y, extra)}{txt}\n"
open(f"{OUT}/legendas2.ass", "w").write(ass)
print(f"duração {TOTAL:.1f}s + {END}s, {len(SUB)} cortes, {len(caps)} legendas")
if "--caps" in sys.argv:
    for a, b, ch in caps: print(f"{a:6.2f}-{b:6.2f} {' '.join(c[0] for c in ch)}")
if ONLY_ASS: raise SystemExit

# ---------- sons profissionais (Mixkit), cada um num acontecimento da imagem ----------
# (arquivo, momento na saída, pico dentro do arquivo, volume, duração máx.)
SW_FAST, SW_SMALL, SW_AIR = f"{MK}/1490.mp3", f"{MK}/166.mp3", f"{MK}/168.mp3"     # whooshes de transição
DEEP = f"{MK}/1143.mp3"        # whoosh + impacto grave (entrar no close de frase importante)
ZOOMHIT = f"{MK}/772.mp3"      # impacto rápido de zoom
THUMP = f"{MK}/498.mp3"        # batida grave curta (ênfase séria)
RISER = f"{MK}/790.mp3"        # riser de trailer que corta seco
TRAILER = f"{MK}/2909.mp3"     # impacto de trailer (fechamento)
ACCENT = f"{MK}/1464.mp3"      # swoosh curtinho (texto/item entrando)
sfx = [
    (SW_SMALL, seg_start(2), 0.30, 0.22, 0.6),       # muda de assunto: 2024
    (ACCENT, overlays[0][0], 0.11, 0.25, 0.3),       # [ correção ]
    (SW_FAST, seg_start(4), 0.72, 0.22, 0.8),        # 2025
    (DEEP, seg_start(6), 0.55, 0.38, 1.4),           # close: "não cumpri a maioria delas"
    (SW_AIR, seg_start(7), 0.32, 0.25, 0.75),        # virada: "e tá tudo bem"
    (SW_SMALL, seg_start(8), 0.30, 0.2, 0.6),        # "às vezes as coisas mudam"
    (SW_FAST, seg_start(10), 0.72, 0.2, 0.8),        # "mas isso não significa"
    (THUMP, seg_start(12), 0.08, 0.35, 1.2),         # "renove as esperanças"
    (RISER, seg_start(18), 2.49, 0.2, 2.6),          # tensão crescendo até o corte...
    (DEEP, seg_start(18), 0.55, 0.4, 1.4),           # ...close: "não sou a mesma Gabriela"
    (SW_AIR, seg_start(19), 0.32, 0.2, 0.75),        # "até porque..."
    (ZOOMHIT, seg_start(20), 0.51, 0.3, 0.7),        # close: "tá tudo certo"
    (ACCENT, overlays[5][0], 0.11, 0.22, 0.3),       # [ fora da lista ]
    (ACCENT, T_NEVE, 0.11, 0.3, 0.3),                # cada item da lista
    (ACCENT, T_RIO, 0.11, 0.3, 0.3),
    (ACCENT, T_MIM, 0.11, 0.3, 0.3),
    (THUMP, seg_start(24), 0.08, 0.3, 1.2),          # "foram muito boas" (push-in)
    (RISER, seg_start(25), 2.49, 0.18, 2.6),         # tensão antes da frase principal
    (DEEP, seg_start(25), 0.55, 0.42, 1.4),          # close: "você não precisa se punir"
    (SW_FAST, seg_start(26), 0.72, 0.2, 0.8),        # "então sim"
    (THUMP, seg_start(27), 0.08, 0.35, 1.2),         # "uma coisa não tem nada a ver com a outra"
    (SW_AIR, seg_start(28), 0.32, 0.22, 0.75),       # frase final
    (TRAILER, FRACASSOS_T, 0.17, 0.42, 3.6),         # "NÃO SÃO FRACASSOS" chega
]

# ---------- trechos a partir do 4K, sem filtro de cor ----------
inputs, fc, labels = [], [], []
for n_, (sb, o, d) in enumerate(timeline):
    a, b, i, fr = sb
    mez = f"{MEZ}/t{n_:03d}.mkv"
    if fr[0] == "push":
        _, z0, z1, cx, cy = fr
        pa, pb = P[i][0], P[i][1]
        za = z0 + (z1 - z0) * (a - pa) / (pb - pa); zb = z0 + (z1 - z0) * (b - pa) / (pb - pa)
        nf = max(int(round(d * FPS)), 1)
        vf = (f"fps={FPS},zoompan=z='{za:.4f}+({zb - za:.4f})*on/{nf}':x='max(0,min(iw-iw/zoom,iw*{cx}-iw/zoom/2))':"
              f"y='max(0,min(ih-ih/zoom,ih*{cy}-ih/zoom/2))':d=1:s={W}x{H}:fps={FPS},setsar=1")
    else:
        z, cx, cy = fr
        vf = (f"crop=trunc(iw/{z}/2)*2:trunc(ih/{z}/2)*2:max(0\\,min(iw-iw/{z}\\,iw*{cx}-iw/{z}/2)):"
              f"max(0\\,min(ih-ih/{z}\\,ih*{cy}-ih/{z}/2)),scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}")
    key = f"{a:.3f}-{b:.3f}-{fr}"
    keyf = mez + ".key"
    if not (os.path.exists(mez) and os.path.exists(keyf) and open(keyf).read() == key):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a:.3f}", "-i", SRC, "-t", f"{d:.3f}",
                        "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "6", "-pix_fmt", "yuv420p",
                        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", mez], check=True)
        open(keyf, "w").write(key)
    k = len(inputs) // 2; inputs += ["-i", mez]
    fc.append(f"[{k}:v]trim=0:{d:.3f},setpts=PTS-STARTPTS[v{n_}]")
    fc.append(f"[{k}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
              f"apad=whole_dur={d:.3f},afade=t=in:d=0.02,afade=t=out:st={max(d-0.03,0):.3f}:d=0.03[a{n_}]")
    labels.append(f"[v{n_}][a{n_}]")
n = len(timeline)
fc.append("".join(labels) + f"concat=n={n}:v=1:a=1[vc][ac]")
fc.append(f"[vc]tpad=stop_mode=clone:stop_duration={END},subtitles='{OUT}/legendas2.ass':fontsdir={FONTS},"
          f"fade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[vout]")
fc.append(f"[ac]apad=pad_dur={END}[acp]")
mix = ["[acp]"]
for j, (path, peak, inner, vol, dur) in enumerate(sfx):
    idx = len(inputs) // 2; inputs += ["-i", path]
    start = peak - inner; cut = max(-start, 0); ms = int(max(start, 0) * 1000)
    fc.append(f"[{idx}:a]atrim=start={cut:.3f}:duration={dur:.2f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
              f"afade=t=out:st={max(dur-cut-0.12,0.05):.2f}:d=0.12,volume={vol},adelay={ms}|{ms}[s{j}]")
    mix.append(f"[s{j}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-13:TP=-1.5:LRA=11,"
          f"afade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[aout]")
final = f"{OUT}/metas_{VERSION}.mp4"
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
       "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-maxrate", "30M", "-bufsize", "60M",
       "-profile:v", "high", "-level", "4.2", "-g", str(FPS * 2), "-pix_fmt", "yuv420p",
       "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", final]
subprocess.run(cmd, check=True)
print("OK", final)
