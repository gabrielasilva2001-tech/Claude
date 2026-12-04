"""Edição "metas 2026" — formato sério/impacto, falando pra câmera no sofá.
Baseado em editar_exemplo_tripe.py (estilo aprovado). Fonte: IMG_7410.mov (4K vertical, 30 fps).
"""
import json, subprocess, os, difflib, re, sys

S = "/home/user/work"
FONTS = "/home/user/Claude/.claude/skills/edicao-tiktok/fonts"
SRC = f"{S}/raw/IMG_7410.mov"
OUT = f"{S}/render"; MEZ = f"{OUT}/trechos"
os.makedirs(MEZ, exist_ok=True)
W, H, FPS = 1080, 1920, 30
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1"
ONLY_ASS = "--ass" in sys.argv

# zoom: (fator, centro x, centro y) em fração do quadro 4K vertical
ZA = (1.60, 0.42, 0.50)   # plano médio (ela inteira até a cintura)
ZB = (1.95, 0.42, 0.47)   # mais perto (rosto/ombros)
ZC = (2.00, 0.42, 0.45)   # close das frases-chave

# (início, fim, zoom, texto da legenda | None = sem legenda)
P = [
    (172.22, 176.56, ZA, "Eu não cumpri com quase nenhuma das minhas metas para 2026, e sabe o que é mais engraçado?"),
    (176.74, 180.72, ZB, "Eu já tô pensando nas minhas metas para 2027, e não tem nenhum problema nisso."),
    (223.30, 226.05, ZA, "Em 2023 eu fiz a mesma coisa,|"),          # final duvidoso ("tô com a lista aqui"?) fica sem legenda
    (226.24, 229.22, ZB, "e eu consegui cumprir com quase tudo em 2024."),
    (232.22, 235.10, ZA, "Em 2025 não ia ser diferente, fiz a lista,"),
    (235.38, 236.25, ZB, "coloquei no papel"),
    (236.66, 239.28, ZC, "e simplesmente não cumpri a maioria delas."),
    (270.72, 276.48, ZA, "E tá tudo bem. A gente tem que parar de achar que essas metas não cumpridas são fracassos que a gente teve."),
    (287.92, 292.70, ZB, "Às vezes as coisas mudam, as nossas prioridades mudam, o cenário muda,"),
    (317.37, 319.66, ZA, "tudo pode acontecer de uma forma diferente."),
    (335.28, 338.70, ZB, "Mas isso não significa que em 2027 eu não vou fazer minha listinha de metas,"),
    (339.04, 341.30, ZA, "porque eu sinto que isso faz com que"),
    (341.52, 343.92, ZB, "renove as esperanças dentro de mim."),
    (345.79, 346.92, ZA, "Eu consigo visualizar"),
    (347.09, 350.58, ZB, "inúmeras outras possibilidades de coisas que eu ainda quero ser,"),
    (350.87, 352.38, ZA, "quero fazer e quero me tornar."),
    (352.80, 358.88, ZB, "Então, isso é uma coisa que faz parte de mim, é uma tradição que eu tenho e que eu me sinto bem fazendo."),
    (368.27, 371.18, ZA, "Eu não vejo essa lista como um fracasso, muito menos"),
    (371.62, 377.75, ZC, "uma obrigação de cumprir essas metas que eu estabeleci no ano passado, porque eu não sou a mesma Gabriela."),
    (394.18, 401.18, ZA, "Até porque se eu chegar lá no final de 2027 e perceber que eu também não consegui cumprir com as metas que eu estabeleci agora em dezembro de 2026,"),
    (401.58, 406.98, ZB, "tá tudo certo. Porque muito provavelmente eu devo ter conquistado inúmeras outras coisas que eu não imaginava."),
    (407.38, 410.42, ZA, "Por exemplo, em 2025 eu jamais imaginei que eu ia conhecer a neve."),
    (415.58, 418.56, ZB, "Em 2025 eu jamais imaginei que eu iria voltar para o Rio de Janeiro."),
    (418.89, 422.66, ZA, "Em 2025 eu jamais pensei que eu iria estar tão focada em mim."),
    (427.52, 433.62, ZB, "São coisas que eu não coloquei na lista, mas que aconteceram e foram muito boas."),
    (535.80, 541.02, ZC, "O importante é entender que você não precisa se punir porque a vida não saiu exatamente como você planejou."),
    (570.96, 576.56, ZA, "Então sim, eu vou fazer a minha listinha pra 2027, por mais que desse ano não tenha saído como eu planejei,"),
    (576.83, 578.72, ZB, "porque uma coisa não tem nada a ver com a outra."),
    (642.40, 647.35, ZC, "Porque não cumprir as metas que eu planejei pra um ano não me faz perder a vontade de planejar o próximo."),
]
BW_SEGS = {6}          # "não cumpri a maioria delas" em preto e branco
END = 3.2              # fechamento congelado no sorriso (647.35, segurando a lista)

WS = [w for s in json.load(open(f"{S}/audio/a.m.json")) for w in s["words"]]
norm = lambda s: re.sub(r"[^\wà-ú]", "", s.lower())

