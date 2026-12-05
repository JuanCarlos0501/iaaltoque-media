"""Plantilla v2 de IA al Toque: gancho con el resultado, chat animado, resultado real, números y cierre.

Uso: python3 make_reel_v2.py guion.json salida.mp4 [voz.mp3 [voz.align.json]]
Sin voz genera un avance mudo con tiempos estimados (14,5 caracteres por segundo).

guion.json (v2):
{
  "titulo": "...", "descripcion": "...", "hashtags": [...],
  "result": {"title": "Horario de estudio", "cols": ["Días", "Materia", "Qué haces"],
             "rows": [["1-3", "Matemática", "Teoría + ejercicios"], ...], "focus": [0, 1]},
  "scenes": [
    {"type": "hook", "title": "4 exámenes en 14 días", "hi": "14 días", "pill": "Horario hecho con IA gratis", "say": "..."},
    {"type": "prompt", "tool": "ChatGPT o Gemini (gratis)", "prompt": "texto exacto del prompt", "say": "..."},
    {"type": "result", "say": "..."},
    {"type": "numbers", "items": [["4", "exámenes"], ["14", "días"], ["2 h", "al día"]], "say": "..."},
    {"type": "tip", "badge": "EL TRUCO", "text": "Me atrasé un día: reordena el horario", "say": "..."},
    {"type": "cta", "keyword": "ESTUDIO", "line": "y te paso el prompt", "say": "..."}
  ]
}
La voz lee los "say" unidos con una línea en blanco (narration()). Nunca uses los signos < ni >.
"""
import sys, json, math, subprocess, pathlib, re

from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from brand import KUSI  # noqa: E402

W, H, FPS = 1080, 1920, 30
BG1, BG2 = (10, 14, 32), (18, 26, 58)
CYAN, ORANGE, YELLOW, WHITE = (34, 211, 238), (255, 138, 48), (255, 214, 10), (255, 255, 255)
MUTED, PANEL, PANEL2, LINE = (170, 178, 210), (24, 30, 56), (34, 42, 74), (52, 62, 100)
FD = "/usr/share/fonts/truetype/google-fonts/"
WORK = pathlib.Path("/tmp/iaaltoque_v2")
CPS = 14.5  # caracteres por segundo estimados sin alineación


_FONTS = {}


def font(size, w="Bold"):
    """Poppins con respaldo: si falta un grosor (p. ej. SemiBold) usa el más cercano disponible."""
    key = (size, w)
    if key not in _FONTS:
        for cand in (w, {"SemiBold": "Bold", "Medium": "Regular"}.get(w, "Bold"), "Bold"):
            p = pathlib.Path(f"{FD}Poppins-{cand}.ttf")
            if p.exists():
                _FONTS[key] = ImageFont.truetype(str(p), size)
                break
        else:
            # Poppins instalada en otra ruta (p. ej. el entorno de producción): pedírsela a fontconfig
            try:
                style = {"SemiBold": "Bold", "Medium": "Medium"}.get(w, w)
                fp = subprocess.check_output(["fc-match", "-f", "%{file}", f"Poppins:style={style}"], text=True).strip()
                _FONTS[key] = ImageFont.truetype(fp, size)
            except Exception:
                _FONTS[key] = ImageFont.truetype("DejaVuSans-Bold.ttf", size)
    return _FONTS[key]


def narration(spec):
    return "\n\n".join(s["say"].strip() for s in spec["scenes"])


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def lerp(a, b, x):
    return a + (b - a) * x


# ---------- tiempos ----------
def char_times(text, align, total):
    if align and align.get("alignment"):
        a = align["alignment"]
        st = a["character_start_times_seconds"]
        if len(st) == len(text):
            return st
    # estimado: proporcional a los caracteres, con pausa en los saltos de escena
    out, t = [], 0.25
    for ch in text:
        out.append(t)
        t += 0.55 if ch == "\n" else (0.18 if ch in ".,:;?!" else 1 / CPS)
    k = (total - 0.6) / max(t, 1e-6) if total else 1
    return [x * k for x in out]


