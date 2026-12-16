"""Genera la grafica in stile "affresco di chiesa del Sud" per Cotrari.
Uso: python3 gen_affresco.py <cartella_grafica>
Produce PNG: carte_affresco/<seme>_<v>.png, dorso.png, ritratti/<id>.png, muro.png
"""
import os, sys, math, random, io
import cairosvg
from PIL import Image, ImageFilter, ImageChops, ImageDraw, ImageEnhance, ImageOps

OUT = sys.argv[1]
W, H = 240, 360
SCALA = 2                     # disegno a risoluzione doppia, poi riduco
random.seed(7)

INTONACO = "#E9DCC0"
INCHIOSTRO = "#3A2A1E"
OCRA = "#C8963E"
ORO = "#C9A13B"
ORO_SCURO = "#8C6A1C"
TERRA = "#8E3B2E"
LAPIS = "#2F4F7F"
SALVIA = "#6E7F4E"
CIELO = "#A9BCC4"
INCARNATO = "#D9B08C"
BRUNO = "#4A3426"
OLIVA = "#7D8A5A"

SEMI = {
    "denari": {"col": "#9A6A16", "manto": "#B8862B", "veste": "#E3C98A"},
    "coppe": {"col": TERRA, "manto": "#9C3B2C", "veste": "#D9A07E"},
    "spade": {"col": LAPIS, "manto": "#35598A", "veste": "#B9C6CF"},
    "bastoni": {"col": "#4F6B2E", "manto": "#5E7339", "veste": "#CDBE8E"},
}

# ---------------------------------------------------------------- simboli
def simbolo(seme):
    """Simbolo del seme in un riquadro 100x100."""
    if seme == "denari":
        raggi = "".join(
            f'<line x1="{50+30*math.cos(a):.1f}" y1="{50+30*math.sin(a):.1f}" x2="{50+46*math.cos(a):.1f}" y2="{50+46*math.sin(a):.1f}" stroke="{ORO}" stroke-width="3"/>'
            for a in [i * math.pi / 8 for i in range(16)])
        return (raggi +
                f'<circle cx="50" cy="50" r="31" fill="{OCRA}" stroke="{BRUNO}" stroke-width="3"/>'
                f'<circle cx="50" cy="50" r="23" fill="#E2BE63" stroke="{ORO_SCURO}" stroke-width="2"/>'
                f'<path d="M50 34 L54 46 L66 50 L54 54 L50 66 L46 54 L34 50 L46 46 Z" fill="{TERRA}" stroke="{BRUNO}" stroke-width="1.5"/>')
    if seme == "coppe":
        return (f'<path d="M18 14 H82 Q84 50 56 60 V74 Q70 78 74 90 H26 Q30 78 44 74 V60 Q16 50 18 14 Z" fill="{ORO}" stroke="{BRUNO}" stroke-width="3.5" stroke-linejoin="round"/>'
                f'<path d="M22 20 H78 Q78 44 50 52 Q22 44 22 20 Z" fill="{TERRA}" opacity="0.85"/>'
                f'<path d="M26 26 Q50 36 74 26" fill="none" stroke="#E2BE63" stroke-width="3"/>'
                f'<circle cx="50" cy="67" r="4" fill="{TERRA}"/>'
                f'<path d="M30 86 H70" stroke="{ORO_SCURO}" stroke-width="3"/>')
    if seme == "spade":
        return (f'<path d="M50 2 L57 14 V64 H43 V14 Z" fill="#C9CFC8" stroke="{BRUNO}" stroke-width="3" stroke-linejoin="round"/>'
                f'<line x1="50" y1="12" x2="50" y2="60" stroke="#8D9A9E" stroke-width="2.5"/>'
                f'<path d="M20 62 Q50 72 80 62 L80 70 Q50 80 20 70 Z" fill="{ORO}" stroke="{BRUNO}" stroke-width="3"/>'
                f'<rect x="44" y="73" width="12" height="15" fill="{TERRA}" stroke="{BRUNO}" stroke-width="2.5"/>'
                f'<circle cx="50" cy="93" r="6" fill="{ORO}" stroke="{BRUNO}" stroke-width="2.5"/>')
    if seme == "bastoni":  # ramo d'ulivo nodoso con foglie e olive
        foglie = ""
        for i, (x, y, r) in enumerate([(56, 18, -30), (40, 30, 200), (58, 44, -20), (38, 58, 210), (57, 70, -35)]):
            col = OLIVA if i % 2 else "#9AA77A"
            foglie += f'<ellipse cx="{x}" cy="{y}" rx="12" ry="4.5" fill="{col}" stroke="{BRUNO}" stroke-width="1.2" transform="rotate({r} {x} {y})"/>'
        olive = "".join(f'<ellipse cx="{x}" cy="{y}" rx="3.6" ry="4.5" fill="#3D3A2A"/>' for x, y in [(64, 26), (33, 40), (64, 54)])
        return (f'<path d="M44 98 Q40 70 46 50 Q52 30 46 4 Q54 2 56 8 Q60 32 54 52 Q48 72 54 98 Z" fill="#7A5634" stroke="{BRUNO}" stroke-width="3" stroke-linejoin="round"/>'
                f'<path d="M48 80 Q50 76 52 80 M47 40 Q50 36 53 40" stroke="{BRUNO}" stroke-width="2" fill="none"/>'
                + foglie + olive)
    raise ValueError(seme)


