# Prompt para generar el mapa predeterminado con IA

Copia el siguiente prompt en una herramienta de generación de imágenes y adjunta la máscara `default_map_biome_mask.png` como imagen de referencia o de control. Para generarla desde la raíz del proyecto:

```powershell
uv run python examples\generate_biome_mask.py
```

La máscara se obtiene de los datos reales del mapa, no de la IA. Si la herramienta ofrece control por segmentación o imagen de referencia, úsala; una referencia sin control espacial estricto puede no respetar la distribución. Revisa el resultado superponiendo la cuadrícula en la aplicación: ni la máscara ni el prompt garantizan por sí solos una correspondencia exacta.

---

Actúa como ilustrador de mapas para un RPG de exploración. Genera **una única imagen completa del terreno** para el mapa descrito a continuación. Debe parecer un paisaje continuo, no un mosaico de tiles, pero su geografía debe respetar exactamente la cuadrícula lógica.

## Máscara de biomas adjunta

La imagen adjunta es una máscara de control generada a partir del mapa lógico. Su tamaño es 1000 × 1000 píxeles: cada casilla ocupa exactamente 100 × 100 píxeles. La esquina superior izquierda de la máscara debe corresponder a la esquina superior izquierda de tu imagen y su esquina inferior derecha, a la esquina inferior derecha. No recortes, desplaces, gires, reflejes ni cambies la escala relativa de las regiones.

Cada color sólido representa un bioma, no el color final obligatorio del paisaje:

| Color de la máscara | Bioma |
|---|---|
| `#8BC34A` | `plains`: pradera |
| `#2E7D32` | `forest`: bosque |
| `#4E6E58` | `swamp`: pantano |
| `#D9A441` | `desert`: desierto |
| `#9E9D24` | `hill`: colinas |
| `#8D6E63` | `road`: camino |
| `#78909C` | `ruins`: ruinas |
| `#42A5F5` | `lake`: lago |
| `#757575` | `mountain`: montaña |

Usa la máscara y la matriz siguiente como dos representaciones de la misma disposición. Mantén cada bioma en la posición que indica su color y transforma sus áreas en un paisaje natural, sin reproducir bloques de color plano ni dibujar los límites de las casillas.

## Sistema de coordenadas

- El mapa tiene **10 columnas y 10 filas**, todas del mismo tamaño.
- La esquina superior izquierda es `(x=0, y=0)`. `x` aumenta hacia la derecha e `y` hacia abajo.
- Cada palabra de la matriz describe el bioma de una casilla. Las filas van de arriba abajo y los valores de cada fila, de izquierda a derecha.
- La cuadrícula es una guía de composición **invisible**: no dibujes líneas, números ni nombres de biomas sobre la imagen.

## Mapa exacto

```text
       x=0      1       2       3       4       5       6       7        8         9
y=0    plains   plains  plains  forest  forest  forest  hill    hill     mountain  mountain
y=1    plains   plains  forest  forest  forest  forest  hill    hill     mountain  mountain
y=2    plains   swamp   swamp   forest  forest  ruins   hill    road     road      mountain
y=3    plains   swamp   swamp   forest  ruins   ruins   road    road     lake      lake
y=4    desert   desert  swamp   forest  ruins   road    road    lake     lake      lake
y=5    desert   desert  desert  road    road    road    road    lake     hill      hill
y=6    desert   desert  road    road    plains  plains  road    hill     hill      hill
y=7    desert   road    road    plains  plains  plains  road    hill     mountain  mountain
y=8    road     road    plains  plains  plains  plains  road    hill     mountain  mountain
y=9    road     plains  plains  plains  plains  road    road    hill     mountain  mountain
```

Significado: `plains` = pradera, `forest` = bosque, `swamp` = pantano, `desert` = desierto, `hill` = colinas, `mountain` = montaña, `road` = camino, `ruins` = ruinas y `lake` = lago.

## Restricciones obligatorias

1. **Respeta cada una de las 100 casillas.** No cambies, desplaces, añadas ni elimines biomas. La matriz tiene prioridad sobre cualquier decisión estética.
2. Usa la superficie de cada casilla como referencia espacial fija. El bioma indicado debe ocupar y caracterizar claramente su zona. Suaviza los bordes para crear un paisaje natural, pero sin invadir significativamente las casillas vecinas ni dificultar la identificación de su bioma.
3. Las casillas `lake` y `mountain` son intransitables. Mantén el agua y las montañas en sus posiciones exactas; no dibujes puentes, pasos ni rutas que sugieran atravesarlas.
4. Las demás casillas son transitables. No dibujes precipicios, muros continuos, agua profunda ni otras barreras que aparenten bloquearlas. Los árboles, rocas y ruinas son detalles decorativos, no obstáculos que cierren una casilla.
5. Dibuja caminos solo dentro de las casillas `road`. Conecta visualmente las zonas de camino que comparten borde, sin inventar atajos ni prolongaciones por otros biomas. En las zonas amplias de camino, evita que parezcan franjas cuadradas repetidas.
6. El inicio lógico está en `(0,0)` y el objetivo en `(6,9)`. No los marques ni dibujes jugadores, tesoros, edificios especiales o iconos: el juego los superpondrá después.
7. El lago se encuentra en la zona derecha central; las montañas aparecen en el extremo superior derecho y en el extremo inferior derecho. Conserva también su forma exacta según la matriz, no solo su ubicación aproximada.
8. Las variaciones de vegetación, rocas y relieve deben enriquecer el terreno sin alterar su significado ni sugerir mecánicas que no estén en el mapa.

## Estilo y entrega

- Vista cenital directa, sin perspectiva inclinada ni horizonte.
- Estilo de mapa de fantasía dibujado a mano, con lápiz y colores suaves; coherente, claro y legible incluso a tamaño reducido.
- Praderas verdes, bosque verde oscuro, pantano verde grisáceo, desierto ocre, colinas de tonos tierra, montañas grises, caminos marrones, ruinas de piedra y lago azul.
- Composición cuadrada que cubra todo el lienzo, sin márgenes, marco, leyenda, texto, marcas de agua ni cuadrícula visible.
- Entrega una sola imagen PNG cuadrada, preferiblemente de 1000 × 1000 píxeles. La esquina superior izquierda de la imagen corresponde exactamente a `(0,0)` y la inferior derecha al final de `(9,9)`.
- No incluyas niebla de guerra: el juego la añadirá como una capa separada.

Antes de finalizar, comprueba la matriz fila por fila, en particular las posiciones de lagos, montañas y caminos. Si no puedes respetar la disposición exacta, indícalo en lugar de afirmar que la imagen coincide.
