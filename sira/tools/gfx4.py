"""Madrasa Sira lesson graphics, native 1920x1080, olive + gold palette (MADARIJ)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1080
PRATA = f"{HERE}/Prata-Regular.ttf"
MARCK = f"{HERE}/MarckScript-Regular.ttf"
LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
INTER = "/usr/share/fonts/opentype/inter/Inter-Regular.otf"
INTER_SB = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
ARAB = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

CREAM = (250, 246, 236, 255)
BEIGE = (232, 220, 194, 255)
BLUE = (222, 186, 112, 255)   # warm gold from the MADARIJ madrasa logo (was light blue)
SAGE = (178, 190, 136, 255)
OLIVE_DK = (24, 30, 18)
OLIVE = (62, 74, 42)
SALAWAT = "صلى الله عليه وسلم"


def F(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f


def canvas(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def salawat(size, color=BLUE):
    f = ImageFont.truetype(ARAB, max(18, int(size * 0.72)))
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    b = d.textbbox((0, 0), SALAWAT, font=f, direction="rtl", language="ar")
    h = int(size * 1.25)
    im = Image.new("RGBA", (b[2] - b[0] + 14, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((7 - b[0], (h - (b[3] - b[1])) / 2 - b[1]), SALAWAT, font=f, fill=color,
                           direction="rtl", language="ar")
    return im


def layout(text, f, maxw, size):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    sp = d.textlength(" ", font=f)
    lines, cur, w = [], [], 0
    for para in text.split("\n"):
        for word in para.split(" "):
            if not word: continue
            toks = []
            parts = word.split("ﷺ")
            for i, p in enumerate(parts):
                if p: toks.append(("t", p, d.textlength(p, font=f)))
                if i < len(parts) - 1: toks.append(("s", None, salawat(size).width))
            ww = sum(t[2] for t in toks)
            if cur and w + sp + ww > maxw:
                lines.append(cur); cur, w = [], 0
            if cur: cur.append(("sp", None, sp)); w += sp
            cur += toks; w += ww
        if cur: lines.append(cur); cur, w = [], 0
    return lines


def draw_lines(img, lines, f, size, x, y, lh, color, align="left", maxw=0, shadow=True):
    d = ImageDraw.Draw(img)
    if shadow:
        sh = canvas(); sd = ImageDraw.Draw(sh)
    for line in lines:
        lw = sum(t[2] for t in line)
        cx = x + ((maxw - lw) / 2 if align == "center" else 0)
        for kind, txt, w in line:
            if kind == "t":
                if shadow: sd.text((cx + 2, y + 3), txt, font=f, fill=(0, 0, 0, 160))
                d.text((cx, y), txt, font=f, fill=color)
            elif kind == "s":
                img.alpha_composite(salawat(size), (int(cx), int(y - size * 0.02)))
            cx += w
        y += lh
    if shadow:
        sh = sh.filter(ImageFilter.GaussianBlur(4)); base = canvas(); base.alpha_composite(sh); base.alpha_composite(img)
        img.paste(base)
    return y


def tracked(d, x, y, text, f, fill, tr=6, center_w=None):
    total = sum(d.textlength(c, font=f) + tr for c in text) - tr
    if center_w: x = x + (center_w - total) / 2
    for c in text:
        d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + tr
    return total


def veil(img, rgb, a_top, a_bot, start=0.0):
    g = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y / H - start) / max(1e-6, 1 - start))
        g.putpixel((0, y), int(a_top + (a_bot - a_top) * (t ** 1.3)))
    g = g.resize((W, H))
    layer = Image.new("RGBA", (W, H), rgb + (255,)); layer.putalpha(g)
    img.alpha_composite(layer)


def side_veil(img, rgb, a_left, width=0.6):
    g = Image.new("L", (W, 1))
    for x in range(W):
        t = min(1.0, x / (W * width))
        g.putpixel((x, 0), int(a_left * (1 - t) ** 1.5))
    g = g.resize((W, H))
    layer = Image.new("RGBA", (W, H), rgb + (255,)); layer.putalpha(g)
    img.alpha_composite(layer)


def ornament(d, cx, y, half=110, col=BLUE):
    d.line((cx - half, y, cx - 16, y), fill=col, width=2)
    d.line((cx + 16, y, cx + half, y), fill=col, width=2)
    d.polygon([(cx, y - 8), (cx + 8, y), (cx, y + 8), (cx - 8, y)], fill=SAGE)


def logo_mark(h):
    m = Image.open(f"{HERE}/logo_madarij_madrasa.png")
    return m.resize((int(m.width * h / m.height), h), Image.LANCZOS)


def badge(path):
    """Corner mark during the film: the school name in Latin letters."""
    img = canvas()
    d = ImageDraw.Draw(img)
    f = F(PRATA, 38); text = "MADARIJ"; tr = 10
    w = sum(d.textlength(ch, font=f) for ch in text) + tr * (len(text) - 1)
    x, y = W - 72 - w, H - 92
    sh = canvas(); ds = ImageDraw.Draw(sh)
    tracked(ds, x + 2, y + 3, text, f, (8, 12, 6, 200), tr)
    sh = sh.filter(ImageFilter.GaussianBlur(5)); img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    tracked(d, x, y, text, f, CREAM + (225,) if len(CREAM) == 3 else CREAM, tr)
    dy = y + 52; d.line((x + w - 64, dy, x + w, dy), fill=BLUE, width=2)
    img.save(path)


# ---------------- cards ----------------
def title_card(path, label, title, sub=None):
    """Opening screen: MADARIJ madrasa logo on top, lesson label and topic underneath (no blue)."""
    img = canvas(); veil(img, OLIVE_DK, 80, 250, 0.0)
    m = logo_mark(300); img.alpha_composite(m, ((W - m.width) // 2, 175))
    d = ImageDraw.Draw(img)
    tracked(d, 0, 540, label, F(INTER_SB, 30), BLUE, 10, W)
    for fs in range(92, 58, -4):                      # shrink long titles so the line (with ﷺ) fits
        ft = F(PRATA, fs); ss = int(fs * 0.62)
        lines = layout(title, ft, 9999, ss); tw = sum(t[2] for t in lines[0])
        if tw <= 1500: break
    draw_lines(img, lines[:1], ft, ss, (W - tw) / 2, 590 + (92 - fs) * 0.4, 0, CREAM)
    d = ImageDraw.Draw(img)
    ornament(d, W // 2, 740)
    img.save(path)


def section_card(path, label, title):
    img = canvas(); side_veil(img, OLIVE_DK, 215, 0.62); veil(img, OLIVE_DK, 0, 120, 0.5)
    d = ImageDraw.Draw(img)
    f = F(PRATA, 82)
    lines = layout(title, f, 1300, 82)
    y = min(826, 1000 - 100 * len(lines))   # lift long titles so they stay inside the frame
    tracked(d, 130, y - 66, label, F(INTER_SB, 28), BEIGE, 9)
    d.line((130, y - 20, 230, y - 20), fill=BLUE, width=3)
    draw_lines(img, lines, f, 82, 130, y, 100, CREAM)
    img.save(path)


def feature_card(path, num, title, label="ОСОБЕННОСТЬ СИРЫ"):
    """Numbered feature over live footage: big numeral + title, lower left."""
    img = canvas(); side_veil(img, OLIVE_DK, 200, 0.55); veil(img, OLIVE_DK, 0, 110, 0.55)
    d = ImageDraw.Draw(img)
    fn = F(PRATA, 250)
    nw = d.textlength(str(num), font=fn)
    draw_lines(img, [[("t", str(num), nw)]], fn, 250, 120, 600, 0, BLUE)
    d = ImageDraw.Draw(img)
    x = max(300, int(120 + nw + 50))
    tracked(d, x, 728, label, F(INTER_SB, 26), BEIGE, 8)
    f = F(PRATA, 66)
    lines = layout(title, f, min(900 if x <= 300 else 1150, 1820 - x), 66)
    draw_lines(img, lines, f, 66, x, 770, 82, CREAM)
    img.save(path)


def quote_card(path, label, text, ref=None):
    img = Image.new("RGBA", (W, H), OLIVE_DK + (165,))
    d = ImageDraw.Draw(img)
    size = 60 if len(text) < 120 else (52 if len(text) < 220 else 46)
    f = F(LORA_I, size, 450)
    lines = layout("«" + text + "»", f, 1400, size)
    lh = int(size * 1.48); top = (H - len(lines) * lh) / 2 + 10
    tracked(d, 0, top - 120, label, F(INTER_SB, 28), BEIGE, 9, W)
    ornament(d, W // 2, top - 58)
    y = draw_lines(img, lines, f, size, 260, top, lh, CREAM, "center", 1400)
    if ref:
        d = ImageDraw.Draw(img); fr = F(INTER, 30); rw = d.textlength(ref, font=fr)
        d.text(((W - rw) / 2, y + 34), ref, font=fr, fill=BLUE)
    img.save(path)


def term_card(path, word, definition):
    img = canvas(); side_veil(img, OLIVE_DK, 225, 0.6)
    d = ImageDraw.Draw(img)
    tracked(d, 140, 340, "ЗАПОМНИМ СЛОВО", F(INTER_SB, 26), BEIGE, 8)
    fw = F(PRATA, 150)
    draw_lines(img, [[("t", word, d.textlength(word, font=fw))]], fw, 150, 132, 380, 0, BLUE)
    d = ImageDraw.Draw(img)
    d.line((140, 590, 260, 590), fill=SAGE, width=3)
    f = F(LORA_I, 50, 450)
    draw_lines(img, layout(definition, f, 820, 50), f, 50, 140, 620, 72, CREAM)
    img.save(path)


def question_card(path, text, n=None):
    img = Image.new("RGBA", (W, H), OLIVE_DK + (150,))
    panel = canvas(); pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle((200, 280, 1720, 800), 40, fill=(56, 66, 38, 228), outline=(222, 186, 112, 170), width=3)
    img.alpha_composite(panel); d = ImageDraw.Draw(img)
    d.ellipse((275, 450, 455, 630), outline=BLUE, width=4)
    fq = F(PRATA, 120); qw = d.textlength("?", font=fq); d.text((365 - qw / 2, 452), "?", font=fq, fill=BLUE)
    tracked(d, 530, 350, "ВОПРОС ДЛЯ РАЗМЫШЛЕНИЯ", F(INTER_SB, 27), BEIGE, 8)
    f = F(PRATA, 52); lines = layout(text, f, 1080, 52); lh = 76
    draw_lines(img, lines, f, 52, 530, 545 - len(lines) * lh / 2 + 10, lh, CREAM, shadow=False)
    d = ImageDraw.Draw(img); d.text((530, 728), "Остановите видео и подумайте", font=F(INTER, 26), fill=(250, 246, 236, 150))
    img.save(path)


def dua_card(path, text):
    img = Image.new("RGBA", (W, H), (14, 26, 46, 175))
    d = ImageDraw.Draw(img)
    fl = F(MARCK, 86); lw = d.textlength("Дуа", font=fl)
    d.text(((W - lw) / 2, 175), "Дуа", font=fl, fill=BLUE)
    ornament(d, W // 2, 300, 140)
    f = F(LORA_I, 50, 450)
    lines = layout(text, f, 1300, 50); lh = 76
    y = draw_lines(img, lines, f, 50, 310, 350, lh, CREAM, "center", 1300)
    img.save(path)


def list_card(path, label, items):
    img = Image.new("RGBA", (W, H), OLIVE_DK + (205,))
    d = ImageDraw.Draw(img)
    tracked(d, 0, 130, label, F(INTER_SB, 30), BEIGE, 9, W)
    ornament(d, W // 2, 190)
    f = F(INTER, 40); y = 270
    for i, it in enumerate(items, 1):
        d.ellipse((300, y - 4, 370, y + 66), outline=BLUE, width=3)
        fn = F(PRATA, 44); nw = d.textlength(str(i), font=fn); d.text((335 - nw / 2, y + 2), str(i), font=fn, fill=BLUE)
        lines = layout(it, f, 1180, 40)
        y = draw_lines(img, lines, f, 40, 420, y + 6, 58, CREAM, shadow=False) + 48
        d = ImageDraw.Draw(img)
    img.save(path)


def end_card(path, label, next_title, salam):
    img = canvas(); veil(img, OLIVE_DK, 30, 230, 0.2)
    m = logo_mark(170); img.alpha_composite(m, ((W - m.width) // 2, 340))
    d = ImageDraw.Draw(img)
    tracked(d, 0, 540, label, F(INTER_SB, 28), BEIGE, 9, W)
    fl = F(PRATA, 76)
    lines = layout(next_title, fl, 1700, 76)          # handles ﷺ as a small Arabic salawat
    w = sum(t[2] for t in lines[0])
    draw_lines(img, lines[:1], fl, 76, (W - w) / 2, 585, 0, CREAM)
    d = ImageDraw.Draw(img); ornament(d, W // 2, 712)
    fs = F(MARCK, 46); sw = d.textlength(salam, font=fs)
    d.text(((W - sw) / 2, 740), salam, font=fs, fill=BLUE)
    img.save(path)