def usa(seme, cx, cy, s):
    return f'<g transform="translate({cx-50*s:.1f},{cy-50*s:.1f}) scale({s:.3f})">{simbolo(seme)}</g>'

# ---------------------------------------------------------------- animali e paesaggi
def pecora(x, y, s=1.0, verso=1):
    lana = "".join(f'<circle cx="{x+dx*s*verso:.1f}" cy="{y+dy*s:.1f}" r="{7*s:.1f}" fill="#EFE8D6" stroke="#9C9282" stroke-width="{1*s:.1f}"/>'
                   for dx, dy in [(-10, 0), (-3, -4), (4, -3), (10, 0), (-6, 4), (3, 4)])
    zampe = "".join(f'<line x1="{x+dx*s*verso:.1f}" y1="{y+6*s:.1f}" x2="{x+dx*s*verso:.1f}" y2="{y+15*s:.1f}" stroke="{BRUNO}" stroke-width="{2*s:.1f}"/>' for dx in (-8, -3, 4, 9))
    testa = f'<ellipse cx="{x+17*s*verso:.1f}" cy="{y-3*s:.1f}" rx="{5*s:.1f}" ry="{4*s:.1f}" fill="#4A3F36"/>'
    return zampe + lana + testa


def mucca(x, y, s=1.0, verso=1):
    v = verso
    return (
        "".join(f'<line x1="{x+dx*s*v:.1f}" y1="{y+8*s:.1f}" x2="{x+dx*s*v:.1f}" y2="{y+22*s:.1f}" stroke="{BRUNO}" stroke-width="{3*s:.1f}"/>' for dx in (-14, -8, 9, 15))
        + f'<rect x="{x-18*s:.1f}" y="{y-6*s:.1f}" width="{36*s:.1f}" height="{17*s:.1f}" rx="{7*s:.1f}" fill="#E8E0CF" stroke="{BRUNO}" stroke-width="{1.4*s:.1f}"/>'
        + f'<ellipse cx="{x-4*s*v:.1f}" cy="{y:.1f}" rx="{6*s:.1f}" ry="{4*s:.1f}" fill="#6B4A2E"/>'
        + f'<ellipse cx="{x+9*s*v:.1f}" cy="{y+4*s:.1f}" rx="{4*s:.1f}" ry="{3*s:.1f}" fill="#6B4A2E"/>'
        + f'<ellipse cx="{x+22*s*v:.1f}" cy="{y-4*s:.1f}" rx="{6*s:.1f}" ry="{5*s:.1f}" fill="#E8E0CF" stroke="{BRUNO}" stroke-width="{1.4*s:.1f}"/>'
        + f'<path d="M{x+19*s*v:.1f} {y-9*s:.1f} q{-2*s*v:.1f} {-5*s:.1f} {-6*s*v:.1f} {-5*s:.1f} M{x+25*s*v:.1f} {y-9*s:.1f} q{2*s*v:.1f} {-5*s:.1f} {6*s*v:.1f} {-5*s:.1f}" stroke="{BRUNO}" stroke-width="{1.6*s:.1f}" fill="none"/>'
        + f'<line x1="{x-18*s*v:.1f}" y1="{y-2*s:.1f}" x2="{x-23*s*v:.1f}" y2="{y+10*s:.1f}" stroke="{BRUNO}" stroke-width="{1.5*s:.1f}"/>'
    )


def ulivo(x, y, s=1.0):
    chioma = "".join(f'<ellipse cx="{x+dx*s:.1f}" cy="{y+dy*s:.1f}" rx="{rx*s:.1f}" ry="{ry*s:.1f}" fill="{c}" opacity="0.95"/>'
                     for dx, dy, rx, ry, c in [(-12, -34, 14, 10, OLIVA), (10, -38, 15, 11, "#8E9A6C"), (0, -48, 14, 10, "#9AA77A"), (-2, -30, 12, 8, "#6F7C50")])
    return (f'<path d="M{x-5*s:.1f} {y:.1f} Q{x-8*s:.1f} {y-14*s:.1f} {x-2*s:.1f} {y-22*s:.1f} Q{x+4*s:.1f} {y-30*s:.1f} {x-4*s:.1f} {y-36*s:.1f} '
            f'L{x+2*s:.1f} {y-36*s:.1f} Q{x+10*s:.1f} {y-26*s:.1f} {x+4*s:.1f} {y-16*s:.1f} Q{x+2*s:.1f} {y-8*s:.1f} {x+6*s:.1f} {y:.1f} Z" fill="#6B4E33" stroke="{BRUNO}" stroke-width="{1*s:.1f}"/>'
            + chioma)


