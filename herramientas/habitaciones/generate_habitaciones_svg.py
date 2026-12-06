#!/usr/bin/env python3
"""Dibuja opciones de 3 habitaciones en línea que comparten 1 baño mixto, en SVG.

Uso:
    python generate_habitaciones_svg.py [--out ../../planos/habitaciones/opciones_habitaciones.svg]

Mismo sistema que generate_bloque_central_svg.py, pero solo para las habitaciones
(lo que antes eran el Ala der. y el Ala izq.). Las tres alcobas son iguales: se
arman con habitacion() a partir de las medidas de abajo (alcoba, cama, mesita,
clóset, ventana, puerta). Cada opción solo cambia el orden de las piezas y la
forma del baño; para cambiar el dibujo se editan esas medidas u OPCIONES y se
vuelve a correr el script. Las opciones salen una debajo de otra para compararlas.

Todo en METROS, con origen en la esquina sup-izq de cada opción (la cara que mira
al Central). Orientación como en el plano del lote: Central a la izquierda,
Lote 20 arriba (ventanas), Lote 24 abajo (corredor y puertas), Lote 23 a la derecha.
"""
from __future__ import annotations

import argparse
from pathlib import Path

C = {1: "#e6edf4", 2: "#e3efe6", 3: "#f3ece0",          # alcobas 1, 2, 3
     "bano": "#cfe3ea", "corredor": "#e2ecd9",
     "cama": "#ffffff", "almohada": "#e4e7eb", "mesita": "#d9c7a8", "closet": "#cfd8e3"}

# ---------------------------------------------------------------------------
# La alcoba (METROS): igual en las tres
# ---------------------------------------------------------------------------
ANCHO_ALC, FONDO_ALC = 2.00, 3.00   # pared del fondo (ventana) de 2 m; paredes laterales de 3 m
CAMA = (1.40, 1.80)                 # ancho × largo; cabecera contra la ventana, mirando a la puerta, centrada
MESITA = (0.30, 0.40)               # a la derecha de la cama, contra la pared del fondo
CLOSET = (0.60, 1.05)               # fondo × largo; a la izquierda, contra la pared de 3 m,
                                    # centrado entre la cama y la pared de la puerta
VENTANA = 1.60                      # ventana grande, centrada en la pared del fondo
PUERTA = (1.00, 0.80)               # desde el borde izq. de la alcoba, ancho; a la derecha del clóset
ANCHO_BANO = 1.20                   # baño mixto a todo el fondo de la alcoba
CORREDOR = 1.00                     # corredor cubierto exterior, no suma al área cerrada


def habitacion(n: int, x0: float) -> dict:
    """Alcoba n con su cama, mesita, clóset, ventana y puerta, desde x0.
    Mueble: (tipo, alcoba, x, y, ancho, alto, lado); lado = hacia dónde va la cabecera
    de la cama o el frente (puertas) del clóset: 'arriba', 'abajo', 'izq' o 'der'."""
    cw, cl = CAMA
    cx = x0 + (ANCHO_ALC - cw) / 2
    hueco = FONDO_ALC - cl                         # entre el pie de la cama y la pared de la puerta
    return {"espacios": [(str(n), f"Alcoba {n}", x0, 0.0, ANCHO_ALC, FONDO_ALC, C[n], False)],
            "muebles": [("cama", n, cx, 0.0, cw, cl, "arriba"),
                        ("mesita", n, cx + cw, 0.0, *MESITA, None),
                        ("closet", n, x0, cl + (hueco - CLOSET[1]) / 2, *CLOSET, "der")],
            "etiquetas": [(n, x0 + (CLOSET[0] + ANCHO_ALC) / 2, cl + hueco / 2)],   # en el hueco libre
            "ventanas": [(x0 + (ANCHO_ALC - VENTANA) / 2, 0.0, x0 + (ANCHO_ALC + VENTANA) / 2, 0.0)],
            "puertas": [("y", FONDO_ALC, x0 + PUERTA[0], x0 + PUERTA[0] + PUERTA[1])]}