def ts(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

# ---------- timeline ----------
timeline, t = [], 0.0
for p in P:
    d = p[1] - p[0]; timeline.append((p, t, d)); t += d
TOTAL = t
def seg_start(i): return timeline[i][1]
def word_time(i, word, nth=1):
    """momento (na saída) em que a palavra é dita no trecho i (pelo whisper)."""
    a, b = P[i][0], P[i][1]; k = 0
    for w in WS:
        if a - 0.05 <= w["start"] < b and norm(w["word"]) == norm(word):
            k += 1
            if k == nth: return seg_start(i) + w["start"] - a
    raise SystemExit(f"palavra {word} não achada no trecho {i}")

# ---------- legendas: meu texto revisado + tempos do whisper (alinhamento) ----------
caps = []
for i, (p, o, d) in enumerate(timeline):
    a, b, z, text = p
    if not text: continue
    keep = text.split("|")[0]
    mine = keep.split()
    wh = [w for w in WS if a - 0.05 <= w["start"] < b - 0.03]
    sm = difflib.SequenceMatcher(None, [norm(x) for x in mine], [norm(w["word"]) for w in wh], autojunk=False)
    tm = [None] * len(mine)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            w = wh[blk.b + k]; tm[blk.a + k] = (max(w["start"], a), min(w["end"], b))
    # interpolar palavras sem tempo
    anchors = [(-1, (a, a))] + [(k, x) for k, x in enumerate(tm) if x] + [(len(mine), (b, b))]
    for (k0, x0), (k1, x1) in zip(anchors, anchors[1:]):
        n = k1 - k0
        for k in range(k0 + 1, k1):
            s0 = x0[1] + (x1[0] - x0[1]) * (k - k0 - 1) / max(n - 1, 1)
            s1 = x0[1] + (x1[0] - x0[1]) * (k - k0) / max(n - 1, 1)
            tm[k] = (s0, s1)
    chunk = []
    for k, wtxt in enumerate(mine):
        s0, s1 = tm[k]
        chunk.append((wtxt, o + s0 - a, o + min(s1, b) - a))
        if len(chunk) >= 3 or wtxt[-1] in ",.?!":
            caps.append((chunk, o + d)); chunk = []
    if chunk: caps.append((chunk, o + d))
fixed = []
for k, (ch, send) in enumerate(caps):
    a, b = ch[0][1], ch[-1][2]
    nxt = caps[k + 1][0][0][1] if k + 1 < len(caps) else TOTAL
    fixed.append((a, min(max(b + 0.15, a + 0.35), nxt, b + 0.4, send), ch))
caps = fixed

# ---------- textos na tela ----------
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
LIST_END = seg_start(24) + timeline[24][2]
overlays = [
    (seg_start(3) + 0.15, seg_start(3) + timeline[3][2], "Info", 540, 470, info("2024: quase tudo cumprido")),
    (seg_start(6) + 0.1, seg_start(6) + timeline[6][2], "Info", 540, 470, info("a maioria ficou no papel")),
    (seg_start(7) + 0.05, seg_start(7) + 2.4, "Label", 560, 470, r"{\frz-4}" + POP + "e tá tudo bem"),
    (word_time(16, "tradição"), seg_start(16) + timeline[16][2], "Label", 540, 470, r"{\frz3}" + POP + "minha tradição"),
    (word_time(18, "mesma"), seg_start(18) + timeline[18][2], "Label", 560, 470, r"{\frz-4}" + POP + "outra Gabriela"),
    # o que aconteceu sem estar na lista: itens entram um a um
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
Style: Info,Poppins SemiBold,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,0,4,5,60,60,0,1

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
# gancho (estilo aprovado "capa de Pinterest"): minúsculas grossas + linha rosa pastel + assinatura serifada amarela
T_END = 3.6
def soft(x, y, extra=""):
    return r"{\move(%d,%d,%d,%d,0,260)\fscx92\fscy92\fad(220,200)\t(0,260,\fscx100\fscy100)%s}" % (x, y + 30, x, y, extra)
for t0, st, x, y, extra, txt in [
        (0.15, "Round", 540, 270, r"\fs128", "eu não cumpri"),
        (0.45, "RoundPink", 540, 390, r"\fs150", "minhas metas"),
        (0.80, "Serif", 690, 505, r"\fs118\frz-6\c&H8CECF2&", "de 2026")]:
    ass += f"Dialogue: 1,{ts(t0)},{ts(T_END)},{st},,0,0,0,,{soft(x, y, extra)}{txt}\n"
open(f"{OUT}/legendas.ass", "w").write(ass)
print(f"duração {TOTAL:.1f}s + {END}s, {len(caps)} legendas")
for a, b, ch in caps: print(f"{a:6.2f}-{b:6.2f} {' '.join(c[0] for c in ch)}")
if ONLY_ASS: raise SystemExit

# ---------- sons (seguem a imagem) ----------
def synth(name, expr):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *expr, f"{OUT}/{name}.wav"], check=True)
def bell(name, notes, d=0.7, vol=1.6):
    expr = "+".join(f"{amp}*sin(2*PI*{fr}*(t-{st}))*exp(-{dec}*(t-{st}))*gte(t,{st})" for fr, amp, dec, st in notes)
    synth(name, ["-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={d}", "-af",
                 f"afade=t=in:d=0.003,aecho=0.8:0.4:45|90:0.25|0.12,afade=t=out:st={d-0.15}:d=0.15,pan=stereo|c0=c0|c1=c0,volume={vol}"])