def sterpaglia(x, y, s=1.0):
    return "".join(f'<path d="M{x:.1f} {y:.1f} q{dx*s:.1f} {-8*s:.1f} {dx*1.6*s:.1f} {-14*s:.1f}" stroke="#8A6A3A" stroke-width="{1.3*s:.1f}" fill="none"/>' for dx in (-6, -3, 0, 3, 6))


def fico_uva(x, y, s=1.0):
    uva = "".join(f'<circle cx="{x+dx*s:.1f}" cy="{y+dy*s:.1f}" r="{3.2*s:.1f}" fill="#5A3A5E" stroke="#2E1E30" stroke-width="{0.6*s:.1f}"/>'
                  for dx, dy in [(0, 0), (6, 0), (3, 5), (-3, 5), (9, 5), (0, 10), (6, 10), (3, 15)])
    return (uva + f'<ellipse cx="{x+20*s:.1f}" cy="{y+8*s:.1f}" rx="{6*s:.1f}" ry="{7*s:.1f}" fill="#6B3B4A"/>'
            f'<circle cx="{x-12*s:.1f}" cy="{y+9*s:.1f}" r="{6*s:.1f}" fill="#D9822B" stroke="{BRUNO}" stroke-width="{0.8*s:.1f}"/>'
            f'<ellipse cx="{x+5*s:.1f}" cy="{y-5*s:.1f}" rx="{8*s:.1f}" ry="{3*s:.1f}" fill="{OLIVA}"/>')


def paesaggio(seme, y0, x0=30, x1=210, ricco=True):
    """Fascia di paesaggio dal livello y0 fino al fondo della nicchia (y=318)."""
    yb = 318
    out = ""
    if seme == "spade":  # il mare
        out += f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{yb-y0}" fill="#5E7E9C"/>'
        for i in range(5):
            yy = y0 + 6 + i * (yb - y0) / 5
            out += f'<path d="M{x0} {yy:.1f} q10 -4 20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0 t20 0" stroke="#C9D6DC" stroke-width="1.6" fill="none" opacity="0.7"/>'
        if ricco:
            out += (f'<path d="M150 {y0+6} L170 {y0+6} L166 {y0+12} L154 {y0+12} Z" fill="{BRUNO}"/>'
                    f'<path d="M160 {y0+5} V{y0-16} L172 {y0+3} Z" fill="#EADBB8" stroke="{BRUNO}" stroke-width="1"/>')
    elif seme == "bastoni":  # colline aride, sterpaglia, ulivi, pecore
        out += f'<path d="M{x0} {y0+8} Q90 {y0-6} 140 {y0+4} T{x1} {y0} V{yb} H{x0} Z" fill="#C9A66B"/>'
        out += f'<path d="M{x0} {y0+22} Q110 {y0+10} {x1} {y0+24} V{yb} H{x0} Z" fill="#B48C52"/>'
        for xx in range(x0 + 10, x1, 26):
            out += sterpaglia(xx + random.randint(-4, 4), y0 + 30 + random.randint(0, 14), 0.8)
        if ricco:
            out += ulivo(60, y0 + 30, 0.7) + pecora(160, y0 + 30, 0.7, -1)
    elif seme == "coppe":  # vigne e alberi da frutto
        out += f'<path d="M{x0} {y0+6} Q120 {y0-8} {x1} {y0+6} V{yb} H{x0} Z" fill="#9AA06A"/>'
        for i in range(4):
            yy = y0 + 14 + i * 9
            out += f'<path d="M{x0} {yy} Q120 {yy-6} {x1} {yy}" stroke="#5E6B3A" stroke-width="2" stroke-dasharray="3 4" fill="none"/>'
        if ricco:
            for xx in (52, 186):
                out += (f'<rect x="{xx-2}" y="{y0-10}" width="4" height="16" fill="#6B4E33"/>'
                        f'<circle cx="{xx}" cy="{y0-16}" r="11" fill="#6F7C50"/>'
                        + "".join(f'<circle cx="{xx+dx}" cy="{y0-16+dy}" r="2.6" fill="#D9822B"/>' for dx, dy in [(-5, -3), (4, -5), (0, 3), (6, 2)]))
    else:  # denari: campi di grano e una mucca
        out += f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{yb-y0}" fill="#D8B56A"/>'
        for xx in range(x0 + 4, x1, 7):
            out += f'<line x1="{xx}" y1="{y0+4}" x2="{xx-2}" y2="{yb}" stroke="#B38A3C" stroke-width="1.2" opacity="0.7"/>'
        if ricco:
            out += mucca(170, y0 + 18, 0.75, -1)
    return out