def bano(x0: float, lavamanos_afuera: bool = False, fondo: float = FONDO_ALC) -> dict:
    """Baño mixto de ANCHO_BANO × fondo desde x0, abierto al corredor."""
    a, f = ANCHO_BANO, fondo
    puerta = (x0 + (a - 0.70) / 2, x0 + (a + 0.70) / 2)
    if not lavamanos_afuera:
        return {"espacios": [("B", "Baño mixto", x0, 0.0, a, f, C["bano"], True)],
                "puertas": [("y", f, *puerta)]}
    return {"espacios": [("B1", "Ducha y sanitario", x0, 0.0, a, f - 0.80, C["bano"], True),
                         ("B2", "Lavamanos", x0, f - 0.80, a, 0.80, C["bano"], False)],
            "muros": [(x0, f - 0.80, x0, f), (x0 + a, f - 0.80, x0 + a, f)],
            "bordes_abiertos": [(x0, f, x0 + a, f)],       # lavamanos sin muro hacia el corredor
            "puertas": [("y", f - 0.80, *puerta)]}


def opcion(nombre: str, nota: str, orden: list, lavamanos_afuera: bool = False,
           hab=habitacion, ancho_alc: float = ANCHO_ALC, fondo: float = FONDO_ALC) -> dict:
    """Pone en fila las piezas de `orden` (1, 2, 3 = alcobas; 'B' = baño) y junta sus listas.
    `hab`, `ancho_alc` y `fondo` permiten usar otra alcoba (ver generate_habitaciones_3x2_svg.py)."""
    op = {"nombre": nombre, "nota": nota, "alto": fondo, "corredor": CORREDOR,
          "espacios": [], "muebles": [], "etiquetas": [], "muros": [], "ventanas": [], "puertas": [], "bordes_abiertos": []}
    x = 0.0
    for k, pieza in enumerate(orden):
        if k:   # muro entre una pieza y la siguiente
            op["muros"].append((x, 0.0, x, fondo))
        parte = bano(x, lavamanos_afuera, fondo) if pieza == "B" else hab(pieza, x)
        for clave, lista in parte.items():
            op[clave] += lista
        x += ANCHO_BANO if pieza == "B" else ancho_alc
    op["ancho"] = x
    return op


# ---------------------------------------------------------------------------
# Opciones: dónde va el baño mixto
# ---------------------------------------------------------------------------
OPCIONES = [
    opcion("Opción A · Baño al medio",
           "El baño entre la alcoba 2 y la 3: a mitad del corredor para las tres.",
           [1, 2, "B", 3]),
    opcion("Opción B · Baño al extremo del Lote 23",
           "Las tres alcobas seguidas y el baño al final: solo la alcoba 3 comparte muro con el baño.",
           [1, 2, 3, "B"]),
    opcion("Opción C · Baño al extremo del Central",
           "El baño queda primero, el más cerca del Central (también lo pueden usar las visitas).",
           ["B", 1, 2, 3]),
    opcion("Opción D · Baño al medio, lavamanos afuera",
           "Como A, pero el lavamanos abierto al corredor y ducha + sanitario cerrados: uno se baña mientras otro usa el lavamanos.",
           [1, 2, "B", 3], lavamanos_afuera=True),
]

# ---------------------------------------------------------------------------
# Dibujo
# ---------------------------------------------------------------------------
S = 90.0                    # píxeles por metro
MX = 150                    # margen izquierdo
CAB = 120                   # alto del encabezado general
SEP = 150                   # aire entre opciones (leyenda de la anterior, título, nota y cotas)