def build_timeline(spec, align, audio_dur):
    text = narration(spec)
    est_total = audio_dur or (sum(len(s["say"]) for s in spec["scenes"]) / CPS + 2.2)
    ct = char_times(text, align, est_total)
    scenes, pos = [], 0
    for i, s in enumerate(spec["scenes"]):
        say = s["say"].strip()
        start = ct[pos] if pos < len(ct) else est_total
        end_pos = pos + len(say)
        end = ct[end_pos + 2] if end_pos + 2 < len(ct) else est_total
        scenes.append((start if i else 0.0, end))
        words = []
        for m in re.finditer(r"\S+", say):
            words.append((m.group(), ct[min(pos + m.start(), len(ct) - 1)]))
        s["_words"] = words
        pos = end_pos + 2
    total = est_total + 0.4
    scenes[-1] = (scenes[-1][0], total)
    return scenes, total


# ---------- dibujo ----------
def background():
    bg = Image.new("RGB", (W, H), BG1)
    d = ImageDraw.Draw(bg)
    for y in range(H):
        c = tuple(int(lerp(BG1[i], BG2[i], y / H)) for i in range(3))
        d.line([(0, y), (W, y)], fill=c)
    for x in range(0, W, 90):
        d.line([(x, 0), (x, H)], fill=(26, 34, 66))
    for y in range(0, H, 90):
        d.line([(0, y), (W, y)], fill=(26, 34, 66))
    return bg


def text_w(d, s, f):
    return d.textlength(s, font=f)


def wrap(d, s, f, maxw):
    lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if text_w(d, t, f) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rr(d, box, r, fill, outline=None, width=2):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def header(d):
    f = font(40)
    s1, s2 = "IA ", "al Toque"
    x = (W - text_w(d, s1 + s2, f)) / 2
    d.text((x, 110), s1, font=f, fill=WHITE)
    d.text((x + text_w(d, s1, f), 110), s2, font=f, fill=CYAN)