# ---------------------------------------------------------------- il "santo"
def santo(cx, top, seme_col, veste, manto, tipo="giovane", attributo=None, s=1.0):
    """Figura a mezzo busto in stile affresco: aureola, volto, veste, manto.
    tipo: giovane | barba | vecchio | donna | velata | coppola | cappuccio | calvo
    """
    def X(v): return cx + v * s
    def Y(v): return top + v * s
    out = ""
    # aureola
    out += (f'<circle cx="{X(0)}" cy="{Y(34)}" r="{34*s}" fill="{ORO}" opacity="0.92"/>'
            f'<circle cx="{X(0)}" cy="{Y(34)}" r="{34*s}" fill="none" stroke="{ORO_SCURO}" stroke-width="{2.5*s}"/>'
            f'<circle cx="{X(0)}" cy="{Y(34)}" r="{28*s}" fill="none" stroke="#E2C873" stroke-width="{1.2*s}" stroke-dasharray="{3*s} {3*s}"/>')
    # corpo: veste e manto
    out += (f'<path d="M{X(-46)} {Y(150)} Q{X(-44)} {Y(84)} {X(-16)} {Y(72)} L{X(16)} {Y(72)} Q{X(44)} {Y(84)} {X(46)} {Y(150)} Z" fill="{veste}" stroke="{BRUNO}" stroke-width="{1.6*s}"/>'
            f'<path d="M{X(-48)} {Y(150)} Q{X(-50)} {Y(90)} {X(-18)} {Y(72)} Q{X(-10)} {Y(104)} {X(-22)} {Y(150)} Z" fill="{manto}" stroke="{BRUNO}" stroke-width="{1.6*s}"/>'
            f'<path d="M{X(48)} {Y(150)} Q{X(50)} {Y(90)} {X(18)} {Y(72)} Q{X(10)} {Y(104)} {X(22)} {Y(150)} Z" fill="{manto}" stroke="{BRUNO}" stroke-width="{1.6*s}"/>'
            f'<path d="M{X(-18)} {Y(72)} Q{X(-10)} {Y(104)} {X(-22)} {Y(150)} M{X(18)} {Y(72)} Q{X(10)} {Y(104)} {X(22)} {Y(150)}" stroke="{ORO}" stroke-width="{2.4*s}" fill="none"/>'
            f'<path d="M{X(-8)} {Y(90)} Q{X(0)} {Y(120)} {X(-6)} {Y(148)} M{X(8)} {Y(92)} Q{X(2)} {Y(122)} {X(8)} {Y(148)}" stroke="{BRUNO}" stroke-width="{0.9*s}" opacity="0.5" fill="none"/>'
            f'<path d="M{X(-12)} {Y(72)} Q{X(0)} {Y(82)} {X(12)} {Y(72)}" stroke="{BRUNO}" stroke-width="{1.4*s}" fill="none"/>')
    # collo e volto
    out += (f'<rect x="{X(-7)}" y="{Y(56)}" width="{14*s}" height="{18*s}" fill="{INCARNATO}"/>'
            f'<ellipse cx="{X(0)}" cy="{Y(40)}" rx="{17*s}" ry="{21*s}" fill="{INCARNATO}" stroke="{BRUNO}" stroke-width="{1.4*s}"/>')
    # capelli / copricapo (dietro gli occhi)
    capelli = {"giovane": "#5A3A22", "barba": "#4A3020", "vecchio": "#C9C2B4", "donna": "#3A2418", "calvo": "#8F877A",
               "coppola": "#4A3020", "velata": "#2A2420", "cappuccio": "#4A3020"}[tipo]
    if tipo in ("giovane", "barba", "vecchio", "donna", "coppola", "calvo"):
        if tipo == "calvo":
            out += f'<path d="M{X(-17)} {Y(36)} Q{X(-19)} {Y(46)} {X(-15)} {Y(52)} M{X(17)} {Y(36)} Q{X(19)} {Y(46)} {X(15)} {Y(52)}" stroke="{capelli}" stroke-width="{4*s}" fill="none"/>'
        else:
            out += f'<path d="M{X(-18)} {Y(44)} Q{X(-22)} {Y(16)} {X(0)} {Y(17)} Q{X(22)} {Y(16)} {X(18)} {Y(44)} Q{X(14)} {Y(28)} {X(0)} {Y(26)} Q{X(-14)} {Y(28)} {X(-18)} {Y(44)} Z" fill="{capelli}"/>'
        if tipo == "donna":
            out += f'<path d="M{X(-18)} {Y(40)} Q{X(-24)} {Y(62)} {X(-16)} {Y(74)} M{X(18)} {Y(40)} Q{X(24)} {Y(62)} {X(16)} {Y(74)}" stroke="{capelli}" stroke-width="{6*s}" fill="none"/>'
    if tipo == "velata":
        out += f'<path d="M{X(-26)} {Y(78)} Q{X(-28)} {Y(14)} {X(0)} {Y(14)} Q{X(28)} {Y(14)} {X(26)} {Y(78)} L{X(16)} {Y(70)} Q{X(18)} {Y(28)} {X(0)} {Y(26)} Q{X(-18)} {Y(28)} {X(-16)} {Y(70)} Z" fill="{capelli}" stroke="{BRUNO}" stroke-width="{1*s}"/>'
    if tipo == "cappuccio":
        out += f'<path d="M{X(-26)} {Y(80)} Q{X(-30)} {Y(10)} {X(0)} {Y(10)} Q{X(30)} {Y(10)} {X(26)} {Y(80)} L{X(17)} {Y(66)} Q{X(19)} {Y(26)} {X(0)} {Y(24)} Q{X(-19)} {Y(26)} {X(-17)} {Y(66)} Z" fill="#6B5A44" stroke="{BRUNO}" stroke-width="{1*s}"/>'
    if tipo == "coppola":
        out += f'<path d="M{X(-20)} {Y(30)} Q{X(-18)} {Y(14)} {X(2)} {Y(15)} Q{X(22)} {Y(16)} {X(28)} {Y(28)} Q{X(6)} {Y(24)} {X(-20)} {Y(30)} Z" fill="#5B5248" stroke="{BRUNO}" stroke-width="{1.2*s}"/>'
    # occhi a mandorla, sopracciglia, naso, bocca
    for d in (-1, 1):
        out += (f'<path d="M{X(d*11)} {Y(39)} Q{X(d*6)} {Y(35)} {X(d*2)} {Y(39)} Q{X(d*6)} {Y(42)} {X(d*11)} {Y(39)} Z" fill="#F4EBDD" stroke="{BRUNO}" stroke-width="{0.9*s}"/>'
                f'<circle cx="{X(d*6.5)}" cy="{Y(38.8)}" r="{1.9*s}" fill="{BRUNO}"/>'
                f'<path d="M{X(d*12)} {Y(33)} Q{X(d*7)} {Y(29)} {X(d*2)} {Y(32)}" stroke="{BRUNO}" stroke-width="{1.3*s}" fill="none"/>')
    out += (f'<path d="M{X(-1)} {Y(36)} L{X(-3)} {Y(48)} Q{X(0)} {Y(50)} {X(3)} {Y(48)}" stroke="{BRUNO}" stroke-width="{1*s}" fill="none"/>'
            f'<path d="M{X(-5)} {Y(54)} Q{X(0)} {Y(56)} {X(5)} {Y(54)}" stroke="#8E3B2E" stroke-width="{1.6*s}" fill="none"/>'
            f'<ellipse cx="{X(-10)}" cy="{Y(47)}" rx="{3.5*s}" ry="{2*s}" fill="#D98C7A" opacity="0.5"/>'
            f'<ellipse cx="{X(10)}" cy="{Y(47)}" rx="{3.5*s}" ry="{2*s}" fill="#D98C7A" opacity="0.5"/>')
    if tipo in ("barba", "vecchio", "calvo"):
        col = "#C9C2B4" if tipo == "vecchio" else capelli
        if tipo == "calvo":
            out += f'<path d="M{X(-10)} {Y(51)} Q{X(0)} {Y(46)} {X(10)} {Y(51)} Q{X(0)} {Y(49)} {X(-10)} {Y(51)} Z" fill="#8F877A" stroke="{BRUNO}" stroke-width="{0.8*s}"/>'
        else:
            out += f'<path d="M{X(-16)} {Y(44)} Q{X(-16)} {Y(70)} {X(0)} {Y(76)} Q{X(16)} {Y(70)} {X(16)} {Y(44)} Q{X(10)} {Y(56)} {X(0)} {Y(56)} Q{X(-10)} {Y(56)} {X(-16)} {Y(44)} Z" fill="{col}" stroke="{BRUNO}" stroke-width="{1*s}"/>'
    # mani e attributo
    out += (f'<ellipse cx="{X(-12)}" cy="{Y(112)}" rx="{6*s}" ry="{5*s}" fill="{INCARNATO}" stroke="{BRUNO}" stroke-width="{1*s}"/>'
            f'<ellipse cx="{X(12)}" cy="{Y(112)}" rx="{6*s}" ry="{5*s}" fill="{INCARNATO}" stroke="{BRUNO}" stroke-width="{1*s}"/>')
    if attributo:
        out += attributo(X(0), Y(104), s)
    return out