def comprobar(op: dict) -> None:
    """Los espacios llenan la opción sin huecos ni encimes (celdas de 5 cm); los muebles
    caen dentro de su alcoba sin encimarse; hay 3 alcobas iguales y 1 baño mixto."""
    nombre, W, H = op["nombre"], op["ancho"], op["alto"]
    celdas: dict[tuple[int, int], str] = {}
    for num, nom, x, y, w, h, *_ in op["espacios"]:
        assert x >= -1e-6 and y >= -1e-6 and x + w <= W + 1e-6 and y + h <= H + 1e-6, f"{nombre}: {num} {nom} se sale"
        for cx in range(round(x * 20), round((x + w) * 20)):
            for cy in range(round(y * 20), round((y + h) * 20)):
                assert (cx, cy) not in celdas, f"{nombre}: {num} {nom} se encima con {celdas[(cx, cy)]}"
                celdas[(cx, cy)] = f"{num} {nom}"
    falta = round(W * 20) * round(H * 20) - len(celdas)
    assert falta == 0, f"{nombre}: faltan {falta / 400:.2f} m² por llenar"
    alcobas = {e[0]: e for e in op["espacios"] if e[0].isdigit()}
    assert sorted(alcobas) == ["1", "2", "3"], f"{nombre}: deben ser 3 alcobas"
    assert any(e[0].startswith("B") for e in op["espacios"]), f"{nombre}: falta el baño mixto"
    for tipo, n, x, y, w, h, _ in op["muebles"]:
        _, _, ax, ay, aw, ah, *_ = alcobas[str(n)]
        assert ax - 1e-6 <= x and x + w <= ax + aw + 1e-6 and ay - 1e-6 <= y and y + h <= ay + ah + 1e-6, \
            f"{nombre}: {tipo} de la alcoba {n} se sale"
    for i, (t1, n1, x1, y1, w1, h1, _) in enumerate(op["muebles"]):
        for t2, n2, x2, y2, w2, h2, _ in op["muebles"][i + 1:]:
            assert not (x1 < x2 + w2 - 1e-6 and x2 < x1 + w1 - 1e-6 and y1 < y2 + h2 - 1e-6 and y2 < y1 + h1 - 1e-6), \
                f"{nombre}: {t1} y {t2} se enciman"