def table(d, res, x0, y0, w, reveal=1.0, focus=None, scale=1.0):
    cols, rows = res["cols"], res["rows"]
    fh, fb = font(int(34 * scale)), font(int(29 * scale), "Medium")
    rh = int(78 * scale)
    widths = [0.22, 0.33, 0.45]
    rr(d, (x0, y0, x0 + w, y0 + rh * (len(rows) + 1) + int(30 * scale)), int(26 * scale), PANEL, LINE)
    y = y0 + int(15 * scale)
    cx = x0 + int(24 * scale)
    for c, cw in zip(cols, widths):
        d.text((cx, y + rh * 0.22), c, font=fh, fill=CYAN)
        cx += int((w - 100 * scale) * cw)
    shown = reveal * len(rows)
    for i, row in enumerate(rows):
        y += rh
        a = max(0.0, min(1.0, shown - i))
        if a <= 0:
            break
        if focus and i in focus:
            rr(d, (x0 + 10, y + 4, x0 + w - 10, y + rh - 4), int(16 * scale), (40, 62, 96))
        d.line([(x0 + 16, y), (x0 + w - 16, y)], fill=LINE, width=2)
        cx = x0 + int(24 * scale)
        col = tuple(int(lerp(PANEL[k], WHITE[k], a)) for k in range(3))
        for j, (c, cw) in enumerate(zip(row, widths)):
            ff = fh if j == 1 else fb
            d.text((cx, y + rh * 0.24), c, font=ff, fill=(YELLOW if (focus and i in focus and j == 0) else col))
            cx += int((w - 100 * scale) * cw)
        if a >= 1 and reveal < 1.02:
            pop = min(1.0, (shown - i - 1) * 3 + 0.4) if shown - i < 1.4 else 1.0
            sz = int(34 * scale * max(0.3, pop))
            check(d, x0 + w - int(52 * scale), y + rh // 2 - sz // 2, sz)
    return y + rh


def pill(d, text, cy, fill=ORANGE, tc=BG1, size=42):
    f = font(size)
    tw = text_w(d, text, f)
    x0 = (W - tw) / 2 - 34
    rr(d, (x0, cy - size * 0.85, x0 + tw + 68, cy + size * 0.85), int(size * 0.85), fill)
    d.text(((W - tw) / 2, cy - size * 0.68), text, font=f, fill=tc)


def title_hi(d, s, hi, cy, size=96):
    while size > 60 and text_w(d, s, font(size)) > 940:
        size -= 4
    f = font(size)
    lines = wrap(d, s, f, 960)
    for k, ln in enumerate(lines):
        y = cy + k * size * 1.12
        x = (W - text_w(d, ln, f)) / 2
        if hi and hi in ln:
            a, b = ln.split(hi, 1)
            for part, colr in ((a, WHITE), (hi, YELLOW), (b, WHITE)):
                d.text((x, y), part, font=f, fill=colr)
                x += text_w(d, part, f)
        else:
            d.text((x, y), ln, font=f, fill=WHITE)
    return cy + len(lines) * size * 1.12


def chat_window(d, top=300, bottom=1330):
    rr(d, (50, top, W - 50, bottom), 40, (16, 21, 42), LINE, 3)
    d.ellipse((90, top + 34, 112, top + 56), fill=(255, 95, 86))
    d.ellipse((126, top + 34, 148, top + 56), fill=(255, 189, 46))
    d.ellipse((162, top + 34, 184, top + 56), fill=(39, 201, 63))
    d.text((216, top + 24), "Chat con IA", font=font(34, "SemiBold"), fill=MUTED)
    d.line([(50, top + 86), (W - 50, top + 86)], fill=LINE, width=2)
    rr(d, (90, bottom - 110, W - 90, bottom - 34), 38, PANEL2)
    d.text((130, bottom - 94), "Escribe tu mensaje…", font=font(32, "Regular"), fill=(110, 118, 150))
    d.ellipse((W - 160, bottom - 104, W - 96, bottom - 40), fill=CYAN)
    d.polygon([(W - 140, bottom - 88), (W - 112, bottom - 72), (W - 140, bottom - 56)], fill=BG1)


def tap(d, x, y, q):
    """Toque de dedo: círculo que se expande y se desvanece (q de 0 a 1)."""
    if 0 < q < 1:
        r = 20 + 70 * q
        a = int(255 * (1 - q))
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, a), width=8)
        d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=(255, 255, 255, int(160 * (1 - q))))