def corona(cx, top, s=1.0):
    def X(v): return cx + v * s
    def Y(v): return top + v * s
    return (f'<path d="M{X(-16)} {Y(26)} L{X(-18)} {Y(6)} L{X(-8)} {Y(16)} L{X(0)} {Y(2)} L{X(8)} {Y(16)} L{X(18)} {Y(6)} L{X(16)} {Y(26)} Z" fill="{ORO}" stroke="{BRUNO}" stroke-width="{1.5*s}"/>'
            f'<circle cx="{X(0)}" cy="{Y(19)}" r="{2.5*s}" fill="{TERRA}"/>')


def testa_cavallo(x, y, s=1.0, colore="#E8DDC8"):
    return (f'<g transform="translate({x},{y}) scale({s})">'
            f'<path d="M0 60 Q-4 30 10 12 L14 0 L22 10 Q44 18 50 42 L56 62 Q57 72 46 72 L34 66 Q30 80 36 96 L2 96 Z" fill="{colore}" stroke="{BRUNO}" stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M10 12 Q-6 34 -2 70 L2 96 L-8 96 Q-14 50 10 12 Z" fill="#6B4E33" stroke="{BRUNO}" stroke-width="1.5"/>'
            f'<circle cx="30" cy="32" r="3" fill="{BRUNO}"/><circle cx="48" cy="64" r="2" fill="{BRUNO}"/>'
            f'<path d="M20 22 L52 60 M10 76 Q30 70 40 64" stroke="{TERRA}" stroke-width="3" fill="none"/></g>')