class Lienzo:
    """Pasa metros de una opción a píxeles (cada opción con su propio origen)."""

    def __init__(self, oy: float):
        self.oy = oy

    def P(self, x: float, y: float) -> tuple[float, float]:
        return MX + x * S, self.oy + y * S

    def rect(self, x, y, w, h, extra: str) -> tuple[str, float, float, float, float]:
        (x0, y0), (x1, y1) = self.P(x, y), self.P(x + w, y + h)
        return (f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" {extra}/>',
                x0, y0, x1, y1)

    def linea(self, a, b, color: str, grosor: float) -> str:
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{color}" stroke-width="{grosor}"/>')

    def espacio(self, num, nom, x, y, w, h, col, muro) -> list[str]:
        borde = 'stroke="#1f2933" stroke-width="3"' if muro else 'stroke="#9aa5b1" stroke-width="1" stroke-dasharray="5 4"'
        r, x0, y0, x1, y1 = self.rect(x, y, w, h, f'fill="{col}" {borde}')
        out = [r]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        dims = f"{w:.2f} × {h:.2f}"
        if num.isdigit():          # alcoba: el nombre va en op["etiquetas"] (hueco libre entre muebles)
            pass
        elif h >= 1.5 * w:         # angosto y alto (baño): en vertical
            rot = f'transform="rotate(-90 {cx:.1f} {cy:.1f})"'
            out += [f'<text x="{cx:.1f}" y="{cy - 2:.1f}" font-size="12" font-weight="700" text-anchor="middle" fill="#1f2933" {rot}>{nom}</text>',
                    f'<text x="{cx:.1f}" y="{cy + 12:.1f}" font-size="10.5" text-anchor="middle" fill="#3e4c59" {rot}>{dims}</text>']
        else:                      # bajo (lavamanos, baño girado): nombre y medidas en dos líneas
            out += [f'<text x="{cx:.1f}" y="{cy - 1:.1f}" font-size="10" font-weight="700" text-anchor="middle" fill="#1f2933">{nom}</text>',
                    f'<text x="{cx:.1f}" y="{cy + 10:.1f}" font-size="9" text-anchor="middle" fill="#3e4c59">{dims}</text>']
        return out

    def mueble(self, tipo, n, x, y, w, h, lado) -> list[str]:
        trazo = 'stroke="#52606d" stroke-width="1.3"'
        if tipo == "cama":   # lado = cabecera
            r, x0, y0, x1, y1 = self.rect(x, y, w, h, f'fill="{C["cama"]}" {trazo}')
            alm = {"arriba": (x + 0.10, y + 0.08, w - 0.20, 0.32), "abajo": (x + 0.10, y + h - 0.40, w - 0.20, 0.32),
                   "izq": (x + 0.08, y + 0.10, 0.32, h - 0.20), "der": (x + w - 0.40, y + 0.10, 0.32, h - 0.20)}[lado]
            a, *_ = self.rect(*alm, f'fill="{C["almohada"]}" {trazo} rx="5"')
            cobija = {"arriba": ((x, y + 0.55), (x + w, y + 0.55)), "abajo": ((x, y + h - 0.55), (x + w, y + h - 0.55)),
                      "izq": ((x + 0.55, y), (x + 0.55, y + h)), "der": ((x + w - 0.55, y), (x + w - 0.55, y + h))}[lado]
            # texto centrado en la parte de la cobija (sin la almohada)
            lx0, ly0 = self.P(x + (0.55 if lado == "izq" else 0), y + (0.55 if lado == "arriba" else 0))
            lx1, ly1 = self.P(x + w - (0.55 if lado == "der" else 0), y + h - (0.55 if lado == "abajo" else 0))
            cx, cy = (lx0 + lx1) / 2, (ly0 + ly1) / 2 - 3
            return [r, a, self.linea(*cobija, "#9aa5b1", 1),
                    f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="12" font-weight="700" text-anchor="middle" fill="#3e4c59">Cama</text>',
                    f'<text x="{cx:.1f}" y="{cy + 14:.1f}" font-size="10.5" text-anchor="middle" fill="#3e4c59">{w:.2f} × {h:.2f}</text>']
        if tipo == "mesita":
            r, x0, y0, x1, y1 = self.rect(x, y, w, h, f'fill="{C["mesita"]}" {trazo}')
            return [r, f'<text x="{(x0 + x1) / 2:.1f}" y="{(y0 + y1) / 2 + 3:.1f}" font-size="8" text-anchor="middle" fill="#1f2933">M</text>']
        # clóset: lado = frente (puertas), marcado con línea gruesa y tirador al medio
        r, x0, y0, x1, y1 = self.rect(x, y, w, h, f'fill="{C["closet"]}" {trazo}')
        frente, tirador = {"der": (((x + w, y), (x + w, y + h)), ((x + w - 0.05, y + h / 2), (x + w, y + h / 2))),
                           "izq": (((x, y), (x, y + h)), ((x, y + h / 2), (x + 0.05, y + h / 2))),
                           "abajo": (((x, y + h), (x + w, y + h)), ((x + w / 2, y + h - 0.05), (x + w / 2, y + h))),
                           "arriba": (((x, y), (x + w, y)), ((x + w / 2, y), (x + w / 2, y + 0.05)))}[lado]
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        rot = f'transform="rotate(-90 {cx:.1f} {cy:.1f})"' if h > w else ""
        return [r, self.linea(*frente, "#1f2933", 2.5), self.linea(*tirador, "#52606d", 1),
                f'<text x="{cx:.1f}" y="{cy - 1:.1f}" font-size="9" font-weight="700" text-anchor="middle" fill="#1f2933" {rot}>Clóset</text>',
                f'<text x="{cx:.1f}" y="{cy + 10:.1f}" font-size="8" text-anchor="middle" fill="#3e4c59" {rot}>{min(w, h):.2f} × {max(w, h):.2f}</text>']

    def cota(self, a, b, texto: str, desfase: float) -> list[str]:
        """Cota entre a y b (metros), corrida `desfase` px hacia afuera."""
        (x1, y1), (x2, y2) = self.P(*a), self.P(*b)
        az = 'stroke="#2f7fb5" stroke-width="1.2"'
        if y1 == y2:
            y = y1 + desfase
            return [f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" {az}/>',
                    f'<line x1="{x1:.1f}" y1="{y - 6:.1f}" x2="{x1:.1f}" y2="{y + 6:.1f}" {az}/>',
                    f'<line x1="{x2:.1f}" y1="{y - 6:.1f}" x2="{x2:.1f}" y2="{y + 6:.1f}" {az}/>',
                    f'<text x="{(x1 + x2) / 2:.1f}" y="{y - 5:.1f}" font-size="11" font-weight="700" text-anchor="middle" fill="#2f7fb5">{texto}</text>']
        x, my = x1 + desfase, (y1 + y2) / 2
        return [f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" {az}/>',
                f'<line x1="{x - 6:.1f}" y1="{y1:.1f}" x2="{x + 6:.1f}" y2="{y1:.1f}" {az}/>',
                f'<line x1="{x - 6:.1f}" y1="{y2:.1f}" x2="{x + 6:.1f}" y2="{y2:.1f}" {az}/>',
                f'<text x="{x - 6:.1f}" y="{my:.1f}" font-size="11" font-weight="700" text-anchor="middle" fill="#2f7fb5" '
                f'transform="rotate(-90 {x - 6:.1f} {my:.1f})">{texto}</text>']


