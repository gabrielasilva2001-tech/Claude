"""Supercafé Baratex — receita. Baseado na edição aprovada do tripé (v13/v14).
Novidades: título "etiqueta de preço", cartões de ingrediente que carimbam e viram uma lista
no canto (vai montando a receita), contador de scoops, legenda com destaque caramelo.
"""
import json, subprocess, os, sys

S = os.environ.get("EDIT_WORK", os.getcwd())
SKILL = "/home/user/Claude/.claude/skills/edicao-tiktok"
FONTS = f"{SKILL}/fonts"
KIT = f"{SKILL}/sons/kit"
SRC = f"{S}/bruto/IMG_7486.mov"
OUT = f"{S}/render"
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
FPS = 30
PREVIEW = "--preview" in sys.argv   # render rápido (só legendas/tempo)
VERSION = os.environ.get("V", "v1")

# (início, fim, velocidade, zoom, mudo, tag)
SEGS = [
    (22.70, 26.20, 1, 1.00, False, "gancho"),        # isso daqui é tudo que você vai precisar...
    (62.24, 65.40, 1, 1.12, False, "vem"),           # vem comigo... super café Baratex (sem o "então")
    (122.40, 124.75, 1, 1.00, False, "semdo"),       # hoje não vamos ter dó de ingredientes
    (142.95, 146.30, 1, 1.12, False, "leite_info"),  # leite em pó, de preferência desnatado...
    (155.45, 158.80, 1, 1.00, False, "leite"),       # vamos colocar 100 gramas de leite em pó
    (167.10, 170.45, 1, 1.12, False, "leite2"),      # mas esse até que tem bastante proteína (despejando)
    (192.70, 194.95, 1, 1.00, False, "cafe"),        # 30 gramas de café solúvel
    (200.45, 204.25, 1, 1.00, False, "cafe_do"),     # não precisa ter dó de café não...
    (247.40, 250.45, 1, 1.12, False, "cacau"),       # cacau em pó, vou usar esse aqui, 50%
    (250.60, 253.00, 1, 1.00, False, "cacau2"),      # e vamos colocar 20
    (257.45, 258.35, 1, 1.00, False, "cacau3"),      # gramas
    (267.75, 270.85, 1, 1.15, False, "passou"),      # passou um pouquinho. passou 2 gramas. (-> 22 g)
    (276.05, 281.15, 1, 1.12, False, "caro"),        # ai, mas se eu for comprar... mais caro
    (285.50, 290.35, 1, 1.00, False, "receitas"),    # você vai fazer quantas receitas com essa quantidade? (vira e fala no microfone)
    (291.15, 293.75, 1, 1.15, False, "pote"),        # não vai ser um pote só de super café
    (297.00, 299.20, 1, 1.20, False, "irrita"),      # então não me irrita aí da sua casa não
    (305.85, 306.45, 1, 1.00, False, "acucar"),      # açúcar,
    (308.65, 309.45, 1, 1.12, False, "adocante"),    # adoçante em pó
    (347.05, 348.70, 1, 1.12, False, "adoc8"),       # 8 gramas de adoçante
    (365.70, 366.40, 1, 1.00, False, "bicarb"),      # bicarbonato.
    (368.45, 369.62, 1, 1.12, False, "bicarb_ai"),   # ai, o bicarbonato...
    (371.85, 373.15, 1, 1.00, False, "bicarb_medo"), # eu sempre tenho medo de errar essa palavra
    (374.35, 379.70, 1, 1.12, False, "bicarb2"),     # bicarbonato pra quê? pra conserva...
    (406.65, 408.65, 1, 1.00, False, "canela"),      # fica opcional canela
    (426.50, 427.80, 1, 1.00, False, "colher_usar"), # e vamos usar ela (volta com a colher)
    (430.90, 431.70, 1, 1.15, False, "colher"),      # colher de pau.
    (434.28, 435.10, 1, 1.00, False, "mexer"),       # pra mexer.
    (436.15, 437.05, 1, 1.15, False, "uhul"),        # uhul!
    (440.75, 443.65, 1, 1.00, False, "mistura"),     # só misturar tudo. mistura bem.
    (445.85, 449.00, 1, 1.12, False, "dose"),        # e quantidade que eu tomo? eu tomo um scoop
    (548.50, 549.80, 1, 1.00, False, "scoop"),       # quanto que dá um scoop?
    (551.45, 552.45, 1, 1.12, False, "16g"),         # 16 gramas
    (483.60, 491.55, 1, 1.00, False, "agua"),        # quantidade de água que seu coração mandar... pote desse tamanho, isso aqui de água
    (572.86, 573.68, 1, 1.0, False, "conta3"),
    (574.90, 575.72, 1, 1.12, False, "conta4"),
    (576.88, 577.70, 1, 1.0, False, "conta5"),
    (578.50, 579.40, 1, 1.12, False, "conta6"),
    (581.10, 582.00, 1, 1.0, False, "conta7"),
    (583.06, 583.96, 1, 1.12, False, "conta8"),
    (585.50, 586.40, 1, 1.0, False, "conta9"),
    (588.62, 589.52, 1, 1.12, False, "conta10"),
    (592.56, 593.46, 1, 1.0, False, "conta11"),
    (596.30, 597.38, 1, 1.15, False, "dias"),        # 11, 12 dias esse aqui
    (629.35, 632.65, 1, 1.00, False, "terco"),       # viu? que não acabou nem com um terço das coisas
    (665.80, 670.35, 1, 1.12, False, "gostoso"),     # e de coração mesmo... controlar as quantidades
    (679.00, 679.95, 1, 1.00, False, "beijo"),       # beijo! -> corte seco
]
IDX = {s[5]: i for i, s in enumerate(SEGS)}