# ---------------------------------------------------------------- carte
def nicchia_path():
    return "M30 318 V110 Q30 40 120 40 Q210 40 210 110 V318 Z"


def cornice_carta(seme, interno):
    c = SEMI[seme]
    return (f'<rect x="0" y="0" width="{W}" height="{H}" rx="16" fill="{INTONACO}"/>'
            f'<rect x="7" y="7" width="{W-14}" height="{H-14}" rx="12" fill="none" stroke="{TERRA}" stroke-width="6"/>'
            f'<rect x="14" y="14" width="{W-28}" height="{H-28}" rx="8" fill="none" stroke="{OCRA}" stroke-width="2"/>'
            f'<clipPath id="n"><path d="{nicchia_path()}"/></clipPath>'
            f'<path d="{nicchia_path()}" fill="{CIELO if seme != "denari" else "#E3CF97"}"/>'
            f'<g clip-path="url(#n)">{interno}</g>'
            f'<path d="{nicchia_path()}" fill="none" stroke="{c["col"]}" stroke-width="4"/>'
            f'<path d="M24 324 H216" stroke="{TERRA}" stroke-width="3"/>'
            + "".join(f'<circle cx="{x}" cy="338" r="3" fill="{c["col"]}"/>' for x in (100, 120, 140)))


PIPS = {
    2: [(120, 120), (120, 240)],
    3: [(120, 100), (120, 180), (120, 260)],
    4: [(85, 125), (155, 125), (85, 235), (155, 235)],
    5: [(85, 110), (155, 110), (120, 180), (85, 250), (155, 250)],
    6: [(85, 100), (155, 100), (85, 180), (155, 180), (85, 260), (155, 260)],
    7: [(85, 95), (155, 95), (120, 140), (85, 190), (155, 190), (85, 265), (155, 265)],
}


def carta(valore, seme):
    c = SEMI[seme]
    interno = ""
    if valore == 1:
        interno += paesaggio(seme, 250, ricco=True)
        if seme == "bastoni":
            interno += ulivo(170, 262, 1.0)
        if seme == "coppe":
            interno += fico_uva(150, 266, 1.0)
        interno += usa(seme, 120, 165, 1.35)
    elif valore <= 7:
        interno += paesaggio(seme, 286, ricco=False)
        k = 0.56 if valore <= 3 else 0.5
        if seme in ("spade", "bastoni"):
            k *= 1.3
        for cx, cy in PIPS[valore]:
            interno += usa(seme, cx, cy, k)
        if valore == 7 and seme == "denari":
            interno += f'<path d="{nicchia_path()}" fill="none" stroke="{ORO}" stroke-width="10" opacity="0.8"/>'
    else:
        interno += paesaggio(seme, 250, ricco=False)
        attr = lambda x, y, s: usa(seme, x, y, 0.36 * s)
        if valore == 8:  # Fante: giovane pastore con la pecora
            interno += santo(120, 70, c["col"], c["veste"], c["manto"], "giovane", attr, 1.15)
            interno += pecora(72, 292, 1.0, 1)
        elif valore == 9:  # Cavallo: cavaliere accanto al suo cavallo
            interno += santo(140, 72, c["col"], c["veste"], c["manto"], "barba", attr, 1.05)
            interno += testa_cavallo(36, 176, 1.25)
        else:  # Re: anziano con corona e aureola
            interno += santo(120, 72, c["col"], c["veste"], c["manto"], "vecchio", attr, 1.15)
            interno += corona(120, 64, 1.15)
            if seme == "denari":
                interno += mucca(182, 296, 0.6, -1)
            if seme == "bastoni":
                interno += ulivo(50, 318, 0.8)
            if seme == "spade":
                interno += pecora(186, 296, 0.6, -1)
            if seme == "coppe":
                interno += fico_uva(60, 296, 0.8)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*SCALA}" height="{H*SCALA}" viewBox="0 0 {W} {H}">{cornice_carta(seme, interno)}</svg>'


