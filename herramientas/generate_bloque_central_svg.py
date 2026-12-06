#!/usr/bin/env python3
"""Dibuja el acomodo elegido del bloque central (7.80 × 9.75 m) en SVG.

Uso:
    python generate_bloque_central_svg.py [--out ../planos/propuestas_bloque_central.svg]

Es un boceto de distribución, independiente de plano.db: las zonas, muros,
entradas y ventanas viven en las listas de abajo. Para cambiar el dibujo se
editan esas listas y se vuelve a correr el script.

Unidades de rejilla: u = 0.4875 m (todas las medidas de la tabla son
múltiplos). El bloque mide 16 × 20 u. Orientación como en el plano del lote:
vía a la izquierda, Lote 20 arriba, Lote 24 abajo, Lote 23 a la derecha.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

U = 0.4875               # metros por unidad de rejilla
ANCHO_U, ALTO_U = 16, 20  # bloque de 7.80 × 9.75 m

C = {"social": "#f3ece0", "serv": "#e9e5f0", "estudio": "#d7e8e0", "terraza": "#e2ecd9"}

# ---------------------------------------------------------------------------
# Datos del acomodo (todo en unidades de rejilla)
# ---------------------------------------------------------------------------
#        num  nombre         x   y   w   h  color     ¿muro?
ZONAS = [(1, "Cocina",       0,  0, 12,  4, "social",  False),
         (5, "Lavandería",  12,  0,  4,  4, "serv",    True),
         (2, "Comedor",      0,  4, 12,  5, "social",  False),
         (4, "Terraza",      0,  9,  3, 11, "terraza", False),
         (3, "Sala",         3,  9,  9, 11, "social",  False),
         (0, "4b Terraza",  12,  4,  4,  9, "terraza", False),
         (6, "Estudio",     12, 13,  4,  7, "estudio", False)]

# zonas pequeñas fuera de la rejilla, dibujadas encima de otra zona (en METROS)
#           num  nombre  x      y     ancho  alto  color   ¿muro?  dentro de
SUBZONAS = [(7, "Baño", 5.85, 8.75, 1.20, 1.00, "serv", True, "Estudio")]   # lado Lote 24, pegado a la sala, horizontal

# notas debajo del dibujo (vacío: el detalle vive en planos/cuestionario_espacios_internos.md)
NOTAS: list[str] = []

# muros sueltos (x1, y1, x2, y2), además de los de las zonas con muro
MUROS = [(0, 9, 3, 9),      # comedor | terraza de la vía (1.46 m)
         (12, 13, 16, 13)]  # estudio | terraza 4b (1.95 m)

M30 = 0.30 / U              # marco de 30 cm de muro a cada lado de un ventanal
MARCOS = [(3, 9, 3, 9 + M30), (3, 20 - M30, 3, 20),      # terraza vía -> sala
          (12, 4, 12, 4 + M30), (12, 13 - M30, 12, 13)]  # terraza 4b -> comedor

# ventanas: línea roja delgada que reemplaza ese tramo de muro
_c = 6 - 3.85 / 2 / U       # cocina mide 12 u; ventana de 3.85 m centrada
_l = 1.40 / 2 / U           # lavandería: 4 u desde x = 12; ventana de 1.40 m centrada
_s = 2.50 / 2 / U           # sala: de x = 3 a 12 (centro 7.5); ventana de 2.50 m centrada
_b = (5.85 + 1.20 / 2) / U  # centro del baño (7), en unidades
VENTANAS = [(_c, 0, 12 - _c, 0),          # cocina -> Lote 20
            (14 - _l, 0, 14 + _l, 0),     # lavandería -> Lote 20
            (7.5 - _s, 20, 7.5 + _s, 20),  # sala -> Lote 24
            (_b - 0.5 / U, 20, _b + 0.5 / U, 20),  # baño (7) -> Lote 24, 1 m centrada
            (16, 17.4 - 2 * 1.8, 16, 17.4)]        # estudio -> Lote 23: era la entrada (1.8 u), al doble hacia el Lote 20

# entradas y ventanales (naranja): (eje, coordenada fija, desde, hasta)
#   eje 'x' = sobre un muro vertical (x fijo); eje 'y' = sobre uno horizontal
ENTRADAS = [("x", 0, 4 + M30, 9 - M30),    # vía -> comedor, 30 cm de muro a cada lado
            ("x", 3, 9 + M30, 20 - M30),   # ventanal terraza -> sala
            ("x", 12, 4 + M30, 13 - M30),  # ventanal terraza 4b -> comedor
            ("x", 12, 1, 2.85),            # cocina -> lavandería
            ("x", 12, 8.90 / U, 9.60 / U)]  # sala -> baño (7), puerta de 0.70 m

PELDANO = 0.24 / U          # 24 cm de huella

# Bloque de alcobas (reemplaza las antiguas Ala der. y Ala izq.): hab3x2.ELEGIDA, la
# Opción B · Peine de habitaciones/generate_habitaciones_3x2_svg.py (dos alcobas
# verticales frente a una horizontal + el baño mixto, con hall al medio). Se toma de ese
# script (cambiar allá para cambiar aquí), se gira ROTACION grados (horario) y se rodea
# de un corredor cubierto de CORREDOR m por los cuatro lados. A 2.75 m del Central
# (borde exterior del corredor), al ras de su borde inferior, como estaban las alas.
sys.path.insert(0, str(Path(__file__).parent / "habitaciones"))
import generate_habitaciones_3x2_svg as hab3x2                     # noqa: E402
from generate_habitaciones_svg import Lienzo, comprobar as comprobar_alcobas  # noqa: E402

SEPARACION_ALAS = 2.75
ROTACION = 0                # 0, 90, 180 o 270 (horario); también con --rotacion
CORREDOR = 1.00             # corredor cubierto alrededor del bloque, por los cuatro lados


def girar(op: dict, grados: int) -> dict:
    """Gira una opción de habitaciones 90° (horario) las veces que haga falta.
    Un punto (x, y) de un bloque W × H pasa a (H - y, x) en el bloque H × W."""
    sigue = {"arriba": "der", "der": "abajo", "abajo": "izq", "izq": "arriba", None: None}
    for _ in range(grados // 90 % 4):
        W, H = op["ancho"], op["alto"]
        pt = lambda x, y: (H - y, x)   # noqa: E731

        def puerta(e, f, a, b):
            (x1, y1), (x2, y2) = (pt(f, a), pt(f, b)) if e == "x" else (pt(a, f), pt(b, f))
            return ("y", y1, *sorted((x1, x2))) if y1 == y2 else ("x", x1, *sorted((y1, y2)))

        op = {**op, "ancho": H, "alto": W, "giro": op.get("giro", 0) + 90,
              "espacios": [(n, nom, H - y - h, x, h, w, col, m) for n, nom, x, y, w, h, col, m in op["espacios"]],
              "muebles": [(t, n, H - y - h, x, h, w, sigue[lado]) for t, n, x, y, w, h, lado in op["muebles"]],
              "etiquetas": [(n, *pt(x, y), *r) for n, x, y, *r in op["etiquetas"]],
              "muros": [(*pt(x1, y1), *pt(x2, y2)) for x1, y1, x2, y2 in op["muros"]],
              "ventanas": [(*pt(x1, y1), *pt(x2, y2)) for x1, y1, x2, y2 in op["ventanas"]],
              "puertas": [puerta(*p) for p in op["puertas"]]}
    return op


def bloque_alcobas(grados: int) -> dict:
    """La opción elegida, girada, con la esquina sup-izq del corredor en (x, y) del plano (METROS)."""
    op = girar(hab3x2.ELEGIDA, grados)
    exterior_alto = op["alto"] + 2 * CORREDOR
    op["x"], op["y"] = 7.80 + SEPARACION_ALAS, ALTO_U * U - exterior_alto
    return op

# ---------------------------------------------------------------------------
# Dibujo
# ---------------------------------------------------------------------------
S = 50.0                    # píxeles por metro (antes 38: más grande para que se lean los muebles de las alcobas)
GAP, MX, MY = 110, 70, 150


def P(x: float, y: float) -> tuple[float, float]:
    """Unidades de rejilla -> píxeles del lienzo."""
    return MX + x * U * S, MY + y * U * S


def linea(a, b, color: str, grosor: float) -> str:
    (x1, y1), (x2, y2) = P(*a), P(*b)
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{grosor}"/>')


def comprobar_zonas() -> None:
    """Las zonas deben llenar el bloque exacto, sin huecos ni encimes."""
    celdas: dict[tuple[int, int], str] = {}
    for _, nom, x, y, w, h, _, _ in ZONAS:
        for cx in range(x, x + w):
            for cy in range(y, y + h):
                assert (cx, cy) not in celdas, f"{nom} se encima con {celdas[(cx, cy)]}"
                celdas[(cx, cy)] = nom
    assert len(celdas) == ANCHO_U * ALTO_U, f"faltan {ANCHO_U * ALTO_U - len(celdas)} celdas por llenar"
    for g in (0, 90, 180, 270):  # mismas revisiones que en el plano de habitaciones, en cada giro
        comprobar_alcobas(girar(hab3x2.ELEGIDA, g))
    zonas = {z[1]: z for z in ZONAS}
    for _, nom, x, y, w, h, _, _, padre in SUBZONAS:
        _, _, px_, py_, pw, ph, _, _ = zonas[padre]
        assert (px_ * U - 1e-6 <= x and x + w <= (px_ + pw) * U + 1e-6 and
                py_ * U - 1e-6 <= y and y + h <= (py_ + ph) * U + 1e-6), f"{nom} se sale de {padre}"


def dibujar_zona(num, nom, x, y, w, h, col, muro) -> list[str]:
    (x0, y0), (x1, y1) = P(x, y), P(x + w, y + h)
    borde = 'stroke="#1f2933" stroke-width="3"' if muro else 'stroke="#9aa5b1" stroke-width="1" stroke-dasharray="5 4"'
    out = [f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{C[col]}" {borde}/>']
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    etiqueta = (f"{num} " if num else "") + nom
    dims = f"{w * U:.2f} × {h * U:.2f}"
    if w < 4:   # zonas angostas (terraza): texto vertical
        rot = f'transform="rotate(-90 {cx:.1f} {cy:.1f})"'
        out.append(f'<text x="{cx:.1f}" y="{cy - 2:.1f}" font-size="11" font-weight="700" text-anchor="middle" fill="#1f2933" {rot}>{etiqueta}</text>')
        out.append(f'<text x="{cx:.1f}" y="{cy + 11:.1f}" font-size="10" text-anchor="middle" fill="#3e4c59" {rot}>{dims}</text>')
    elif w == 4:   # columna de 1.95 m: letra más pequeña
        out.append(f'<text x="{cx:.1f}" y="{cy - 3:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="#1f2933">{etiqueta}</text>')
        out.append(f'<text x="{cx:.1f}" y="{cy + 11:.1f}" font-size="9.5" text-anchor="middle" fill="#3e4c59">{dims}</text>')
    else:
        out.append(f'<text x="{cx:.1f}" y="{cy - 3:.1f}" font-size="12" font-weight="700" text-anchor="middle" fill="#1f2933">{etiqueta}</text>')
        out.append(f'<text x="{cx:.1f}" y="{cy + 12:.1f}" font-size="10.5" text-anchor="middle" fill="#3e4c59">{dims}</text>')
    return out


def dibujar_subzona(num, nom, x, y, w, h, col, muro) -> list[str]:
    """Zona chica en metros (no cae en la rejilla), encima de otra zona."""
    x0, y0 = P(x / U, y / U)
    x1, y1 = P((x + w) / U, (y + h) / U)
    borde = 'stroke="#1f2933" stroke-width="3"' if muro else 'stroke="#9aa5b1" stroke-width="1" stroke-dasharray="5 4"'
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return [f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{C[col]}" {borde}/>',
            f'<text x="{cx:.1f}" y="{cy - 1:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="#1f2933">{num} {nom}</text>',
            f'<text x="{cx:.1f}" y="{cy + 10:.1f}" font-size="7.5" text-anchor="middle" fill="#3e4c59">{w:.2f} × {h:.2f}</text>']


def dibujar_terraza_abierta(x, y, w, h) -> list[str]:
    """Bordes de la terraza sobre el perímetro sin muro, y 2 peldaños hacia
    afuera si da a la vía o al Lote 23."""
    out = []
    for (ax, ay), (bx, by) in (((x, y), (x + w, y)), ((x + w, y), (x + w, y + h)),
                               ((x, y + h), (x + w, y + h)), ((x, y), (x, y + h))):
        if (ax == bx and ax in (0, ANCHO_U)) or (ay == by and ay in (0, ALTO_U)):
            (x1, y1), (x2, y2) = P(ax, ay), P(bx, by)
            dx, dy = (0, 2.5) if ax == bx else (2.5, 0)   # no comerse la esquina del muro vecino
            out.append(f'<line x1="{x1 + dx:.1f}" y1="{y1 + dy:.1f}" x2="{x2 - dx:.1f}" y2="{y2 - dy:.1f}" stroke="{C["terraza"]}" stroke-width="6"/>')
            out.append(linea((ax, ay), (bx, by), "#52606d", 1))
    lado = -1 if x == 0 else (1 if x + w == ANCHO_U else 0)
    if not lado:
        return out
    borde = 0 if lado < 0 else ANCHO_U
    for k in (1, 2):
        xa, xb = sorted((borde + lado * (k - 1) * PELDANO, borde + lado * k * PELDANO))
        (x0, y0), (x1, y1) = P(xa, y), P(xb, y + h)
        out.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" '
                   f'fill="#efefef" stroke="#52606d" stroke-width="1"/>')
    (lx, ly0), (_, ly1) = P(borde + lado * (2 * PELDANO + 0.5), y), P(0, y + h)
    ly = (ly0 + ly1) / 2
    out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="9.5" fill="#52606d" text-anchor="middle" '
               f'transform="rotate({90 * lado} {lx:.1f} {ly:.1f})">2 peldaños 0.24 × {h * U:.2f}</text>')
    return out


class LienzoCasa(Lienzo):
    """El dibujo del plano de habitaciones, pero sobre el lienzo de este plano:
    metros desde (ox, oy) -> píxeles de aquí."""

    def __init__(self, ox: float, oy: float):
        self.ox, self.oy_m = ox, oy

    def P(self, x: float, y: float) -> tuple[float, float]:
        return P((self.ox + x) / U, (self.oy_m + y) / U)


def dibujar_alas(op: dict) -> list[str]:
    """Bloque de alcobas (ya girado, ver bloque_alcobas) rodeado de corredor cubierto
    por los cuatro lados, más la cota de separación con el Central."""
    out = []
    W, H = op["ancho"], op["alto"]
    ox, oy = op["x"], op["y"]                                  # esquina exterior del corredor
    L = LienzoCasa(ox + CORREDOR, oy + CORREDOR)               # el bloque, dentro del corredor
    # corredor cubierto alrededor (abierto, punteado)
    (k0x, k0y), (k1x, k1y) = P(ox / U, oy / U), P((ox + W + 2 * CORREDOR) / U, (oy + H + 2 * CORREDOR) / U)
    out += [f'<rect x="{k0x:.1f}" y="{k0y:.1f}" width="{k1x - k0x:.1f}" height="{k1y - k0y:.1f}" fill="{hab3x2.C["corredor"]}" '
            f'stroke="#9aa5b1" stroke-width="1" stroke-dasharray="5 4"/>',
            f'<text x="{(k0x + k1x) / 2:.1f}" y="{k0y + CORREDOR * S / 2 + 4:.1f}" font-size="10.5" text-anchor="middle" fill="#3e4c59">'
            f'<tspan font-weight="700">Corredor cubierto</tspan> {CORREDOR:.2f} m alrededor</text>']
    for e in sorted(op["espacios"], key=lambda e: e[7]):   # los de muro al final
        out += L.espacio(*e)
    for m in op["muebles"]:
        out += L.mueble(*m)
    alcobas = {e[0]: e for e in op["espacios"] if e[0].isdigit()}
    de_lado = op.get("giro", 0) % 180 == 90
    for n, ex, ey, *una_linea in op["etiquetas"]:
        _, nom, _, _, w, h, *_ = alcobas[str(n)]
        tx, ty = L.P(ex, ey)
        if una_linea and una_linea[0]:   # franja angosta entre la cama y la ventana: una línea, girada si la franja quedó vertical
            rot = f' transform="rotate(-90 {tx:.1f} {ty:.1f})"' if de_lado else ""
            out.append(f'<text x="{tx:.1f}" y="{ty + 4:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="#1f2933"{rot}>{nom}</text>')
        else:
            out += [f'<text x="{tx:.1f}" y="{ty - 2:.1f}" font-size="12" font-weight="700" text-anchor="middle" fill="#1f2933">{nom}</text>',
                    f'<text x="{tx:.1f}" y="{ty + 12:.1f}" font-size="10" text-anchor="middle" fill="#3e4c59">{w:.2f} × {h:.2f}</text>']
    out += [L.linea(m[:2], m[2:], "#1f2933", 3) for m in op["muros"]]
    for v in op["ventanas"]:
        out += [L.linea(v[:2], v[2:], "#ffffff", 6), L.linea(v[:2], v[2:], "#e03131", 1.6)]
    for eje, fijo, a, b in op["puertas"]:
        p1, p2 = ((fijo, a), (fijo, b)) if eje == "x" else ((a, fijo), (b, fijo))
        out += [L.linea(p1, p2, "#ffffff", 7), L.linea(p1, p2, "#d9480f", 4)]
    out.append(f'<text x="{(k0x + k1x) / 2:.1f}" y="{k0y - 10:.1f}" font-size="12" font-weight="700" text-anchor="middle" fill="#1f2933">'
               f'Alcobas · {op["nombre"].split(" · ")[1].split(":")[0]} · {W:.2f} × {H:.2f} m · girado {op.get("giro", 0)}°</text>')
    # cota de separación Central -> corredor del bloque, a media altura del bloque
    cy_m = oy + CORREDOR + H / 2
    (c1x, cy_), (c2x, _) = P(7.80 / U, cy_m / U), P(ox / U, cy_m / U)
    out += [f'<line x1="{c1x:.1f}" y1="{cy_:.1f}" x2="{c2x:.1f}" y2="{cy_:.1f}" stroke="#2f7fb5" stroke-width="1.2"/>',
            f'<line x1="{c1x:.1f}" y1="{cy_ - 6:.1f}" x2="{c1x:.1f}" y2="{cy_ + 6:.1f}" stroke="#2f7fb5" stroke-width="1.2"/>',
            f'<line x1="{c2x:.1f}" y1="{cy_ - 6:.1f}" x2="{c2x:.1f}" y2="{cy_ + 6:.1f}" stroke="#2f7fb5" stroke-width="1.2"/>',
            f'<text x="{(c1x + c2x) / 2:.1f}" y="{cy_ - 6:.1f}" font-size="11" font-weight="700" text-anchor="middle" fill="#2f7fb5">{SEPARACION_ALAS:.2f} m</text>']
    return out


def generar_svg(grados: int = ROTACION) -> str:
    comprobar_zonas()
    bloque = bloque_alcobas(grados)
    ancho_casa = bloque["x"] + bloque["ancho"] + 2 * CORREDOR
    W = max(900, int(MX * 2 + ancho_casa * S + 60))   # mínimo para que quepan título y leyenda
    H = int(MY + ALTO_U * U * S + 50 + 18 * len(NOTAS))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           '<text x="40" y="42" font-size="22" font-weight="700" fill="#1f2933">Bloque central (7.80 × 9.75 m = 76 m²) y alcobas</text>',
           '<text x="40" y="66" font-size="13" fill="#3e4c59">Vía a la izquierda · Lote 20 arriba · Lote 24 abajo. Muros: lavandería, baño, comedor | terraza, estudio | terraza 4b; lo demás abierto (punteado).</text>',
           '<text x="40" y="86" font-size="13" fill="#3e4c59"><tspan fill="#d9480f" font-weight="700">━━</tspan> entradas y ventanales: vía → comedor (continuo) · terraza → sala · terraza 4b → comedor</text>',
           '<text x="40" y="106" font-size="13" fill="#3e4c59"><tspan fill="#1f2933" font-weight="700">━━</tspan> muro (30 cm de marco a cada lado de las entradas) · terrazas abiertas, sin muro, con 2 peldaños · <tspan fill="#e03131" font-weight="700">─</tspan> ventana</text>',
           f'<text x="{MX}" y="{MY - 26}" font-size="16" font-weight="700" fill="#1f2933">Opción A</text>']
    for z in ZONAS:
        out += dibujar_zona(*z)
    for num, nom, x, y, w, h, col, muro, _ in SUBZONAS:
        out += dibujar_subzona(num, nom, x, y, w, h, col, muro)
    (bx0, by0), (bx1, by1) = P(0, 0), P(ANCHO_U, ALTO_U)
    out.append(f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{bx1 - bx0:.1f}" height="{by1 - by0:.1f}" fill="none" stroke="#1f2933" stroke-width="5"/>')
    for _, _, x, y, w, h, col, _ in ZONAS:
        if col == "terraza":
            out += dibujar_terraza_abierta(x, y, w, h)
    out += [linea(m[:2], m[2:], "#1f2933", 3) for m in MUROS]
    out += [linea(m[:2], m[2:], "#1f2933", 5) for m in MARCOS]
    for v in VENTANAS:
        out += [linea(v[:2], v[2:], "#ffffff", 6), linea(v[:2], v[2:], "#e03131", 1.6)]
    for eje, fijo, a, b in ENTRADAS:
        p1, p2 = ((fijo, a), (fijo, b)) if eje == "x" else ((a, fijo), (b, fijo))
        out += [linea(p1, p2, "#ffffff", 7), linea(p1, p2, "#d9480f", 4)]

    out += dibujar_alas(bloque)

    my = (by0 + by1) / 2
    lx = P(ancho_casa / U, 0)[0] + 30   # LOTE 23 a la derecha de toda la casa
    out.append(f'<text x="{bx0 - 44:.1f}" y="{my:.1f}" font-size="11" fill="#7b8794" text-anchor="middle" transform="rotate(-90 {bx0 - 44:.1f} {my:.1f})">VÍA</text>')
    out.append(f'<text x="{(bx0 + bx1) / 2:.1f}" y="{by0 - 8:.1f}" font-size="11" fill="#7b8794" text-anchor="middle">LOTE 20</text>')
    out.append(f'<text x="{(bx0 + bx1) / 2:.1f}" y="{by1 + 18:.1f}" font-size="11" fill="#7b8794" text-anchor="middle">LOTE 24</text>')
    out.append(f'<text x="{lx:.1f}" y="{my:.1f}" font-size="11" fill="#7b8794" text-anchor="middle" transform="rotate(90 {lx:.1f} {my:.1f})">LOTE 23</text>')
    for k, n in enumerate(NOTAS):
        out.append(f'<text x="{MX}" y="{by1 + 48 + k * 18:.0f}" font-size="12" fill="#3e4c59">• {n}</text>')
    out.append("</svg>")
    return "\n".join(out)


def generar_visor() -> str:
    """HTML con el plano en los 4 giros del bloque de alcobas y botones para cambiar entre ellos."""
    planos = "\n".join(f'<div class="plano" id="g{g}"{"" if g == ROTACION else " hidden"}>{generar_svg(g)}</div>'
                       for g in (0, 90, 180, 270))
    botones = "".join(f'<button data-g="{g}"{" class=activo" if g == ROTACION else ""}>{g}°</button>' for g in (0, 90, 180, 270))
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Rotar bloque de alcobas</title>
<style>
  body {{ margin: 0; padding: 16px; background: #f5f7fa; font-family: "Segoe UI", Arial, sans-serif; color: #1f2933; }}
  .barra {{ display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-bottom: 12px; }}
  button {{ font: inherit; padding: 6px 14px; border: 1px solid #9aa5b1; border-radius: 6px; background: #fff; cursor: pointer; }}
  button.activo {{ background: #1f2933; color: #fff; border-color: #1f2933; }}
  .plano {{ overflow-x: auto; background: #fff; border: 1px solid #e4e7eb; border-radius: 8px; }}
  .plano svg {{ display: block; max-width: 100%; height: auto; }}
</style></head><body>
<div class="barra"><strong>Girar el bloque de alcobas:</strong>{botones}
  <button id="sig">↻ siguiente</button><span style="color:#52606d">(también con la tecla R)</span></div>
{planos}
<script>
  const giros = [0, 90, 180, 270];
  let actual = {ROTACION};
  function mostrar(g) {{
    actual = g;
    giros.forEach(x => document.getElementById("g" + x).hidden = x !== g);
    document.querySelectorAll("button[data-g]").forEach(b => b.classList.toggle("activo", +b.dataset.g === g));
  }}
  document.querySelectorAll("button[data-g]").forEach(b => b.onclick = () => mostrar(+b.dataset.g));
  const siguiente = () => mostrar(giros[(giros.indexOf(actual) + 1) % 4]);
  document.getElementById("sig").onclick = siguiente;
  document.addEventListener("keydown", e => {{ if (e.key === "r" || e.key === "R") siguiente(); }});
</script>
</body></html>
"""


def main() -> None:
    here = Path(__file__).parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(here.parent / "planos" / "propuestas_bloque_central.svg"))
    parser.add_argument("--rotacion", type=int, choices=(0, 90, 180, 270), default=ROTACION,
                        help="giro del bloque de alcobas en grados, horario (por defecto ROTACION)")
    args = parser.parse_args()
    Path(args.out).write_text(generar_svg(args.rotacion), encoding="utf-8")
    visor = Path(args.out).with_name(Path(args.out).stem + "_rotaciones.html")
    visor.write_text(generar_visor(), encoding="utf-8")
    print(f"OK: {args.out}\nOK: {visor}")


if __name__ == "__main__":
    main()