FIX = {62.32: "Vem"}  # (tempo da palavra) -> texto
FIX_TEXT = {"está": "tá", "para": "pra"}

words = [w for s in json.load(open(f"{S}/audio/IMG_7486.m.json")) for w in s["words"]]
for w in words:  # o Whisper marcou o "Beijo!" atrasado; no áudio ele vai de 679,10 a 679,45
    if round(w["start"], 2) == 679.58: w["start"], w["end"] = 679.10, 679.50

def ts(t):
    t = max(t, 0)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

# ---------- cortes mais rápidos: cada fala é quebrada nas pausas (> 0,28 s) e vira jump cuts ----------
GAP, PRE, POS = 0.28, 0.07, 0.10
SIL = [tuple(map(float, l.split())) for l in open(f"{S}/silencios.txt")]  # silencedetect -35 dB, >= 0,22 s
def tighten(seg):
    a, b, sp, z, mute, tag = seg
    if mute or tag.startswith("conta") or tag == "beijo":
        return [seg]
    # pausas reais dentro do trecho (silêncio) viram corte; deixa 0,06 s de respiro de cada lado
    cuts = [(max(s0, a), min(s1, b)) for s0, s1 in SIL if s1 > a + 0.05 and s0 < b - 0.05]
    pieces, cur = [], a
    for s0, s1 in cuts:
        if s0 - cur > 0.12: pieces.append((cur, s0 + 0.08))
        cur = max(cur, s1 - 0.09)
    if b - cur > 0.12: pieces.append((cur, b))
    pieces = [(round(x, 2), round(y, 2)) for x, y in pieces if y - x >= 0.2] or [(a, b)]
    alt = 1.0 if z > 1.0 else 1.12
    return [(x, y, sp, z if j % 2 == 0 else alt, False, tag if j == 0 else f"{tag}~{j}") for j, (x, y) in enumerate(pieces)]
CUTS = [c for seg in SEGS for c in tighten(seg)]

timeline = []
t = 0.0
for seg in CUTS:
    d = (seg[1] - seg[0]) / seg[2]
    timeline.append((seg, t, d)); t += d