def dorso():
    stelle = "".join(
        f'<path d="M{x} {y-6} L{x+1.6} {y-1.6} L{x+6} {y} L{x+1.6} {y+1.6} L{x} {y+6} L{x-1.6} {y+1.6} L{x-6} {y} L{x-1.6} {y-1.6} Z" fill="{ORO}"/>'
        for x in range(30, 220, 30) for y in range(30 + (x // 30 % 2) * 15, 340, 30))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*SCALA}" height="{H*SCALA}" viewBox="0 0 {W} {H}">'
            f'<rect width="{W}" height="{H}" rx="16" fill="#26406A"/>{stelle}'
            f'<rect x="7" y="7" width="{W-14}" height="{H-14}" rx="12" fill="none" stroke="{TERRA}" stroke-width="6"/>'
            f'<rect x="14" y="14" width="{W-28}" height="{H-28}" rx="8" fill="none" stroke="{ORO}" stroke-width="2"/>'
            f'<circle cx="120" cy="180" r="56" fill="#26406A" stroke="{ORO}" stroke-width="4"/>'
            + usa("denari", 120, 180, 0.95) + '</svg>')

# ---------------------------------------------------------------- ritratti
def attr_simbolo(seme, k=0.4):
    return lambda x, y, s: usa(seme, x, y, k * s)


def attr_pesce(x, y, s):
    return (f'<path d="M{x-26*s} {y} Q{x} {y-12*s} {x+20*s} {y} Q{x} {y+12*s} {x-26*s} {y} Z" fill="#9FB3BC" stroke="{BRUNO}" stroke-width="{1.2*s}"/>'
            f'<path d="M{x+18*s} {y} L{x+30*s} {y-9*s} L{x+30*s} {y+9*s} Z" fill="#9FB3BC" stroke="{BRUNO}" stroke-width="{1.2*s}"/>'
            f'<circle cx="{x-18*s}" cy="{y-2*s}" r="{1.6*s}" fill="{BRUNO}"/>')


def attr_campana(x, y, s):
    return (f'<path d="M{x-16*s} {y+14*s} Q{x-14*s} {y-16*s} {x} {y-18*s} Q{x+14*s} {y-16*s} {x+16*s} {y+14*s} Z" fill="{ORO}" stroke="{BRUNO}" stroke-width="{1.5*s}"/>'
            f'<circle cx="{x}" cy="{y+16*s}" r="{4*s}" fill="{ORO_SCURO}"/>')


def attr_cesto(x, y, s):
    return (f'<path d="M{x-22*s} {y} H{x+22*s} L{x+16*s} {y+16*s} H{x-16*s} Z" fill="#A27A44" stroke="{BRUNO}" stroke-width="{1.2*s}"/>'
            + fico_uva(x - 4 * s, y - 12 * s, 0.8 * s))


def attr_tazzina(x, y, s):
    return (f'<rect x="{x-10*s}" y="{y-4*s}" width="{20*s}" height="{14*s}" rx="{4*s}" fill="#F4EBDD" stroke="{BRUNO}" stroke-width="{1.2*s}"/>'
            f'<path d="M{x+10*s} {y} q{6*s} {2*s} 0 {7*s}" stroke="{BRUNO}" stroke-width="{1.2*s}" fill="none"/>'
            f'<ellipse cx="{x}" cy="{y+11*s}" rx="{16*s}" ry="{3*s}" fill="#F4EBDD" stroke="{BRUNO}" stroke-width="{1*s}"/>')


def attr_registro(x, y, s):
    return (f'<rect x="{x-18*s}" y="{y-14*s}" width="{36*s}" height="{26*s}" fill="#E8DCC0" stroke="{BRUNO}" stroke-width="{1.4*s}"/>'
            + "".join(f'<line x1="{x-13*s}" y1="{y+(-8+i*6)*s}" x2="{x+13*s}" y2="{y+(-8+i*6)*s}" stroke="{BRUNO}" stroke-width="{0.8*s}"/>' for i in range(4)))


RITRATTI = {
    # personaggi giocabili
    "cotraru": dict(tipo="giovane", veste="#CDBE8E", manto="#5E7339", attr=attr_simbolo("bastoni"), sfondo="bastoni"),
    "gioielliere": dict(tipo="barba", veste="#E3C98A", manto="#B8862B", attr=attr_simbolo("denari", 0.45), sfondo="denari"),
    "nonna": dict(tipo="velata", veste="#5A4A3E", manto="#2F3A4F", attr=attr_cesto, sfondo="coppe"),
    "massaro": dict(tipo="coppola", veste="#B9A67E", manto="#6B4E33", attr=attr_simbolo("coppe", 0.4), sfondo="denari", animale="mucca"),
    "forestiero": dict(tipo="barba", veste="#B9C6CF", manto="#35598A", attr=attr_simbolo("spade", 0.42), sfondo="spade"),
    # avversari
    "ntoni": dict(tipo="calvo", veste="#E8E0CF", manto="#7A5A3A", attr=attr_tazzina, sfondo="denari"),
    "rosina": dict(tipo="donna", veste="#D9A07E", manto="#9C3B2C", attr=attr_cesto, sfondo="coppe"),
    "pescatore": dict(tipo="coppola", veste="#B9C6CF", manto="#35598A", attr=attr_pesce, sfondo="spade"),
    "ragioniere": dict(tipo="calvo", veste="#CFC6B4", manto="#4A4A52", attr=attr_registro, sfondo="denari"),
    "campanaro": dict(tipo="cappuccio", veste="#8A7458", manto="#5A4632", attr=attr_campana, sfondo="bastoni", animale="pecora"),
}


def ritratto(dati):
    interno = paesaggio(dati["sfondo"], 230, ricco=False)
    if dati.get("animale") == "mucca":
        interno += mucca(182, 268, 0.8, -1)
    if dati.get("animale") == "pecora":
        interno += pecora(186, 280, 0.8, -1) + pecora(60, 292, 0.7, 1)
    interno += santo(120, 70, TERRA, dati["veste"], dati["manto"], dati["tipo"], dati["attr"], 1.2)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*SCALA}" height="{H*SCALA}" viewBox="0 0 {W} {H}">{cornice_carta(dati["sfondo"], interno)}</svg>'

# ---------------------------------------------------------------- effetto affresco
def intonaco(w, h, seme=0, base=(233, 220, 192)):
    rnd = random.Random(seme)
    # rumore a più scale, poi colorato tra un ocra scuro e il colore della calce
    lum = Image.new("L", (w, h), 128)
    for scala, forza in ((48, 10), (14, 7), (4, 5)):
        piccola = Image.effect_noise((max(1, w // scala), max(1, h // scala)), 64).resize((w, h), Image.BICUBIC)
        piccola = piccola.point(lambda p, f=forza: 128 + (p - 128) * f / 64)
        lum = ImageChops.add(lum, piccola, scale=1.0, offset=-128)
    lum = ImageEnhance.Contrast(lum).enhance(2.2)
    scuro = tuple(int(c * 0.86) for c in base)
    chiaro = tuple(min(255, int(c * 1.04)) for c in base)
    img = ImageOps.colorize(lum, scuro, chiaro)
    # crepe
    d = ImageDraw.Draw(img)
    for _ in range(max(2, (w * h) // 60000)):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        ang = rnd.uniform(0, math.tau)
        for _ in range(rnd.randint(6, 18)):
            ang += rnd.uniform(-0.6, 0.6)
            nx, ny = x + math.cos(ang) * rnd.randint(4, 14), y + math.sin(ang) * rnd.randint(4, 14)
            d.line([(x, y), (nx, ny)], fill=(150, 130, 105), width=1)
            x, y = nx, ny
    return img


def affresca(png_bytes, seme, angoli=32):
    img = Image.open(io.BytesIO(png_bytes)).convert("RGBA")
    w, h = img.size
    alpha = img.split()[3]
    rgb = img.convert("RGB")
    # colori un po' sbiaditi e caldi, come pigmenti su calce
    rgb = ImageEnhance.Color(rgb).enhance(0.78)
    rgb = ImageEnhance.Contrast(rgb).enhance(0.92)
    tex = intonaco(w, h, seme)
    rgb = ImageChops.multiply(rgb, tex.point(lambda p: min(255, p + 30)))
    rgb = Image.blend(rgb, tex, 0.10)
    # cadute di colore: piccole zone dove riaffiora l'intonaco
    rnd = random.Random(seme + 1)
    macchie = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(macchie)
    for _ in range(rnd.randint(3, 7)):
        x, y, r = rnd.randint(0, w), rnd.randint(0, h), rnd.randint(4, 16)
        dm.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=rnd.randint(90, 170))
    macchie = macchie.filter(ImageFilter.GaussianBlur(3))
    rgb = Image.composite(tex, rgb, macchie)
    # leggera vignettatura
    vign = Image.new("L", (w, h), 0)
    ImageDraw.Draw(vign).rounded_rectangle([w * 0.04, h * 0.03, w * 0.96, h * 0.97], radius=w // 6, fill=255)
    vign = vign.filter(ImageFilter.GaussianBlur(w // 12))
    rgb = Image.composite(rgb, ImageChops.multiply(rgb, Image.new("RGB", (w, h), (205, 185, 160))), vign)
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out


def salva(svg, percorso, seme):
    png = cairosvg.svg2png(bytestring=svg.encode())
    img = affresca(png, seme)
    img = img.resize((W, H), Image.LANCZOS)
    img.save(percorso, optimize=True)


def muro(percorso, w=1280, h=800):
    img = intonaco(w, h, 99, base=(226, 209, 175))
    d = ImageDraw.Draw(img, "RGBA")
    # zoccolo rosso in basso e fascia decorativa, come nelle chiese di paese
    d.rectangle([0, h - 110, w, h], fill=(142, 59, 46, 150))
    d.rectangle([0, h - 118, w, h - 110], fill=(201, 161, 59, 170))
    d.rectangle([0, 0, w, 26], fill=(47, 79, 127, 120))
    d.rectangle([0, 26, w, 31], fill=(201, 161, 59, 160))
    for x in range(0, w, 64):
        d.ellipse([x + 22, h - 70, x + 42, h - 50], outline=(233, 220, 192, 120), width=3)
    img = ImageEnhance.Color(img).enhance(0.85)
    img.save(percorso, optimize=True)


if __name__ == "__main__":
    cdir = os.path.join(OUT, "carte_affresco")
    rdir = os.path.join(OUT, "ritratti")
    os.makedirs(cdir, exist_ok=True)
    os.makedirs(rdir, exist_ok=True)
    n = 0
    for seme in SEMI:
        for v in range(1, 11):
            salva(carta(v, seme), os.path.join(cdir, f"{seme}_{v}.png"), n)
            n += 1
    salva(dorso(), os.path.join(cdir, "dorso.png"), 500)
    for i, (k, d) in enumerate(RITRATTI.items()):
        salva(ritratto(d), os.path.join(rdir, f"{k}.png"), 700 + i)
    muro(os.path.join(OUT, "muro.png"))
    print("ok")