def check(d, x, y, sz, colr=(74, 222, 128)):
    d.ellipse((x, y, x + sz, y + sz), fill=colr)
    d.line([(x + sz * .25, y + sz * .52), (x + sz * .43, y + sz * .7), (x + sz * .76, y + sz * .32)], fill=BG1, width=max(3, sz // 7))


def scene_hook(d, s, spec, p, t):
    y = title_hi(d, s["title"], s.get("hi"), 250 - 40 * (1 - ease(p * 4)))
    if s.get("pill"):
        pill(d, s["pill"], y + 70)
    sc = lerp(1.05, 1.15, ease(p * 1.5))
    w = min(1000, int(900 * sc))
    table(d, spec["result"], (W - w) // 2, int(y + 150), w, reveal=ease(p * 2.2), focus=None, scale=sc)


def scene_prompt(d, s, spec, p, t):
    chat_window(d)
    d.text((90, 410), s.get("tool", "Tu IA gratis"), font=font(30, "SemiBold"), fill=CYAN)
    f = font(46, "Medium")
    full = "“" + s["prompt"] + "”"
    n = int(len(full) * ease(min(1, p * 1.25)))
    shown = full[:n] + ("|" if int(t * 3) % 2 == 0 and n < len(full) else "")
    lines = wrap(d, shown or " ", f, 760)
    bh = 44 + len(lines) * 64
    x1 = W - 90
    rr(d, (x1 - 820, 470, x1, 470 + bh), 32, (30, 92, 120))
    for k, ln in enumerate(lines):
        d.text((x1 - 790, 492 + k * 64), ln, font=f, fill=WHITE)
    tap(d, W - 128, 1330 - 72, (p - 0.80) / 0.15)
    if p > 0.85:
        d.text((90, 520 + bh), "Pensando…" if int(t * 2) % 2 else "Pensando", font=font(32, "Medium"), fill=MUTED)


def scene_result(d, s, spec, p, t):
    chat_window(d)
    d.text((90, 410), "Respuesta de la IA (ejemplo)", font=font(30, "SemiBold"), fill=CYAN)
    table(d, spec["result"], 70, 480, 940, reveal=ease(p * 1.6), focus=spec["result"].get("focus") if p > 0.55 else None, scale=1.15)


def scene_numbers(d, s, spec, p, t):
    items = s["items"]
    d.text(((W - text_w(d, "En números", font(54))) / 2, 330), "En números", font=font(54), fill=MUTED)
    for k, (big, small) in enumerate(items):
        a = ease((p * len(items) * 1.4) - k)
        if a <= 0:
            continue
        y = 470 + k * 290
        rr(d, (140, y, W - 140, y + 240), 36, PANEL, LINE)
        m = re.match(r"(\d+)(.*)", big)
        shown = f"{int(int(m.group(1)) * a)}{m.group(2)}" if m else big
        fb = font(130)
        d.text((200, y + 30), shown, font=fb, fill=YELLOW)
        d.text((200 + text_w(d, big, fb) + 40, y + 90), small, font=font(56, "SemiBold"), fill=WHITE)


def scene_tip(d, s, spec, p, t):
    pill(d, s.get("badge", "EL TRUCO"), 420)
    chat_window(d, 560, 1330)
    f = font(52, "Medium")
    full = "“" + s["text"] + "”"
    n = int(len(full) * ease(min(1, p * 1.6)))
    lines = wrap(d, full[:n] or " ", f, 760)
    bh = 44 + len(lines) * 70
    rr(d, (W - 90 - 820, 690, W - 90, 690 + bh), 32, (30, 92, 120))
    for k, ln in enumerate(lines):
        d.text((W - 90 - 790, 712 + k * 70), ln, font=f, fill=WHITE)
    if p > 0.6:
        d.text((90, 740 + bh), "✓ Horario reordenado", font=font(50), fill=(74, 222, 128))


def scene_cta(d, s, spec, p, t):
    f1 = font(70)
    s1 = "Comenta"
    d.text(((W - text_w(d, s1, f1)) / 2, 520), s1, font=f1, fill=WHITE)
    pulse = 1 + 0.05 * math.sin(t * 6)
    fk = font(int(150 * pulse))
    kw = s["keyword"]
    kwid = text_w(d, kw, fk)
    rr(d, ((W - kwid) / 2 - 50, 640, (W + kwid) / 2 + 50, 640 + 220 * pulse), 50, YELLOW)
    d.text(((W - kwid) / 2, 650), kw, font=fk, fill=BG1)
    f2 = font(60, "SemiBold")
    d.text(((W - text_w(d, s["line"], f2)) / 2, 940), s["line"], font=f2, fill=WHITE)
    s3 = "y sigue a IA al Toque"
    d.text(((W - text_w(d, s3, font(46, "Medium"))) / 2, 1050), s3, font=font(46, "Medium"), fill=CYAN)
    rr(d, (90, 1180, W - 90, 1290), 55, PANEL2, LINE)
    typed = kw[:int(len(kw) * ease((p - 0.15) * 2.5))]
    d.text((150, 1206), typed or "Añade un comentario…", font=font(46 if typed else 36, "Bold" if typed else "Regular"), fill=WHITE if typed else (110, 118, 150))
    d.ellipse((W - 190, 1195, W - 110, 1275), fill=CYAN)
    d.polygon([(W - 165, 1215), (W - 128, 1235), (W - 165, 1255)], fill=BG1)
    tap(d, W - 150, 1235, (p - 0.58) / 0.2)


DRAW = {"hook": scene_hook, "prompt": scene_prompt, "result": scene_result,
        "numbers": scene_numbers, "tip": scene_tip, "cta": scene_cta}


def captions(d, words, t):
    if not words:
        return
    idx = max([i for i, (_, wt) in enumerate(words) if wt <= t] or [0])
    g0 = (idx // 4) * 4
    group = words[g0:g0 + 4]
    f = font(74)
    sp = text_w(d, " ", f)
    total = sum(text_w(d, w.upper(), f) for w, _ in group) + sp * (len(group) - 1)
    if total > 1000:
        f = font(int(74 * 1000 / total))
        sp = text_w(d, " ", f)
        total = sum(text_w(d, w.upper(), f) for w, _ in group) + sp * (len(group) - 1)
    x, y = (W - total) / 2, 1450
    for k, (w, _) in enumerate(group):
        colr = YELLOW if g0 + k == idx else WHITE
        d.text((x, y), w.upper(), font=f, fill=colr, stroke_width=7, stroke_fill=(0, 0, 0))
        x += text_w(d, w.upper(), f) + sp


KUSI_POS = {  # (x centro, y base) por escena; Kusi viaja entre ellas
    "hook": (880, 1420), "prompt": (190, 1430), "result": (890, 1430),
    "numbers": (900, 1420), "tip": (190, 1430), "cta": (890, 590)}
KUSI_SAY = {"hook": "¡Mira esto!", "prompt": "Copia esto", "result": "¡En segundos!",
            "numbers": "Así de fácil", "tip": "Truco pro", "cta": "¡Comenta!"}


def kusi_frame(kusi, scenes, spec, si, p, t, a):
    """Devuelve (imagen, x, y) de Kusi: viaja, flota, 'habla' con cada palabra y reacciona."""
    s = spec["scenes"][si]
    typ = s["type"]
    tx, ty = KUSI_POS.get(typ, (180, 1430))
    if si > 0:
        px, py = KUSI_POS.get(spec["scenes"][si - 1]["type"], (180, 1430))
        k = ease((t - a) / 0.5)
        x, y = lerp(px, tx, k), lerp(py, ty, k) - 90 * math.sin(math.pi * min(1, (t - a) / 0.5))  # salto en arco
    else:
        k = ease(t / 0.45)
        x, y = tx, lerp(H + 200, ty, k)  # entra desde abajo
    y += 14 * math.sin(t * 2 * math.pi * 1.1)  # flota
    talk = 0.0
    for _, wt in s.get("_words", []):
        if 0 <= t - wt < 0.14:
            talk = 1 - (t - wt) / 0.14
    sc = 1 + 0.07 * talk
    ang = 6 * math.sin(t * 2 * math.pi * 0.8)
    if typ == "result" and 0.35 < p < 0.6:  # salta de alegría con el resultado
        y -= 70 * math.sin(math.pi * (p - 0.35) / 0.25)
        sc *= 1.08
    if typ == "cta":  # saluda moviéndose de lado a lado
        ang = 16 * math.sin(t * 2 * math.pi * 1.6)
        sc *= 1.15
    if typ in ("prompt", "tip"):  # se inclina hacia el chat
        ang += -10 if tx < W / 2 else 10
    pop = min(1.0, 0.6 + (t - a) / 0.35) if si > 0 else 1.0
    img = kusi.resize((int(kusi.width * sc * pop), int(kusi.height * sc * pop)), Image.BICUBIC)
    img = img.rotate(ang, resample=Image.BICUBIC, expand=True)
    return img, int(x - img.width / 2), int(y - img.height)


def kusi_bubble(d, typ, x, ytop, q, text=None):
    text = text or KUSI_SAY.get(typ)
    if not text or q <= 0:
        return
    f = font(int(38 * min(1, q * 1.5)) or 1)
    tw = text_w(d, text, f)
    bx = min(max(40, x - tw / 2 - 30), W - tw - 100)
    by = ytop - 90
    rr(d, (bx, by, bx + tw + 60, by + 70), 35, WHITE)
    d.polygon([(x - 14, by + 68), (x + 14, by + 68), (x, by + 92)], fill=WHITE)
    d.text((bx + 30, by + 12), text, font=f, fill=BG1)


def kusi_png():
    WORK.mkdir(parents=True, exist_ok=True)
    svg = WORK / "kusi.svg"
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="480" viewBox="0 0 400 480">{KUSI}</svg>')
    out = WORK / "kusi.png"
    subprocess.run(["rsvg-convert", "-w", "210", "-o", str(out), str(svg)], check=True)
    return Image.open(out).convert("RGBA")


def duration(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).strip())


def main():
    spec_p, out = sys.argv[1], sys.argv[2]
    voz = sys.argv[3] if len(sys.argv) > 3 else None
    align = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
    spec = json.load(open(spec_p))
    audio_dur = duration(voz) if voz else None
    times, total = build_timeline(spec, align, audio_dur)
    bg, kusi = background(), kusi_png()
    nfr = int(total * FPS)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    cmd += (["-i", voz] if voz else ["-f", "lavfi", "-t", f"{total:.2f}", "-i", "anullsrc=r=44100:cl=stereo"])
    cmd += ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(nfr):
        t = fi / FPS
        si = max(i for i, (a, _) in enumerate(times) if a <= t)
        a, b = times[si]
        p = (t - a) / max(b - a, 0.01)
        s = spec["scenes"][si]
        layer = bg.copy()
        d = ImageDraw.Draw(layer, "RGBA")
        header(d)
        DRAW[s["type"]](d, s, spec, p, t)
        # cámara: acercamiento lento continuo en cada escena (movimiento constante)
        z = 1 + 0.045 * ease(p)
        if z > 1.001:
            cw, ch = W / z, H / z
            cx, cy = W / 2, H * (0.42 if s["type"] in ("prompt", "result", "tip") else 0.5)
            box = (int(cx - cw / 2), int(max(0, cy - ch / 2)), int(cx + cw / 2), int(max(0, cy - ch / 2) + ch))
            layer = layer.crop(box).resize((W, H), Image.BILINEAR)
        # entrada de escena: barrido corto
        if t - a < 0.18 and si > 0:
            layer = Image.blend(layer, bg, 1 - (t - a) / 0.18)
        d = ImageDraw.Draw(layer, "RGBA")
        captions(d, s["_words"], t)
        d.rounded_rectangle((60, 46, W - 60, 56), 5, fill=(40, 48, 84))
        d.rounded_rectangle((60, 46, 60 + (W - 120) * t / total, 56), 5, fill=CYAN)
        kimg, kx, ky = kusi_frame(kusi, times, spec, si, p, t, a)
        layer.paste(kimg, (kx, ky), kimg)
        bq = (t - a - 0.45) / 0.25
        if bq > 0 and t - a < 2.6:
            kusi_bubble(d, s["type"], kx + kimg.width // 2, ky, bq, s.get("kusi"))
        try:
            ff.stdin.write(layer.tobytes())
        except BrokenPipeError:  # -shortest corta al terminar la voz
            break
    try:
        ff.stdin.close()
    except BrokenPipeError:
        pass
    ff.wait()
    print(f"ok {out} {total:.1f}s")


if __name__ == "__main__":
    main()