TOTAL = t
END = 0.0  # sem congelar no final: corte seco depois da última palavra

FAM = {}
for i, (seg, o, d) in enumerate(timeline): FAM.setdefault(seg[5].split("~")[0], []).append(i)
def st(tag): return timeline[FAM[tag][0]][1]
def endof(tag):
    seg, o, d = timeline[FAM[tag][-1]]; return o + d
def du(tag): return endof(tag) - st(tag)
def out_time(i, src_t):
    seg, o, d = timeline[i]
    return o + (src_t - seg[0]) / seg[2]
def at(tag, src_t):
    ids = FAM[tag]
    for i in ids:  # o corte que contém esse instante (ou o próximo, se caiu numa pausa cortada)
        seg = timeline[i][0]
        if src_t < seg[1]: return out_time(i, max(src_t, seg[0]))
    return endof(tag)

# ---------- legendas das falas ----------
caps, seg_end = [], []
USED = set()
ORIG = {sg[5]: (sg[0], sg[1]) for sg in SEGS}
for i, (seg, o, d) in enumerate(timeline):
    a, b, sp, z, mute, tag = seg
    if mute or tag.startswith("conta"): continue  # contagem: o número já aparece grande
    chunk = []
    oa, ob = ORIG[tag.split("~")[0]]
    for w in [w for w in words if max(a - 0.6, oa - 0.05) <= w["start"] < min(b - 0.05, ob - 0.05) and id(w) not in USED]:
        USED.add(id(w))
        txt = FIX.get(round(w["start"], 2), w["word"].strip())
        txt = FIX_TEXT.get(txt, txt)
        if not txt: continue
        chunk.append((txt, out_time(i, max(w["start"], a)), out_time(i, min(w["end"], b))))
        if len(chunk) >= 3 or txt[-1] in ",.?!":
            caps.append(chunk); seg_end.append(o + d); chunk = []
    if chunk: caps.append(chunk); seg_end.append(o + d)
fixed = []
for k, ch in enumerate(caps):
    a, b = ch[0][1], ch[-1][2]
    nxt = caps[k + 1][0][1] if k + 1 < len(caps) else TOTAL
    fixed.append((a, min(max(b + 0.15, a + 0.35), nxt, b + 0.4, seg_end[k]), ch))
caps = fixed

# ---------- cores (BGR) ----------
PINK, BUTTER, MINT, LILAC, PEACH, LATTE = "&HE6B8F7&", "&H8CECF2&", "&HD2F0B8&", "&HF7B8CD&", "&HA8C8FF&", "&HB2D6F0&"
COFFEE, CARAMEL, CREAM = "&H1E2C4A&", "&H78C4FF&", "&HC8F4FF&"
POP = r"{\fscx30\fscy30\t(0,110,\fscx112\fscy112)\t(110,190,\fscx100\fscy100)}"

ev = []  # (layer, ini, fim, estilo, texto)
def add(a, b, style, txt, layer=1): ev.append((layer, a, b, style, txt))

# ---------- etiqueta (forma vetorial) ----------
def tag_shape(w, h):
    r = 18
    return (f"m 0 {h/2} l 64 0 l {w-r} 0 b {w-4} 0 {w} 4 {w} {r} l {w} {h-r} b {w} {h-4} {w-4} {h} {w-r} {h} "
            f"l 64 {h} l 0 {h/2}")
HOLE = "m 0 0 b 0 -14 28 -14 28 0 b 28 14 0 14 0 0"
CHECK = "m 0 13 l 6 7 l 13 14 l 28 0 l 34 6 l 13 26"

def stamp(cx, cy, rot, delay_ms=0):
    d = delay_ms
    return (r"\org(%d,%d)\fscx165\fscy165\frz%d\alpha&HFF&\t(%d,%d,\alpha&H00&)\t(%d,%d,\fscx94\fscy94\frz%d)\t(%d,%d,\fscx100\fscy100\frz%d)"
            % (cx, cy, rot - 14, d, d + 60, d, d + 170, rot + 1, d + 170, d + 260, rot))

