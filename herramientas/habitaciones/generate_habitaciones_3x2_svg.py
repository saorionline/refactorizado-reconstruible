#!/usr/bin/env python3
"""Dibuja opciones con alcobas verticales (2 × 3) y horizontales (3 × 2) mezcladas, y 1 baño mixto, en SVG.

Uso:
    python generate_habitaciones_3x2_svg.py [--out ../../planos/habitaciones/opciones_habitaciones_3x2.svg]

Variante de generate_habitaciones_svg.py (de donde toma el dibujo y las revisiones).
Hay dos alcobas tipo, con los mismos muebles (cama 1.40 × 1.80, mesita, clóset 0.60 × 1.05):
  V = vertical, 2 × 3: la de generate_habitaciones_svg.py (cabecera contra la ventana).
  H = horizontal, 3 × 2: la Opción D elegida (cabecera en la pared lateral, clóset junto a la entrada).
Cada opción las acomoda distinto alrededor del baño mixto; pieza() las pone en su sitio
y las voltea (espejo izq/der o arriba/abajo). Los huecos que dejan las distintas
profundidades quedan como patios (exteriores, número E…), igual que el corredor.

ELEGIDA es la opción que usa el plano de la casa (generate_bloque_central_svg.py):
hoy la Opción B · Peine. OPCION_D (todas horizontales) queda de referencia; no se dibuja aquí.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from generate_habitaciones_svg import C, CAMA, CLOSET, generar_svg, habitacion, opcion  # noqa: E402

ANCHO_ALC, FONDO_ALC = 3.00, 2.00   # alcoba horizontal: ventana y puerta en las paredes de 3 m
LARGO, ANCHO = CAMA[1], CAMA[0]     # cama acostada: 1.80 a lo largo, 1.40 de fondo
Y_CAMA = (FONDO_ALC - ANCHO) / 2    # centrada de arriba a abajo (0.30 libres a cada lado)
MESITA = (0.40, 0.30)               # junto a la cabecera, del lado del corredor
CL_F, CL_L = CLOSET                 # clóset 0.60 de fondo × 1.05 de largo
PUERTA = 0.80
EXTERIOR = {"patio": "#d6e8cc", "corredor": C["corredor"], "hall": "#f0f0f0"}


def alcoba(n: int, x0: float, closet: tuple, ventana: tuple, puerta_x: float, cabecera: str = "izq") -> dict:
    """Alcoba horizontal de 3 × 2 desde x0. `closet` = (x, y, ancho, alto, frente) relativo a x0;
    `ventana` = (desde, hasta) y `puerta_x` = inicio de la puerta, relativos a x0."""
    cx = x0 if cabecera == "izq" else x0 + ANCHO_ALC - LARGO
    mx = x0 if cabecera == "izq" else x0 + ANCHO_ALC - MESITA[0]
    kx, ky, kw, kh, frente = closet
    return {"espacios": [(str(n), f"Alcoba {n}", x0, 0.0, ANCHO_ALC, FONDO_ALC, C[n], False)],
            "muebles": [("cama", n, cx, Y_CAMA, LARGO, ANCHO, cabecera),
                        ("mesita", n, mx, Y_CAMA + ANCHO, *MESITA, None),
                        ("closet", n, x0 + kx, ky, kw, kh, frente)],
            # nombre de la alcoba en la franja libre entre la ventana y la cama
            "etiquetas": [(n, cx + LARGO / 2, Y_CAMA / 2, True)],
            "ventanas": [(x0 + ventana[0], 0.0, x0 + ventana[1], 0.0)],
            "puertas": [("y", FONDO_ALC, x0 + puerta_x, x0 + puerta_x + PUERTA)]}


def alcoba_h(n: int, x0: float = 0.0) -> dict:
    """La alcoba horizontal elegida (Opción D): cama a la derecha, clóset junto a la entrada."""
    return alcoba(n, x0, closet=(0.0, 0.0, CL_F, CL_L, "der"), ventana=(0.70, 2.30), puerta_x=0.10, cabecera="der")


# ---------------------------------------------------------------------------
# Piezas: alcobas V/H volteables, baño y exteriores, todas con sus muros
# ---------------------------------------------------------------------------
TIPOS = {"V": (habitacion, 2.00, 3.00),          # (constructor, ancho, fondo) con la puerta abajo
         "H": (alcoba_h, ANCHO_ALC, FONDO_ALC)}


def _muros_rect(x, y, w, h) -> list[tuple]:
    return [(x, y, x + w, y), (x + w, y, x + w, y + h), (x, y + h, x + w, y + h), (x, y, x, y + h)]


def pieza(n: int, tipo: str, x0: float, y0: float, espejo_x: bool = False, puerta_arriba: bool = False) -> dict:
    """Alcoba tipo 'V' o 'H' en (x0, y0). espejo_x = clóset y cama al otro lado;
    puerta_arriba = ventana abajo y puerta arriba (espejo arriba/abajo)."""
    hacer, a, b = TIPOS[tipo]
    p = hacer(n, 0.0)
    fx, fy = espejo_x, puerta_arriba
    X = lambda x: (a - x if fx else x) + x0      # noqa: E731
    Y = lambda y: (b - y if fy else y) + y0      # noqa: E731
    rx = lambda x, w: (a - x - w if fx else x) + x0   # noqa: E731
    ry = lambda y, h: (b - y - h if fy else y) + y0   # noqa: E731
    lado = {"izq": "der" if fx else "izq", "der": "izq" if fx else "der",
            "arriba": "abajo" if fy else "arriba", "abajo": "arriba" if fy else "abajo", None: None}
    out = {"espacios": [(k, nom, rx(x, w), ry(y, h), w, h, col, m) for k, nom, x, y, w, h, col, m in p["espacios"]],
           "muebles": [(t, k, rx(x, w), ry(y, h), w, h, lado[s]) for t, k, x, y, w, h, s in p["muebles"]],
           "etiquetas": [(k, X(x), Y(y), *r) for k, x, y, *r in p["etiquetas"]],
           "ventanas": [(X(x1), Y(y1), X(x2), Y(y2)) for x1, y1, x2, y2 in p["ventanas"]],
           "puertas": [], "muros": _muros_rect(x0, y0, a, b)}
    for eje, f, d, h in p["puertas"]:
        if eje == "y":
            out["puertas"].append(("y", Y(f), *sorted((X(d), X(h)))))
        else:
            out["puertas"].append(("x", X(f), *sorted((Y(d), Y(h)))))
    return out


def bano(x0: float, y0: float, w: float, h: float, puerta: str = "abajo", ventana: str = "arriba") -> dict:
    """Baño mixto con muros, puerta de 0.70 centrada en el lado `puerta` y ventana
    de 0.60 centrada en el lado `ventana` (arriba o abajo)."""
    if puerta in ("abajo", "arriba"):
        p = ("y", y0 + (h if puerta == "abajo" else 0), x0 + (w - 0.70) / 2, x0 + (w + 0.70) / 2)
    else:
        p = ("x", x0 + (w if puerta == "der" else 0), y0 + (h - 0.70) / 2, y0 + (h + 0.70) / 2)
    vy = y0 + (h if ventana == "abajo" else 0)
    return {"espacios": [("B", "Baño mixto", x0, y0, w, h, C["bano"], True)],
            "puertas": [p], "ventanas": [(x0 + (w - 0.60) / 2, vy, x0 + (w + 0.60) / 2, vy)],
            "muros": _muros_rect(x0, y0, w, h)}


def exterior(num: str, nombre: str, x0: float, y0: float, w: float, h: float, tipo: str = "patio") -> dict:
    """Patio o corredor: abierto (punteado), no suma al área cerrada (número E…).
    tipo 'hall' = circulación interior: sí suma (número sin E)."""
    return {"espacios": [(num, nombre, x0, y0, w, h, EXTERIOR[tipo], False)]}


def mezcla(nombre: str, nota: str, ancho: float, alto: float, piezas: list[dict],
           muros: list | None = None, puertas: list | None = None) -> dict:
    """Junta las piezas en una opción del tamaño dado (sin perímetro común)."""
    op = {"nombre": nombre, "nota": nota, "ancho": ancho, "alto": alto, "sin_perimetro": True,
          "espacios": [], "muebles": [], "etiquetas": [], "muros": list(muros or []),
          "ventanas": [], "puertas": list(puertas or []), "bordes_abiertos": []}
    for p in piezas:
        for clave, lista in p.items():
            op[clave] += lista
    return op


# ---------------------------------------------------------------------------
# La elegida (plano de la casa) y las opciones mezcladas
# ---------------------------------------------------------------------------
# Opción D (todas horizontales): estuvo en el plano de la casa antes de la B; se guarda de referencia
OPCION_D = opcion("Opción D · Cama a la derecha, clóset junto a la entrada",
                 "Tres alcobas horizontales iguales; el baño mixto de primero, hacia el Central.",
                 ["B", 1, 2, 3], hab=alcoba_h, ancho_alc=ANCHO_ALC, fondo=FONDO_ALC)

OPCIONES = [
    mezcla("Opción A · Escalonada: vertical, horizontal, vertical",
           "La horizontal se retira 1 m y deja un patio al que dan su ventana y la del baño. Todo abre al corredor (Lote 24).",
           8.20, 4.00,
           [exterior("E1", "Patio", 0.00, 0.00, 1.20, 1.00),
            bano(0.00, 1.00, 1.20, 2.00),
            pieza(1, "V", 1.20, 0.00),
            exterior("E2", "Patio", 3.20, 0.00, 3.00, 1.00),
            pieza(2, "H", 3.20, 1.00),
            pieza(3, "V", 6.20, 0.00, espejo_x=True),
            exterior("E3", "Corredor cubierto", 0.00, 3.00, 8.20, 1.00, "corredor")]),

    mezcla("Opción B · Peine: dos verticales frente a horizontal + baño",
           "Hall interior al medio, entrando desde el Central: arriba dos verticales (ventanas al Lote 20), abajo el baño y la horizontal (ventana al Lote 24).",
           4.00, 6.00,
           [pieza(1, "V", 0.00, 0.00),
            pieza(2, "V", 2.00, 0.00, espejo_x=True),
            exterior("H", "Hall", 0.00, 3.00, 4.00, 1.00, "hall"),
            bano(0.00, 4.00, 1.00, 2.00, puerta="arriba", ventana="abajo"),
            pieza(3, "H", 1.00, 4.00, puerta_arriba=True)],
           muros=[(0.00, 3.00, 0.00, 4.00), (4.00, 3.00, 4.00, 4.00)],   # extremos del hall
           puertas=[("x", 0.00, 3.10, 3.90)]),                             # entrada al hall desde el Central
    # (ELEGIDA, abajo, es esta Opción B)

    mezcla("Opción C · Horizontales en los extremos, vertical y baño al centro",
           "Las dos horizontales se retiran 1 m (patios en las puntas); la vertical y el baño, al centro, llegan hasta el Lote 20.",
           9.20, 4.00,
           [exterior("E1", "Patio", 0.00, 0.00, 3.00, 1.00),
            pieza(1, "H", 0.00, 1.00),
            pieza(2, "V", 3.00, 0.00),
            bano(5.00, 0.00, 1.20, 3.00),
            exterior("E2", "Patio", 6.20, 0.00, 3.00, 1.00),
            pieza(3, "H", 6.20, 1.00, espejo_x=True),
            exterior("E3", "Corredor cubierto", 0.00, 3.00, 9.20, 1.00, "corredor")]),
]

# la que usa el plano de la casa (generate_bloque_central_svg.py): la Opción B · Peine
ELEGIDA = next(op for op in OPCIONES if op["nombre"].startswith("Opción B"))


def main() -> None:
    here = Path(__file__).parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(here.parent.parent / "planos" / "habitaciones" / "opciones_habitaciones_3x2.svg"))
    args = parser.parse_args()
    svg = generar_svg(
        OPCIONES,
        "Habitaciones verticales (2 × 3) y horizontales (3 × 2) mezcladas · 1 baño mixto",
        [f"V = vertical 2.00 × 3.00 (cabecera contra la ventana) · H = horizontal {ANCHO_ALC:.2f} × {FONDO_ALC:.2f} (cabecera en la pared lateral, clóset junto a la entrada)",
         f"Mismos muebles en todas: cama {CAMA[0]:.2f} × {CAMA[1]:.2f}, mesita (M), clóset {CL_F:.2f} × {CL_L:.2f} · patios y corredor = exteriores, no suman al área cerrada"])
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(svg, encoding="utf-8")
    print(f"OK: {args.out}")


if __name__ == "__main__":
    main()
