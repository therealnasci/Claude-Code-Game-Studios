"""Genera le carte SVG originali di Cotrari (prototipo)."""
import os, sys, math

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
W, H = 240, 360

CREMA = "#F6EBD2"
INCHIOSTRO = "#2B1D14"
ORO = "#D9A21B"
SEMI = {
    "denari": {"col": "#C98A0E", "chiaro": "#F2C94C"},
    "coppe": {"col": "#B8262B", "chiaro": "#E8676B"},
    "spade": {"col": "#1F5FA8", "chiaro": "#7FB0E0"},
    "bastoni": {"col": "#4C7A2E", "chiaro": "#9CC46E"},
}


def simbolo(seme):
    """Simbolo del seme in un riquadro 100x100 centrato in (50,50)."""
    if seme == "denari":
        raggi = []
        for i in range(12):
            a = i * math.pi / 6
            a2 = a + math.pi / 12
            raggi.append(f"{50+30*math.cos(a):.1f},{50+30*math.sin(a):.1f}")
            raggi.append(f"{50+18*math.cos(a2):.1f},{50+18*math.sin(a2):.1f}")
        return (
            f'<circle cx="50" cy="50" r="44" fill="#C98A0E" stroke="{INCHIOSTRO}" stroke-width="4"/>'
            f'<circle cx="50" cy="50" r="36" fill="#F2C94C" stroke="#9A6508" stroke-width="3"/>'
            f'<polygon points="{" ".join(raggi)}" fill="#B8262B" stroke="{INCHIOSTRO}" stroke-width="2"/>'
            f'<circle cx="50" cy="50" r="9" fill="#F6EBD2" stroke="{INCHIOSTRO}" stroke-width="2"/>'
        )
    if seme == "coppe":
        return (
            f'<path d="M14 12 H86 Q86 52 56 60 V74 Q70 78 74 90 H26 Q30 78 44 74 V60 Q14 52 14 12 Z" '
            f'fill="#B8262B" stroke="{INCHIOSTRO}" stroke-width="4" stroke-linejoin="round"/>'
            f'<path d="M14 12 H86 Q86 20 84 24 H16 Q14 20 14 12 Z" fill="{ORO}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<path d="M30 34 Q50 46 70 34" fill="none" stroke="{ORO}" stroke-width="4" stroke-linecap="round"/>'
            f'<rect x="40" y="62" width="20" height="6" rx="2" fill="{ORO}" stroke="{INCHIOSTRO}" stroke-width="2"/>'
        )
    if seme == "spade":
        return (
            f'<path d="M50 2 L58 16 V66 H42 V16 Z" fill="#DCE6F0" stroke="{INCHIOSTRO}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<line x1="50" y1="12" x2="50" y2="62" stroke="#7FB0E0" stroke-width="3"/>'
            f'<path d="M22 64 Q50 74 78 64 L78 72 Q50 80 22 72 Z" fill="#1F5FA8" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<rect x="44" y="74" width="12" height="15" fill="#6B3E1E" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<circle cx="50" cy="93" r="6" fill="{ORO}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
        )
    if seme == "bastoni":
        return (
            f'<path d="M40 96 Q36 60 30 14 Q40 2 56 6 Q64 12 62 24 Q56 60 56 96 Z" '
            f'fill="#8A5A2B" stroke="{INCHIOSTRO}" stroke-width="4" stroke-linejoin="round"/>'
            f'<ellipse cx="44" cy="34" rx="5" ry="4" fill="#5E3A17"/>'
            f'<ellipse cx="52" cy="56" rx="4" ry="3.5" fill="#5E3A17"/>'
            f'<ellipse cx="46" cy="76" rx="4" ry="3" fill="#5E3A17"/>'
            f'<path d="M60 30 Q82 18 90 30 Q78 40 60 30 Z" fill="#4C7A2E" stroke="{INCHIOSTRO}" stroke-width="2.5"/>'
            f'<path d="M58 46 Q80 46 84 60 Q68 62 58 46 Z" fill="#9CC46E" stroke="{INCHIOSTRO}" stroke-width="2.5"/>'
        )
    raise ValueError(seme)


def usa(seme, cx, cy, s):
    return f'<g transform="translate({cx-50*s:.1f},{cy-50*s:.1f}) scale({s})">{simbolo(seme)}</g>'


def fiore(cx, cy, col, r=7):
    """Fiorellino a quattro petali, motivo da maiolica."""
    p = "".join(
        f'<ellipse cx="{cx+dx*r*0.8:.1f}" cy="{cy+dy*r*0.8:.1f}" rx="{r*0.55:.1f}" ry="{r*0.55:.1f}" fill="{col}"/>'
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)])
    return p + f'<circle cx="{cx}" cy="{cy}" r="{r*0.35:.1f}" fill="{ORO}"/>'