# ---------- título: "meu / supercafé / [baratex]" ----------
T_END = 3.3  # dura a frase "isso daqui é tudo que você vai precisar..."
def slam(x, y, d, extra=""):  # bate na tela: vem grande e desfocado, assenta
    return (r"{\pos(%d,%d)\fscx175\fscy175\blur8\alpha&HFF&\t(%d,%d,\alpha&H00&)\t(%d,%d,\fscx92\fscy92\blur0)\t(%d,%d,\fscx100\fscy100)\fad(0,180)%s}"
            % (x, y, d, d + 50, d, d + 150, d + 150, d + 230, extra))
add(0.0, T_END, "Serif", slam(330, 200, 0, r"\fs96\frz5\c" + BUTTER) + "meu")
add(0.0, T_END, "Round", slam(540, 320, 120, r"\fs178\c" + LATTE) + "supercafé")
cx, cy, tw, th = 600, 495, 420, 130
TAG_T = 0.42
fade = r"\fad(0,180)"
add(TAG_T, T_END, "Shape", r"{\an5\pos(%d,%d)\c%s\shad6%s%s\p1}%s" % (cx, cy, PINK, stamp(cx, cy, -8), fade, tag_shape(tw, th)))  # largura 420: o corpo da etiqueta (sem a ponta) fica centrado em cx+32
add(TAG_T, T_END, "Shape", r"{\an5\pos(%d,%d)\c%s\shad0%s%s\p1}%s" % (cx - tw // 2 + 36, cy, COFFEE, stamp(cx, cy, -8), fade, HOLE), layer=2)
add(TAG_T, T_END, "Round", r"{\an5\pos(%d,%d)\fs90\c%s\shad0%s%s}baratex" % (cx + 32, cy - 2, COFFEE, stamp(cx, cy, -8), fade), layer=2)

# ---------- cartões de ingrediente -> lista no canto ----------
LIST_X, LIST_Y0, LIST_DY = 54, 270, 66  # abaixo da área do topo do TikTok
REVEAL_T = at("dias", 596.42)
ingredients = []
def card(t0, t1, qty, name, color, rot, same_slot=False):
    if not same_slot: ingredients.append(qty)
    k = len(ingredients) - 1
    ccx, ccy = 745, 310   # pequena, alto (fora do topo do TikTok), à direita da lista
    w = max(240, 44 * len(qty) + 96)
    out = r"\fad(0,180)"
    add(t0, t1, "Shape", r"{\an5\pos(%d,%d)\c%s\shad6%s%s\p1}%s" % (ccx, ccy, color, stamp(ccx, ccy, rot), out, tag_shape(w, 112)))
    add(t0, t1, "Shape", r"{\an5\pos(%d,%d)\c%s\shad0%s%s\p1}%s" % (ccx - w // 2 + 34, ccy, COFFEE, stamp(ccx, ccy, rot), out, r"\fscx80\fscy80" if False else HOLE), layer=2)
    add(t0, t1, "Round", r"{\an5\pos(%d,%d)\fs82\c%s\shad0%s%s}%s" % (ccx + 24, ccy, COFFEE, stamp(ccx, ccy, rot), out, qty), layer=2)
    add(t0 + 0.15, t1, "Label", r"{\an8\pos(%d,%d)\fs70\frz%d\c%s%s}" % (ccx, ccy + 66, rot // 2, CREAM, out) + POP + name)
    return LIST_Y0 + k * LIST_DY

def list_line(t_in, ly, line):
    q, n = line
    add(t_in, REVEAL_T, "Shape", r"{\an7\pos(%d,%d)\c%s\shad3\fad(120,250)\fscx30\fscy30\t(0,140,\fscx118\fscy118)\p1}%s"
        % (LIST_X, ly + 10, BUTTER, CHECK))
    add(t_in, REVEAL_T, "List", r"{\an7\pos(%d,%d)\fad(120,250)\fscx80\fscy80\t(0,140,\fscx100\fscy100)}{\c%s}%s {\c&HFFFFFF&}%s"
        % (LIST_X + 50, ly, BUTTER, q, n))

checks = []
for t0, t1, qty, name, line, color, rot in [
        (at("leite", 156.40), endof("leite2"), "100 g", "leite em pó desnatado", ("100 g", "leite em pó"), PINK, -5),
        (at("cafe", 192.76), endof("cafe_do"), "30 g", "café solúvel", ("30 g", "café solúvel"), BUTTER, 4),
        (at("cacau2", 251.30), at("passou", 270.04), "20 g", "cacau em pó 50%", None, LATTE, -4),
        (at("passou", 270.04), endof("passou"), "22 g", "cacau em pó 50%", ("22 g", "cacau 50%"), LATTE, -4),
        (st("adocante"), endof("adoc8"), "8 g", "adoçante em pó", ("8 g", "adoçante"), MINT, 5),
        (st("bicarb") + 0.1, endof("bicarb2"), "1 pitada", "de bicarbonato", ("1 pitada", "bicarbonato"), LILAC, -4),
        (at("canela", 407.22), endof("canela"), "opcional", "canela", ("opcional", "canela"), PEACH, 4)]:
    ly = card(t0, t1, qty, name, color, rot, same_slot=(qty == "22 g"))
    if line: list_line(t1 - 0.05, ly, line)  # 20 g -> 22 g: troca a etiqueta, entra na lista só a final
    checks.append(t0)

# ---------- rótulos (Caveat creme) e informação (Poppins com colchetes) ----------
def label(a, b, x, y, rot, txt): add(a, b, "Label", r"{\an5\pos(%d,%d)\frz%d}" % (x, y, rot) + POP + txt)
def info(a, b, x, y, txt):
    add(a, b, "Info", r"{\an5\pos(%d,%d)}" % (x, y) + POP + r"{\c&HE6B8F7&}[ {\c&HFFFFFF&}" + txt + r" {\c&HE6B8F7&}]")
label(at("irrita", 297.5), st("irrita") + du("irrita"), 720, 600, -6, "não me irrita!")
info(st("bicarb_medo"), endof("bicarb_medo"), 540, 1060, "bi · car · bo · na · to")
info(at("16g", 551.52), st("16g") + du("16g") + 0.2, 540, 1060, "1 scoop = 16 g")
# contador de scoops: cada número no instante em que ela fala
COUNT = [(3, "conta3"), (4, "conta4"), (5, "conta5"), (6, "conta6"), (7, "conta7"), (8, "conta8"), (9, "conta9"), (10, "conta10"), (11, "conta11")]
for k, (n, tg) in enumerate(COUNT):
    a = st(tg) + 0.1
    b = endof(tg)
    add(a, b, "Count", r"{\an5\pos(760,430)\fscx60\fscy60\t(0,90,\fscx110\fscy110)\t(90,160,\fscx100\fscy100)}%d" % n)
cstart, cend = st("conta3"), endof("conta11")
add(cstart, cend, "Label", r"{\an5\pos(760,590)\fs80\frz-3\fad(150,0)}contando os scoops...")
REVEAL = REVEAL_T
add(REVEAL, endof("dias") + 0.6 if False else endof("dias"), "Round", r"{\an5\pos(540,500)\fs150\c%s\frz-4}" % PINK + POP + r"11–12 dias")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins SemiBold,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,2,2,80,80,430,1
Style: Title,Poppins Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,-2,0,1,0,6,5,60,60,0,1
Style: Label,Caveat,104,&H00C8F4FF,&H00FFFFFF,&H00301E14,&H78000000,-1,0,0,0,100,100,0,0,1,2.5,5,5,60,60,0,1
Style: Round,Poppins Black,150,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-7,0,1,0,4,5,30,30,0,1
Style: Serif,Playfair Display SemiBold,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,0,-1,0,0,100,100,0,0,1,0,4,5,30,30,0,1
Style: Info,Poppins SemiBold,62,&H00FFFFFF,&H00FFFFFF,&H00301E14,&H78000000,0,0,0,0,100,100,0,0,1,2,4,5,60,60,0,1
Style: Shape,Poppins Black,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,6,7,0,0,0,1
Style: List,Poppins SemiBold,52,&H00FFFFFF,&H00FFFFFF,&H00301E14,&H70000000,0,0,0,0,100,100,0,0,1,2.5,3,7,0,0,0,1
Style: Count,Poppins Black,260,&H00E6B8F7,&H00FFFFFF,&H00000000,&H90000000,0,0,0,0,100,100,-6,0,1,0,6,5,0,0,0,1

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
            body.append("{\\c" + CARAMEL + "\\fscx108\\fscy108}" + t2 + "{\\c&HFFFFFF&\\fscx100\\fscy100}" if m == j else t2)
        pop = "{\\fscx85\\fscy85\\t(0,90,\\fscx100\\fscy100)}" if j == 0 else ""
        ass += f"Dialogue: 0,{ts(ea)},{ts(eb)},Cap,,0,0,0,,{pop}{' '.join(body)}\n"
for layer, a, b, style, txt in ev:
    ass += f"Dialogue: {layer},{ts(a)},{ts(b)},{style},,0,0,0,,{txt}\n"
open(f"{OUT}/legendas.ass", "w").write(ass)

# ---------- sons ----------
def synth(name, expr):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *expr, f"{OUT}/{name}.wav"], check=True)
def bell(name, notes, d=0.7, vol=1.6):
    expr = "+".join(f"{amp}*sin(2*PI*{fr}*(t-{s0}))*exp(-{dec}*(t-{s0}))*gte(t,{s0})" for fr, amp, dec, s0 in notes)
    synth(name, ["-f", "lavfi", "-i", f"aevalsrc='{expr}':s=48000:d={d}", "-af",
                 f"afade=t=in:d=0.003,aecho=0.8:0.4:45|90:0.25|0.12,afade=t=out:st={d-0.15}:d=0.15,pan=stereo|c0=c0|c1=c0,volume={vol}"])
bell("plim", [(1568, 0.5, 7, 0), (2349, 0.3, 9, 0), (3136, 0.12, 12, 0)])
bell("bling", [(1318.5, 0.45, 9, 0), (1975.5, 0.5, 7, 0.07), (2637, 0.15, 11, 0.07)], d=0.8)
bell("check", [(1760, 0.5, 30, 0), (2637, 0.55, 22, 0.07), (5274, 0.15, 40, 0.07)], d=0.4, vol=1.3)

sfx = []  # (nome, pico na timeline, pico dentro do som, volume, pasta)
for c in checks: sfx.append(("check", c + 0.05, 0.0, 0.45, "out"))           # cartão carimba -> check
sfx += [
    ("whoosh", st("semdo"), 0.05, 0.5, "kit"),                                 # zoom in
    ("whoosh", st("irrita"), 0.05, 0.55, "kit"),                               # zoom forte
    ("plim", at("irrita", 297.5), 0.0, 0.35, "out"),                           # "não me irrita!"
    ("ui", st("bicarb_medo"), 0.0, 0.5, "kit"),                             # [ bi·car·bo·na·to ]
    ("ui", at("16g", 551.52), 0.0, 0.5, "kit"),                                # [ 1 scoop = 16 g ]
    ("obturador", st("mistura"), 0.05, 0.45, "kit"),                           # troca de etapa: misturar
    ("obturador", st("conta3"), 0.05, 0.45, "kit"),                          # troca de etapa: contagem
    ("riser", REVEAL, 1.4, 0.5, "kit"),                                        # tensão antes do "11–12 dias"
    ("hit", REVEAL + 0.02, 0.0, 0.55, "kit"),                                  # revelação
    ("whoosh", 0.12, 0.05, 0.5, "kit"),                                       # "supercafé" bate na tela
    ("hit", TAG_T + 0.17, 0.0, 0.5, "kit"),                                    # etiqueta "baratex" carimba
]
for n, tg in COUNT:                                                            # cada número do contador
    sfx.append(("clique", st(tg) + 0.1, 0.0, 0.3, "kit"))

if PREVIEW:
    print(f"duração {TOTAL:.1f}s + {END}s")
    for a, b, ch in caps: print(f"{a:6.2f} {' '.join(c[0] for c in ch)}")
    sys.exit(0)

# ---------- render ----------
# fala muito perto do microfone (estoura): recupera o pico cortado e abaixa para o nível das outras falas
FIXAUDIO = {"pote": "adeclip,volume=-6dB,acompressor=threshold=0.25:ratio=3:attack=5:release=80,",
            "irrita": "volume=-3dB,"}
inputs, fc, vlabels = [], [], []
MEZ = f"{OUT}/trechos"; os.makedirs(MEZ, exist_ok=True)
for i, (seg, o, d) in enumerate(timeline):
    a, b, sp, z, mute, tag = seg
    mez = f"{MEZ}/t{i:02d}_{a:.2f}_{b:.2f}_{z}.mkv"
    if not os.path.exists(mez):
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a), "-i", SRC, "-t", f"{b - a:.3f}",
                        "-vf", f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})/2.6,scale={W}:{H}:flags=lanczos,setsar=1",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", mez + ".tmp.mkv"], check=True)
        os.rename(mez + ".tmp.mkv", mez)
    k = len(inputs) // 2; inputs += ["-i", mez]
    L = b - a
    fc.append(f"[{k}:v]trim=0:{L:.3f},setpts=(PTS-STARTPTS)/{sp},fps={FPS}[v{i}]")
    if mute:
        fc.append(f"[{k}:a]atrim=0:{L:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"asetrate=96000,aresample=48000,atempo=2.0,volume=0.5,atrim=0:{d:.3f},apad=whole_dur={d:.3f},"
                  f"afade=t=in:d=0.08,afade=t=out:st={max(d-0.1,0):.3f}:d=0.1[a{i}]")
    else:
        fc.append(f"[{k}:a]atrim=0:{L:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"{FIXAUDIO.get(tag.split('~')[0], '')}afade=t=in:d=0.02,afade=t=out:st={max(d-0.03,0):.3f}:d=0.03[a{i}]")
    vlabels.append(f"[v{i}][a{i}]")
n = len(timeline)
ass_path = f"{OUT}/legendas.ass"
fc.append("".join(vlabels) + f"concat=n={n}:v=1:a=1[vc][ac]")
fc.append(f"[vc]subtitles='{ass_path}':fontsdir={FONTS}[vout]")  # sem filtro de cor, sem fade: corte seco
fc.append("[ac]anull[acp]")
mix = ["[acp]"]
for j, (name, peak, inner, vol, where) in enumerate(sfx):
    idx = len(inputs) // 2; inputs += ["-i", f"{KIT if where == 'kit' else OUT}/{name}.wav"]
    start = peak - inner
    cut = max(-start, 0)
    ms = int(max(start, 0) * 1000)
    fc.append(f"[{idx}:a]atrim=start={cut:.3f},asetpts=PTS-STARTPTS,volume={vol},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{j}]"); mix.append(f"[s{j}]")
fc.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.6dB,alimiter=limit=0.89:level=false[aout]")

open(f"{OUT}/filtro.txt", "w").write(";".join(fc))
cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *inputs, "-filter_complex_script", f"{OUT}/filtro.txt",
       "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-maxrate", "25M", "-bufsize", "50M",
       "-profile:v", "high", "-level", "4.2", "-g", str(FPS * 2),
       "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-movflags", "+faststart", f"{OUT}/supercafe_{VERSION}.mp4"]
subprocess.run(cmd, check=True)
print(f"OK duração {TOTAL:.1f}s + {END}s, {len(caps)} legendas")