def dibujar_opcion(op: dict, oy: float) -> list[str]:
    L = Lienzo(oy)
    W, H = op["ancho"], op["alto"]
    cor = op.get("corredor", 0.0)
    (bx0, by0), (bx1, by1) = L.P(0, 0), L.P(W, H)
    # espacios con número que empieza en E = exteriores (patio, corredor): no suman al área cerrada
    ext = sum(w * h for n, _, _, _, w, h, *_ in op["espacios"] if n.startswith("E")) + W * cor
    area = f"{W * H - (ext - W * cor):.1f} m² cerrados + {ext:.1f} m² exteriores" if ext - W * cor else \
           f"{W * H:.1f} m²" + (f" + corredor exterior {W * cor:.1f} m²" if cor else "")
    out = [f'<text x="{MX}" y="{by0 - 62:.1f}" font-size="16" font-weight="700" fill="#1f2933">{op["nombre"]} '
           f'<tspan font-weight="400" fill="#3e4c59">· {W:.2f} × {H:.2f} m = {area}</tspan></text>',
           f'<text x="{MX}" y="{by0 - 43:.1f}" font-size="12" fill="#3e4c59">{op["nota"]}</text>']
    if cor:   # corredor cubierto por fuera del área cerrada, hacia el Lote 24
        (_, cy1) = L.P(0, H + cor)
        out += [f'<rect x="{bx0:.1f}" y="{by1:.1f}" width="{bx1 - bx0:.1f}" height="{cy1 - by1:.1f}" fill="{C["corredor"]}" '
                f'stroke="#9aa5b1" stroke-width="1" stroke-dasharray="5 4"/>',
                f'<text x="{(bx0 + bx1) / 2:.1f}" y="{(by1 + cy1) / 2 + 4:.1f}" font-size="11" text-anchor="middle" fill="#3e4c59">'
                f'<tspan font-weight="700">Corredor cubierto</tspan> (exterior, no suma al área) {W:.2f} × {cor:.2f}</text>']
    for e in sorted(op["espacios"], key=lambda e: e[7]):   # los de muro al final, para que no los tape un vecino
        out += L.espacio(*e)
    for m in op["muebles"]:
        out += L.mueble(*m)
    alcobas = {e[0]: e for e in op["espacios"] if e[0].isdigit()}
    for n, ex, ey, *una_linea in op.get("etiquetas", []):   # (n, x, y[, True = en una sola línea])
        _, nom, _, _, w, h, *_ = alcobas[str(n)]
        tx, ty = L.P(ex, ey)
        if una_linea and una_linea[0]:
            out.append(f'<text x="{tx:.1f}" y="{ty + 4:.1f}" font-size="11" text-anchor="middle" fill="#1f2933">'
                       f'<tspan font-weight="700">{nom}</tspan> · {w:.2f} × {h:.2f}</text>')
            continue
        out += [f'<text x="{tx:.1f}" y="{ty - 2:.1f}" font-size="13" font-weight="700" text-anchor="middle" fill="#1f2933">{nom}</text>',
                f'<text x="{tx:.1f}" y="{ty + 13:.1f}" font-size="10.5" text-anchor="middle" fill="#3e4c59">{w:.2f} × {h:.2f}</text>']
    if not op.get("sin_perimetro"):   # sin perímetro: cada pieza trae sus muros (hay patios y corredor adentro)
        out.append(f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{bx1 - bx0:.1f}" height="{by1 - by0:.1f}" fill="none" stroke="#1f2933" stroke-width="5"/>')
    for a in op.get("bordes_abiertos", []):   # tapa el perímetro: borde fino, sin muro
        out += [L.linea(a[:2], a[2:], "#ffffff", 6), L.linea(a[:2], a[2:], "#52606d", 1)]
    out += [L.linea(m[:2], m[2:], "#1f2933", 3) for m in op["muros"]]
    for v in op["ventanas"]:
        out += [L.linea(v[:2], v[2:], "#ffffff", 7), L.linea(v[:2], v[2:], "#e03131", 1.8)]
    for eje, fijo, a, b in op["puertas"]:
        p1, p2 = ((fijo, a), (fijo, b)) if eje == "x" else ((a, fijo), (b, fijo))
        out += [L.linea(p1, p2, "#ffffff", 8), L.linea(p1, p2, "#d9480f", 4.5)]
    out += L.cota((0, 0), (W, 0), f"{W:.2f} m", -16)
    out += L.cota((0, 0), (0, H), f"{H:.2f} m", -22)
    my = (by0 + by1) / 2
    out += [f'<text x="{bx0 - 56:.1f}" y="{my:.1f}" font-size="10" fill="#7b8794" text-anchor="middle" '
            f'transform="rotate(-90 {bx0 - 56:.1f} {my:.1f})">← CENTRAL</text>',
            f'<text x="{bx1 + 22:.1f}" y="{my:.1f}" font-size="10" fill="#7b8794" text-anchor="middle" '
            f'transform="rotate(90 {bx1 + 22:.1f} {my:.1f})">LOTE 23</text>',
            f'<text x="{(bx0 + bx1) / 2:.1f}" y="{by1 + cor * S + 16:.1f}" font-size="10" fill="#7b8794" text-anchor="middle">LOTE 24</text>']
    return out


def generar_svg(opciones: list | None = None, titulo: str | None = None, lineas: list[str] | None = None) -> str:
    """SVG con las opciones una debajo de otra. Sin argumentos dibuja las de este archivo."""
    cw, cl = CAMA
    opciones = OPCIONES if opciones is None else opciones
    titulo = titulo or "Habitaciones: 3 alcobas iguales en línea · 1 baño mixto compartido"
    lineas = lineas or [
        f"Alcoba {ANCHO_ALC:.2f} × {FONDO_ALC:.2f} con ventana de {VENTANA:.2f} al fondo (Lote 20) · cama {cw:.2f} × {cl:.2f} centrada contra la ventana, mirando a la puerta",
        f"Mesita (M) a la derecha · clóset {CLOSET[0]:.2f} × {CLOSET[1]:.2f} a la izquierda, centrado entre la cama y la puerta · puertas al corredor (Lote 24)"]
    for op in opciones:
        comprobar(op)
    ancho = max(op["ancho"] for op in opciones)
    W = max(900, int(MX + ancho * S + 80))
    H = int(CAB + sum(SEP + (op["alto"] + op.get("corredor", 0.0)) * S for op in opciones) + 50)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="Segoe UI, Arial, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
           f'<text x="40" y="42" font-size="22" font-weight="700" fill="#1f2933">{titulo}</text>']
    out += [f'<text x="40" y="{66 + 18 * k}" font-size="13" fill="#3e4c59">{t}</text>' for k, t in enumerate(lineas[:2])]
    out.append('<text x="40" y="104" font-size="13" fill="#3e4c59"><tspan fill="#d9480f" font-weight="700">━━</tspan> puertas · '
               '<tspan fill="#1f2933" font-weight="700">━━</tspan> muro · <tspan fill="#e03131" font-weight="700">─</tspan> ventana · punteado = abierto</text>')
    oy = CAB
    for op in opciones:
        oy += SEP
        out += dibujar_opcion(op, oy)
        oy += (op["alto"] + op.get("corredor", 0.0)) * S
    out.append("</svg>")
    return "\n".join(out)


def main() -> None:
    here = Path(__file__).parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(here.parent.parent / "planos" / "habitaciones" / "opciones_habitaciones.svg"))
    args = parser.parse_args()
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(generar_svg(), encoding="utf-8")
    print(f"OK: {args.out}")


if __name__ == "__main__":
    main()