def cornice(seme, fiore_alto=True):
    c = SEMI[seme]
    return (
        f'<rect x="3" y="3" width="{W-6}" height="{H-6}" rx="18" fill="{CREMA}" stroke="{INCHIOSTRO}" stroke-width="5"/>'
        f'<rect x="12" y="12" width="{W-24}" height="{H-24}" rx="12" fill="none" stroke="{c["col"]}" stroke-width="5"/>'
        f'<rect x="19" y="19" width="{W-38}" height="{H-38}" rx="8" fill="none" stroke="{c["chiaro"]}" stroke-width="2" stroke-dasharray="6 5"/>'
        + (fiore(W / 2, 16, c["col"], 8) if fiore_alto else "") + fiore(W / 2, H - 16, c["col"], 8)
    )


PIPS = {
    1: [(120, 185, 1.25)],
    2: [(120, 115, .62), (120, 255, .62)],
    3: [(120, 95, .55), (120, 185, .55), (120, 275, .55)],
    4: [(80, 120, .55), (160, 120, .55), (80, 250, .55), (160, 250, .55)],
    5: [(80, 110, .5), (160, 110, .5), (120, 185, .5), (80, 260, .5), (160, 260, .5)],
    6: [(80, 100, .48), (160, 100, .48), (80, 185, .48), (160, 185, .48), (80, 270, .48), (160, 270, .48)],
    7: [(80, 95, .46), (160, 95, .46), (120, 145, .46), (80, 195, .46), (160, 195, .46), (80, 275, .46), (160, 275, .46)],
}


def figura(valore, seme):
    c = SEMI[seme]
    col, chiaro = c["col"], c["chiaro"]
    out = f'<rect x="44" y="58" width="152" height="232" rx="10" fill="{chiaro}" fill-opacity="0.25" stroke="{col}" stroke-width="3"/>'
    pelle = "#E9C39B"
    if valore == 8:  # Fante: ragazzo con berretto
        out += (
            f'<path d="M88 280 L96 200 H144 L152 280 Z" fill="{col}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<path d="M92 205 Q120 180 148 205 L156 250 H84 Z" fill="{col}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<rect x="84" y="236" width="72" height="8" fill="{ORO}" stroke="{INCHIOSTRO}" stroke-width="2"/>'
            f'<circle cx="120" cy="150" r="30" fill="{pelle}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<path d="M88 140 Q120 96 152 140 Q140 128 120 128 Q100 128 88 140 Z" fill="{INCHIOSTRO}"/>'
            f'<path d="M86 132 Q120 92 160 126 L164 118 Q122 80 84 124 Z" fill="#B8262B" stroke="{INCHIOSTRO}" stroke-width="2.5"/>'
            f'<circle cx="109" cy="152" r="3" fill="{INCHIOSTRO}"/><circle cx="131" cy="152" r="3" fill="{INCHIOSTRO}"/>'
            f'<path d="M110 166 Q120 173 130 166" fill="none" stroke="{INCHIOSTRO}" stroke-width="2.5" stroke-linecap="round"/>'
        )
        out += usa(seme, 120, 260, .32)
    elif valore == 9:  # Cavallo: testa di cavallo stilizzata
        out += (
            f'<path d="M84 280 L92 220 Q70 200 76 160 Q84 112 128 96 L134 80 L146 98 Q176 112 182 150 L188 180 '
            f'Q190 196 174 198 L156 190 Q150 214 162 240 L170 280 Z" fill="{chiaro}" stroke="{INCHIOSTRO}" stroke-width="3.5" stroke-linejoin="round"/>'
            f'<path d="M128 96 Q96 120 92 170 Q90 200 100 222 L88 226 Q74 190 80 150 Q90 108 128 96 Z" fill="{col}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<circle cx="152" cy="138" r="5" fill="{INCHIOSTRO}"/>'
            f'<circle cx="176" cy="184" r="3" fill="{INCHIOSTRO}"/>'
            f'<path d="M140 120 L182 168 M120 208 Q150 200 162 186" fill="none" stroke="{ORO}" stroke-width="5" stroke-linecap="round"/>'
        )
        out += usa(seme, 140, 255, .3)
    else:  # Re: corona, barba, mantello
        out += (
            f'<path d="M76 284 Q80 210 120 196 Q160 210 164 284 Z" fill="{col}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<path d="M108 200 L120 284 L132 200 Z" fill="{CREMA}" stroke="{INCHIOSTRO}" stroke-width="2"/>'
            f'<path d="M76 284 Q80 224 100 206" fill="none" stroke="{ORO}" stroke-width="6"/>'
            f'<path d="M164 284 Q160 224 140 206" fill="none" stroke="{ORO}" stroke-width="6"/>'
            f'<circle cx="120" cy="158" r="28" fill="{pelle}" stroke="{INCHIOSTRO}" stroke-width="3"/>'
            f'<path d="M94 162 Q96 206 120 210 Q144 206 146 162 Q132 182 120 182 Q108 182 94 162 Z" fill="#7A6A5A" stroke="{INCHIOSTRO}" stroke-width="2.5"/>'
            f'<circle cx="110" cy="154" r="3" fill="{INCHIOSTRO}"/><circle cx="130" cy="154" r="3" fill="{INCHIOSTRO}"/>'
            f'<path d="M92 132 L94 98 L106 116 L120 92 L134 116 L146 98 L148 132 Z" fill="{ORO}" stroke="{INCHIOSTRO}" stroke-width="3" stroke-linejoin="round"/>'
            f'<circle cx="120" cy="118" r="4" fill="#B8262B"/><circle cx="104" cy="124" r="3" fill="#1F5FA8"/><circle cx="136" cy="124" r="3" fill="#1F5FA8"/>'
        )
        out += usa(seme, 120, 250, .3)
    return out