bell("plim", [(1568, 0.5, 7, 0), (2349, 0.3, 9, 0), (3136, 0.12, 12, 0)])
KIT = f"{S}/sons/kit"
sfx = [  # (arquivo, momento, deslocamento interno, volume)
    (f"{KIT}/ui.wav", overlays[0][0], 0.0, 0.45),          # [ 2024: quase tudo cumprido ]
    (f"{KIT}/obturador.wav", seg_start(4), 0.05, 0.4),      # vira a página: 2025
    (f"{KIT}/ui.wav", overlays[1][0], 0.0, 0.4),            # [ a maioria ficou no papel ] (P&B)
    (f"{OUT}/plim.wav", overlays[2][0], 0.0, 0.4),           # "e tá tudo bem" (volta a cor)
    (f"{OUT}/plim.wav", overlays[3][0], 0.0, 0.3),           # "minha tradição"
    (f"{KIT}/whoosh.wav", seg_start(18), 0.05, 0.45),       # close: "não sou a mesma Gabriela"
    (f"{KIT}/ui.wav", overlays[5][0], 0.0, 0.4),            # [ fora da lista ]
    (f"{KIT}/clique.wav", T_NEVE, 0.0, 0.5),                # cada item da lista que aparece
    (f"{KIT}/clique.wav", T_RIO, 0.0, 0.5),
    (f"{KIT}/clique.wav", T_MIM, 0.0, 0.5),
    (f"{KIT}/whoosh.wav", seg_start(25), 0.05, 0.45),       # close: frase principal
    (f"{KIT}/whoosh.wav", seg_start(28), 0.05, 0.35),       # close: frase final
    (f"{OUT}/plim.wav", FRACASSOS_T, 0.0, 0.5),              # "FRACASSOS" chega
]

# ---------- trechos a partir do 4K ----------
LOOK = "eq=contrast=1.06:saturation=1.14:brightness=0.01,colorbalance=rs=0.04:gs=0.01:bs=-0.04:rm=0.03:bm=-0.03"
inputs, fc, labels = [], [], []
for i, (p, o, d) in enumerate(timeline):
    a, b, (z, cx, cy), _ = p
    mez = f"{MEZ}/t{i:02d}.mkv"
    crop = (f"crop=trunc(iw/{z}/2)*2:trunc(ih/{z}/2)*2:"
            f"max(0\\,min(iw-iw/{z}\\,iw*{cx}-iw/{z}/2)):max(0\\,min(ih-ih/{z}\\,ih*{cy}-ih/{z}/2))")
    if not os.path.exists(mez) or os.path.getmtime(mez) < os.path.getmtime(__file__) and "--reuse" not in sys.argv:
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a:.3f}", "-i", SRC, "-t", f"{d:.3f}",
                        "-vf", f"{crop},scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p",
                        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", mez], check=True)
    k = len(inputs) // 2; inputs += ["-i", mez]
    bw = ",hue=s=0" if i in BW_SEGS else ""
    fc.append(f"[{k}:v]trim=0:{d:.3f},setpts=PTS-STARTPTS{bw}[v{i}]")
    fc.append(f"[{k}:a]atrim=0:{d:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
              f"apad=whole_dur={d:.3f},afade=t=in:d=0.025,afade=t=out:st={max(d-0.035,0):.3f}:d=0.035[a{i}]")
    labels.append(f"[v{i}][a{i}]")
n = len(timeline)
ass_path = f"{OUT}/legendas.ass"
fc.append("".join(labels) + f"concat=n={n}:v=1:a=1[vc][ac]")
fc.append(f"[vc]tpad=stop_mode=clone:stop_duration={END},{LOOK},subtitles='{ass_path}':fontsdir={FONTS},"
          f"fade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[vout]")
fc.append(f"[ac]apad=pad_dur={END}[acp]")
mix = ["[acp]"]
for j, (path, peak, inner, vol) in enumerate(sfx):
    idx = len(inputs) // 2; inputs += ["-i", path]
    start = peak - inner; cut = max(-start, 0); ms = int(max(start, 0) * 1000)
    fc.append(f"[{idx}:a]atrim=start={cut:.3f},asetpts=PTS-STARTPTS,aresample=48000,volume={vol},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{j}]")
    mix.append(f"[s{j}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-13:TP=-1.5:LRA=11,"
          f"afade=t=out:st={TOTAL+END-0.8:.2f}:d=0.8[aout]")
final = f"{OUT}/metas_{VERSION}.mp4"
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(fc),
       "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "25M", "-bufsize", "50M",
       "-profile:v", "high", "-level", "4.2", "-g", str(FPS * 2), "-pix_fmt", "yuv420p",
       "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", final]
subprocess.run(cmd, check=True)
print("OK", final)
