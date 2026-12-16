"""Logo minimale di Cotrari e sfondo della schermata principale.
Uso: python3 gen_logo.py <cartella_grafica> <cartella_font>
"""
import os, sys, math, io
import cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT, FONTS = sys.argv[1], sys.argv[2]
ORO = "#B08D3C"
ORO_CHIARO = "#D9BB6A"
BLU = "#2B3F5E"
CREMA = "#F7F1E3"


def svg_png(svg, w, h):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=w, output_height=h))).convert("RGBA")

# ------------------------------------------------------------ emblema
def emblema():
    cx, cy = 300, 300            # tela 600x420
    p = []
    # raggiera: raggi sottili alternati, come quella della statua del Santuario
    for i in range(2, 39):
        a = math.pi + i * math.pi / 40
        r0, r1 = 92, (200 if i % 2 == 0 else 150)
        if i % 4 == 0:
            r1 = 230
        p.append(f'<line x1="{cx+r0*math.cos(a):.1f}" y1="{cy+r0*math.sin(a):.1f}" x2="{cx+r1*math.cos(a):.1f}" y2="{cy+r1*math.sin(a):.1f}" stroke="{ORO}" stroke-width="{2.2 if i % 4 == 0 else 1.3}" stroke-linecap="round" opacity="{0.9 if i % 2 == 0 else 0.55}"/>')
    p.append(f'<path d="M{cx-86} {cy} A86 86 0 0 1 {cx+86} {cy}" fill="none" stroke="{ORO}" stroke-width="2"/>')
    # tre carte a ventaglio
    def carta(rot, icona):
        return (f'<g transform="rotate({rot} {cx} {cy+120})">'
                f'<rect x="{cx-38}" y="{cy-60}" width="76" height="116" rx="9" fill="{CREMA}" stroke="{ORO}" stroke-width="3"/>'
                f'<rect x="{cx-31}" y="{cy-53}" width="62" height="102" rx="5" fill="none" stroke="{ORO}" stroke-width="1"/>'
                f'{icona}</g>')
    coppa = (f'<path d="M{cx-14} {cy-22} H{cx+14} Q{cx+14} {cy} {cx+3} {cy+3} V{cy+14} Q{cx+10} {cy+16} {cx+11} {cy+21} H{cx-11} Q{cx-10} {cy+16} {cx-3} {cy+14} V{cy+3} Q{cx-14} {cy} {cx-14} {cy-22} Z" fill="none" stroke="{BLU}" stroke-width="2.2" stroke-linejoin="round"/>')
    spada = (f'<path d="M{cx} {cy-30} L{cx+4} {cy-22} V{cy+12} H{cx-4} V{cy-22} Z" fill="none" stroke="{BLU}" stroke-width="2.2" stroke-linejoin="round"/>'
             f'<path d="M{cx-13} {cy+12} H{cx+13}" stroke="{BLU}" stroke-width="2.6" stroke-linecap="round"/>'
             f'<path d="M{cx} {cy+13} V{cy+24}" stroke="{BLU}" stroke-width="2.6"/><circle cx="{cx}" cy="{cy+27}" r="3" fill="none" stroke="{BLU}" stroke-width="2"/>')
    raggi_sole = "".join(f'<line x1="{cx+17*math.cos(a):.1f}" y1="{cy-2+17*math.sin(a):.1f}" x2="{cx+23*math.cos(a):.1f}" y2="{cy-2+23*math.sin(a):.1f}" stroke="{BLU}" stroke-width="1.6"/>'
                         for a in [k * math.pi / 6 for k in range(12)])
    denaro = (f'<circle cx="{cx}" cy="{cy-2}" r="13" fill="none" stroke="{BLU}" stroke-width="2.2"/>'
              f'<path d="M{cx} {cy-10} L{cx+3} {cy-5} L{cx+8} {cy-2} L{cx+3} {cy+1} L{cx} {cy+6} L{cx-3} {cy+1} L{cx-8} {cy-2} L{cx-3} {cy-5} Z" fill="{BLU}"/>' + raggi_sole)
    p.append(carta(-26, coppa))
    p.append(carta(26, spada))
    p.append(carta(0, denaro))
    # piccola corona sopra
    p.append(f'<path d="M{cx-20} {cy-74} L{cx-24} {cy-98} L{cx-10} {cy-86} L{cx} {cy-104} L{cx+10} {cy-86} L{cx+24} {cy-98} L{cx+20} {cy-74} Z" fill="{CREMA}" stroke="{ORO}" stroke-width="2.4" stroke-linejoin="round"/>'
             f'<circle cx="{cx}" cy="{cy-108}" r="3.2" fill="{ORO}"/>')
    # rami d'ulivo a linee: foglie disposte lungo la tangente del ramo
    for verso in (-1, 1):
        P0 = (cx + verso * 8, cy + 104)
        P1 = (cx + verso * 130, cy + 108)
        P2 = (cx + verso * 190, cy + 18)
        p.append(f'<path d="M{P0[0]} {P0[1]} Q{P1[0]} {P1[1]} {P2[0]} {P2[1]}" fill="none" stroke="{ORO}" stroke-width="2" stroke-linecap="round"/>')
        for k in range(8):
            t = 0.12 + k * 0.11
            bx = (1-t)**2*P0[0] + 2*(1-t)*t*P1[0] + t*t*P2[0]
            by = (1-t)**2*P0[1] + 2*(1-t)*t*P1[1] + t*t*P2[1]
            dx = 2*(1-t)*(P1[0]-P0[0]) + 2*t*(P2[0]-P1[0])
            dy = 2*(1-t)*(P1[1]-P0[1]) + 2*t*(P2[1]-P1[1])
            tang = math.degrees(math.atan2(dy, dx))
            for lato in (-1, 1):
                rot = tang + lato * 40
                lx = bx + 11 * math.cos(math.radians(rot))
                ly = by + 11 * math.sin(math.radians(rot))
                p.append(f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="12" ry="3.8" fill="{CREMA}" stroke="{ORO}" stroke-width="1.5" transform="rotate({rot:.1f} {lx:.1f} {ly:.1f})"/>')
            if k in (2, 5):
                p.append(f'<ellipse cx="{bx:.1f}" cy="{by+7:.1f}" rx="3.2" ry="4" fill="{BLU}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="440" viewBox="0 0 600 440">{"".join(p)}</svg>'

# ------------------------------------------------------------ testo
def testo_spaziato(draw, centro_x, y, testo, font, spazio, fill):
    larghezze = [draw.textlength(c, font=font) for c in testo]
    totale = sum(larghezze) + spazio * (len(testo) - 1)
    x = centro_x - totale / 2
    for c, w in zip(testo, larghezze):
        draw.text((x, y), c, font=font, fill=fill)
        x += w + spazio
    return totale


def logo(scala=2):
    W, H = 1400 * scala, 780 * scala
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    em = svg_png(emblema(), 600 * scala, 440 * scala)
    img.alpha_composite(em, (W // 2 - em.width // 2, 0))

    # scritta COTRARI con sfumatura oro (maschera + gradiente)
    font = ImageFont.truetype(os.path.join(FONTS, "Cinzel-SemiBold.ttf"), 150 * scala)
    maschera = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(maschera)
    y_titolo = 430 * scala
    testo_spaziato(dm, W / 2, y_titolo, "COTRARI", font, 22 * scala, 255)
    grad = Image.new("RGBA", (W, H))
    gd = ImageDraw.Draw(grad)
    a, b = (217, 187, 106), (150, 115, 42)
    for y in range(H):
        t = min(1, max(0, (y - y_titolo - 20 * scala) / (150 * scala)))
        gd.line([(0, y), (W, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3)) + (255,))
    ombra = Image.new("RGBA", (W, H), (43, 63, 94, 0))
    ombra.putalpha(maschera.point(lambda v: v * 0.35).filter(ImageFilter.GaussianBlur(6 * scala)))
    img.alpha_composite(ombra, (0, 4 * scala))
    grad.putalpha(maschera)
    img.alpha_composite(grad)

    d = ImageDraw.Draw(img)
    # filetto con stellina
    y_linea = 640 * scala
    for verso in (-1, 1):
        d.line([(W / 2 + verso * 40 * scala, y_linea), (W / 2 + verso * 330 * scala, y_linea)], fill=ORO, width=2 * scala)
        d.ellipse([W / 2 + verso * 330 * scala - 4 * scala, y_linea - 4 * scala, W / 2 + verso * 330 * scala + 4 * scala, y_linea + 4 * scala], fill=ORO)
    s = 14 * scala
    d.polygon([(W / 2, y_linea - s), (W / 2 + s * 0.3, y_linea - s * 0.3), (W / 2 + s, y_linea), (W / 2 + s * 0.3, y_linea + s * 0.3),
               (W / 2, y_linea + s), (W / 2 - s * 0.3, y_linea + s * 0.3), (W / 2 - s, y_linea), (W / 2 - s * 0.3, y_linea - s * 0.3)], fill=ORO)
    sotto = ImageFont.truetype(os.path.join(FONTS, "Cinzel-Regular.ttf"), 36 * scala)
    testo_spaziato(d, W / 2, 672 * scala, "UN ROGUELIKE DI SCOPA", sotto, 12 * scala, BLU)
    return img.resize((1400, 780), Image.LANCZOS)

# ------------------------------------------------------------ sfondo col lungomare
def sfondo(W=1600, H=1000):
    linee = "#6F8199"
    p = []
    oriz = 800
    # cielo e mare calmo: solo velature leggerissime
    p.append(f'<defs><linearGradient id="c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBF7EE"/><stop offset="0.75" stop-color="#F1EADB"/><stop offset="1" stop-color="#E9DFC8"/></linearGradient>'
             f'<linearGradient id="m" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C9D6E0" stop-opacity="0.55"/><stop offset="1" stop-color="#C9D6E0" stop-opacity="0"/></linearGradient></defs>')
    p.append(f'<rect width="{W}" height="{H}" fill="url(#c)"/>')
    p.append(f'<rect x="0" y="{oriz}" width="{W}" height="70" fill="url(#m)"/>')
    p.append(f'<line x1="0" y1="{oriz}" x2="{W}" y2="{oriz}" stroke="{linee}" stroke-width="1.2" opacity="0.6"/>')
    # colline lontane a destra
    p.append(f'<path d="M1080 {oriz} Q1180 {oriz-34} 1280 {oriz-22} T1480 {oriz-30} T1600 {oriz-14}" fill="none" stroke="{linee}" stroke-width="1.2" opacity="0.45"/>')
    # linea della spiaggia
    p.append(f'<path d="M260 {oriz+60} Q800 {oriz+20} {W} {oriz+40}" fill="none" stroke="{linee}" stroke-width="1" opacity="0.4"/>')
    # ringhiera con i rosoni, come sul lungomare
    yr, yb = 905, 975
    p.append(f'<line x1="0" y1="{yr}" x2="{W}" y2="{yr}" stroke="{linee}" stroke-width="2" opacity="0.55"/>')
    p.append(f'<line x1="0" y1="{yb}" x2="{W}" y2="{yb}" stroke="{linee}" stroke-width="2" opacity="0.55"/>')
    for x in range(0, W + 1, 200):
        p.append(f'<rect x="{x-9}" y="{yr-12}" width="18" height="{yb-yr+24}" fill="#F1EADB" stroke="{linee}" stroke-width="1.6" opacity="0.7"/>')
        for k in (1, 2, 3):
            rx = x + k * 50
            ry = (yr + yb) / 2
            p.append(f'<circle cx="{rx}" cy="{ry}" r="24" fill="none" stroke="{linee}" stroke-width="1.3" opacity="0.5"/>')
            for a in range(6):
                ang = a * math.pi / 3
                p.append(f'<ellipse cx="{rx+11*math.cos(ang):.1f}" cy="{ry+11*math.sin(ang):.1f}" rx="10" ry="4" fill="none" stroke="{linee}" stroke-width="1" opacity="0.4" transform="rotate({math.degrees(ang):.0f} {rx+11*math.cos(ang):.1f} {ry+11*math.sin(ang):.1f})"/>')
    # palme a sinistra (tronco curvo e fronde a linee)
    def palma(x, y, h, piega):
        out = f'<path d="M{x} {y} Q{x+piega} {y-h*0.6} {x+piega*1.4} {y-h}" fill="none" stroke="{linee}" stroke-width="3" opacity="0.6"/>'
        tx, ty = x + piega * 1.4, y - h
        for ang in (-170, -140, -110, -70, -40, -10, 15, 200):
            a = math.radians(ang)
            ex, ey = tx + 95 * math.cos(a), ty + 95 * math.sin(a) + 40
            mx, my = tx + 50 * math.cos(a), ty + 50 * math.sin(a) - 18
            out += f'<path d="M{tx:.0f} {ty:.0f} Q{mx:.0f} {my:.0f} {ex:.0f} {ey:.0f}" fill="none" stroke="{linee}" stroke-width="1.8" opacity="0.55"/>'
        return out
    p.append(palma(70, 900, 430, 30))
    p.append(palma(210, 900, 360, 22))
    p.append(palma(330, 900, 300, 14))
    # lampione
    p.append(f'<path d="M30 900 V560 Q30 520 70 520" fill="none" stroke="{linee}" stroke-width="2.4" opacity="0.55"/>'
             f'<path d="M58 522 L82 522 L78 540 L62 540 Z" fill="none" stroke="{linee}" stroke-width="1.6" opacity="0.55"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(p)}</svg>'


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    logo().save(os.path.join(OUT, "logo.png"), optimize=True)
    svg_png(sfondo(), 1600, 1000).convert("RGB").save(os.path.join(OUT, "sfondo_titolo.png"), optimize=True)
    print("ok")