def carta(valore, seme):
    corpo = cornice(seme, valore <= 7)
    if valore <= 7:
        k = 1.3 if seme in ("spade", "bastoni") else 1.12
        for cx, cy, s in PIPS[valore]:
            corpo += usa(seme, cx, cy, s * (1 if valore == 1 else k))
        if valore == 7 and seme == "denari":  # Settebello: aureola dorata
            corpo += f'<rect x="26" y="26" width="{W-52}" height="{H-52}" rx="6" fill="none" stroke="{ORO}" stroke-width="4"/>'
    else:
        corpo += figura(valore, seme)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{corpo}</svg>'


def dorso():
    linee = ""
    for i in range(-H, W + H, 24):
        linee += f'<line x1="{i}" y1="0" x2="{i+H}" y2="{H}" stroke="{ORO}" stroke-width="2" stroke-opacity="0.55"/>'
        linee += f'<line x1="{i}" y1="{H}" x2="{i+H}" y2="0" stroke="{ORO}" stroke-width="2" stroke-opacity="0.55"/>'
    sole = simbolo("denari")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<defs><clipPath id="c"><rect x="16" y="16" width="{W-32}" height="{H-32}" rx="10"/></clipPath></defs>'
        f'<rect x="3" y="3" width="{W-6}" height="{H-6}" rx="18" fill="#7A1418" stroke="{INCHIOSTRO}" stroke-width="5"/>'
        f'<g clip-path="url(#c)">{linee}</g>'
        f'<rect x="16" y="16" width="{W-32}" height="{H-32}" rx="10" fill="none" stroke="{ORO}" stroke-width="4"/>'
        f'<circle cx="120" cy="180" r="62" fill="#7A1418" stroke="{ORO}" stroke-width="4"/>'
        f'<g transform="translate(70,130)">{sole}</g>'
        + fiore(40, 40, "#F6EBD2", 9) + fiore(200, 40, "#F6EBD2", 9) + fiore(40, 320, "#F6EBD2", 9) + fiore(200, 320, "#F6EBD2", 9)
        + '</svg>'
    )


def piastrella():
    """Piastrella 128x128 in stile maiolica, si ripete per lo sfondo."""
    B, G, Y = "#1F5FA8", "#2E7D5B", "#E8B931"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">'
        '<rect width="128" height="128" fill="#F3E7CC"/>'
        f'<rect x="0.5" y="0.5" width="127" height="127" fill="none" stroke="#C9B48A" stroke-width="1"/>'
        # quarti di cerchio agli angoli: si uniscono con le piastrelle vicine
        + "".join(f'<circle cx="{x}" cy="{y}" r="30" fill="{B}"/><circle cx="{x}" cy="{y}" r="20" fill="#F3E7CC"/><circle cx="{x}" cy="{y}" r="11" fill="{Y}"/>'
                  for x in (0, 128) for y in (0, 128))
        + f'<path d="M64 22 Q78 50 106 64 Q78 78 64 106 Q50 78 22 64 Q50 50 64 22 Z" fill="{B}"/>'
        + f'<path d="M64 38 Q72 56 90 64 Q72 72 64 90 Q56 72 38 64 Q56 56 64 38 Z" fill="{Y}"/>'
        + f'<circle cx="64" cy="64" r="8" fill="#B8262B"/>'
        + "".join(f'<ellipse cx="{x}" cy="{y}" rx="7" ry="4" fill="{G}" transform="rotate({r} {x} {y})"/>'
                  for x, y, r in [(64, 10, 0), (64, 118, 0), (10, 64, 90), (118, 64, 90)])
        + '</svg>'
    )


carte_dir = os.path.join(OUT, "carte")
os.makedirs(carte_dir, exist_ok=True)
for seme in SEMI:
    for v in range(1, 11):
        open(os.path.join(carte_dir, f"{seme}_{v}.svg"), "w").write(carta(v, seme))
open(os.path.join(carte_dir, "dorso.svg"), "w").write(dorso())
open(os.path.join(OUT, "piastrella.svg"), "w").write(piastrella())
print("ok")
