# Cómo funciona el sistema

Los planos **no se editan a mano**. Los datos viven en una base de datos (o
dentro de un script) y un programa en Python dibuja el SVG a partir de ellos.

> En este computador el comando es **`py`**, no `python`.

## Qué plano sale de dónde

Todos los scripts están en `herramientas/` y los planos en `planos/`.

| Plano | Datos | Se dibuja con |
| --- | --- | --- |
| `plano_cenital_propuesta_01.svg` · casa original | `plano.db` | `py generate_svg.py` |
| `lote22_implantacion.svg` · bloques sobre el lote | `lote.db` | `py generate_lote_svg.py` |
| `lote22_implantacion_interiores.svg` · lote con las zonas de la casa | `lote.db` + `plano.db` | `py generate_implantacion_svg.py` |
| `propuestas_bloque_central.svg` · Central nuevo con el bloque de alcobas (Peine) | listas dentro del script + la opción elegida de habitaciones | `py generate_bloque_central_svg.py` |
| `propuestas_bloque_central_rotaciones.html` · el mismo plano con botones para girar el bloque de alcobas | igual que el anterior | sale junto con el anterior |
| `habitaciones/opciones_habitaciones.svg` · 3 alcobas verticales (2 × 3) y 4 posiciones del baño mixto | listas dentro del script | `py habitaciones/generate_habitaciones_svg.py` |
| `habitaciones/opciones_habitaciones_3x2.svg` · alcobas verticales y horizontales mezcladas | listas dentro del script | `py habitaciones/generate_habitaciones_3x2_svg.py` |

Las alcobas tienen su propia nota: [[Habitaciones y bloque de alcobas]].

## Ciclo para cambiar algo

1. Escribir el cambio en un archivo `.sql` (recetas en `queries_lote.sql` y
   `queries_ejemplo.sql`).
2. Aplicarlo:
   - casa: `py run_sql.py cambio.sql`
   - lote: `py run_sql.py --db lote.db cambio.sql`
3. Regenerar el plano con su script (tabla de arriba).
4. Commit y subir a GitHub.

El boceto del bloque central no usa base de datos: sus zonas, muros,
ventanas y entradas se editan en las listas al inicio de
`generate_bloque_central_svg.py`. Las alcobas ya no están ahí: el plano
toma la opción `ELEGIDA` de `habitaciones/generate_habitaciones_3x2_svg.py`
(ver [[Habitaciones y bloque de alcobas]]).

## Otros archivos

- `plano_nuevo/implantacion_lote22.html` · página interactiva para mover y
  girar los bloques sobre el lote.
- `planos/cuestionario_espacios_internos.md` · donde se decide qué se queda,
  qué cambia y qué se va en cada zona.

## Ramas

| Rama | Qué tiene |
| --- | --- |
| `main` | versión de trabajo: implantación, interiores, Central con el bloque de alcobas y planos de habitaciones |
| `implantacion-lote22` | bloques ya redimensionados sobre el lote (Central 7.80 × 9.75, alas 3 × 4) |
| `casa-modelo-original` | rama donde se trabajaron las habitaciones; hoy igual a `main` |
| `implantacion-interiores` | respaldo (igual a una versión anterior de `main`) |

Para ver en qué rama estás: `git branch --show-current`.
Para volver a la principal: `git switch main`.

## Cuidado

- **No correr `init_db.py` para el lote**: `lote.sql` está desactualizado y se
  perderían las distribuciones guardadas en `lote.db`.
- Para volver a una distribución guardada del lote, usar la receta 9 de
  `queries_lote.sql`.
- Los planos del lote (`lote22_implantacion*.svg` e `implantacion_lote22.html`)
  todavía muestran las **alas viejas** de 3 × 4, no el bloque de alcobas.
- `planos/propuestas_bloque_central.pdf` es una exportación vieja (2 de
  noviembre, con alas) y no está en git.
