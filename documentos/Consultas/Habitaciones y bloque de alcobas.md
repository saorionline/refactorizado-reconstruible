# Habitaciones y bloque de alcobas

Las antiguas **Ala der.** y **Ala izq.** se reemplazaron por un bloque de
alcobas que se diseña aparte, en `herramientas/habitaciones/`, y después se
pone en el plano de la casa. Ver también [[Cómo funciona el sistema]].

> En este computador el comando es **`py`**, no `python`. Los comandos de abajo
> se corren desde la carpeta `herramientas/`.

## Programa

- **3 alcobas**, cada una con cama de 1.40 × 1.80, mesita de noche y clóset de
  0.60 × 1.05.
- **1 baño mixto** que comparten las tres (el baño principal se eliminó).
- Patios y corredores son **exteriores**: no suman al área cerrada.

## Los dos tipos de alcoba

| Tipo | Medidas | Cómo va amoblada |
| --- | --- | --- |
| **V** · vertical | 2.00 × 3.00 | ventana grande en la pared de 2 m; cama centrada con la cabecera contra la ventana, mirando a la puerta; mesita a la derecha; clóset a la izquierda, centrado entre la cama y la puerta |
| **H** · horizontal | 3.00 × 2.00 | ventana en la pared de 3 m; cama con la cabecera contra la pared lateral, centrada; mesita junto a la cabecera; clóset junto a la entrada |

## Planos y scripts

| Plano (`planos/habitaciones/`) | Script (`herramientas/habitaciones/`) | Qué muestra |
| --- | --- | --- |
| `opciones_habitaciones.svg` | `generate_habitaciones_svg.py` | 3 alcobas V iguales y 4 posiciones del baño (al medio, al extremo del Lote 23, al extremo del Central, lavamanos afuera) |
| `opciones_habitaciones_3x2.svg` | `generate_habitaciones_3x2_svg.py` | alcobas V y H mezcladas: A · Escalonada, B · Peine, C · Horizontales en los extremos |

Para regenerarlos:

```bash
py habitaciones/generate_habitaciones_svg.py
py habitaciones/generate_habitaciones_3x2_svg.py
```

### Dónde se cambia cada cosa

- **Medidas de la alcoba y los muebles** (cama, mesita, clóset, ventana,
  puerta): constantes al inicio de `generate_habitaciones_svg.py`. Un cambio
  ahí se repite en todas las alcobas.
- **Opciones mezcladas**: lista `OPCIONES` de `generate_habitaciones_3x2_svg.py`.
  Cada opción se arma con piezas:
  - `pieza(1, "V", x, y)` pone la alcoba 1 vertical en (x, y), en metros;
    `espejo_x=True` cambia de lado la cama y el clóset, `puerta_arriba=True`
    pone la puerta arriba y la ventana abajo.
  - `bano(x, y, ancho, alto, puerta=..., ventana=...)` pone el baño mixto.
  - `exterior(...)` pone un patio, un corredor o el hall.
- Los scripts **revisan solos** que no queden huecos ni espacios encimados, que
  ningún mueble se salga de su alcoba y que haya 3 alcobas y el baño. Si algo
  falla, se detienen con un mensaje.

## En el plano de la casa

`generate_bloque_central_svg.py` toma `ELEGIDA` de
`generate_habitaciones_3x2_svg.py` (hoy la **Opción B · Peine**: dos alcobas
verticales frente a una horizontal + el baño, con hall al medio) y:

- la pone a **2.75 m** del Central, alineada con su borde de abajo;
- la rodea de un **corredor cubierto de 1 m** por los cuatro lados;
- la gira según `ROTACION` (0, 90, 180 o 270, sentido horario).

Para cambiar el bloque de la casa, se cambia `ELEGIDA` (o la Opción B) en el
script de habitaciones y se regenera la casa. La Opción D anterior (tres
horizontales en fila) quedó guardada como `OPCION_D`.

### Girar el bloque

- Abrir `planos/propuestas_bloque_central_rotaciones.html` en el navegador:
  botones 0°, 90°, 180°, 270° y **↻ siguiente** (o la tecla **R**).
- Para dejar un giro fijo en `propuestas_bloque_central.svg`, cambiar
  `ROTACION` en el script o correr:

```bash
py generate_bloque_central_svg.py --rotacion 90
```

El giro es real, no solo de la imagen: puertas, ventanas y la entrada al hall
cambian de lado y los textos siguen derechos.
