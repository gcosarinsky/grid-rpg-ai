# Prompt para generar elementos gráficos del mapa

Copia el siguiente prompt en una herramienta de generación de imágenes. Si la herramienta acepta imágenes de referencia, puedes adjuntar algunas de las ilustraciones existentes del proyecto para orientar el estilo.

---

Actúa como ilustrador de recursos para un RPG de exploración. Necesito una colección de elementos gráficos que se colocarán mediante un algoritmo sobre un mapa continuo visto desde arriba.

## Contexto

El mapa del juego usa internamente una cuadrícula con biomas, pero no quiero que se vea como un mosaico de casillas repetidas. El programa dibujará el terreno y distribuirá tus elementos de forma procedural, con variaciones de posición, escala y orientación. El resultado debe parecer un paisaje continuo y legible.

Los biomas del juego son pradera, bosque, pantano, desierto, colinas, camino, ruinas, lago y montaña. Las reglas del juego deciden qué casillas son transitables: las ilustraciones son decorativas y no deben inventar caminos, barreras u objetivos.

## Dirección artística

- Vista cenital, con la misma orientación en toda la colección.
- Estilo de mapa de fantasía dibujado a mano, con lápiz y colores suaves, inspirado en un cuaderno de explorador. Evita el fotorrealismo y el pixel art.
- Paleta natural y coherente: verdes para vegetación, ocres para desierto y caminos, grises y marrones para roca y ruinas, y azules o verdes apagados para agua.
- Formas claras y reconocibles a tamaño reducido; detalles moderados para que el jugador y los marcadores sigan destacando.
- Iluminación y sombras coherentes. Si incluyes sombras, que sean suaves, formen parte del propio elemento y no sobresalgan del lienzo.
- Variantes visuales distintas pero de la misma familia: no quiero copias idénticas con cambios mínimos de color.

## Elementos solicitados

Genera cada elemento de esta lista como un recurso independiente. Los nombres indican cómo identificar los archivos, no son texto que deba aparecer en las imágenes.

| Bioma | Elementos |
|---|---|
| Pradera | `grass_01`, `grass_02`, `bush_01` |
| Bosque | `tree_01`, `tree_02`, `tree_03`, `stump_01` |
| Pantano | `reeds_01`, `swamp_bush_01`, `dead_tree_01` |
| Desierto | `cactus_01`, `dry_shrub_01`, `desert_rock_01` |
| Colinas y montaña | `rock_01`, `rock_02`, `rock_cluster_01`, `mountain_peak_01` |
| Camino | `road_stone_01`, `road_stone_02` |
| Ruinas | `ruin_wall_01`, `ruin_column_01`, `ruin_rubble_01` |
| Lago | `water_reeds_01`, `water_rock_01` |

Cada recurso debe contener un solo objeto o agrupación pequeña aislada. Por ejemplo, `rock_cluster_01` puede contener varias piedras próximas, pero no un paisaje entero.

## Formato y preparación

- Entrega un PNG por elemento, con fondo realmente transparente y canal alfa; no uses un patrón de tablero como fondo.
- Usa un lienzo de 256 × 256 píxeles por archivo, dejando margen alrededor del elemento para que no quede cortado. Conserva proporciones coherentes entre objetos; el programa podrá ajustar su tamaño al colocarlos.
- Sin suelo, cielo, horizonte, cuadrícula, marco, texto, marcas de agua ni decoración fuera del objeto.
- Usa bordes limpios y transparencia suave, sin halos blancos ni fragmentos de fondo.
- Evita que una imagen dependa de una casilla vecina: el programa debe poder moverla o rotarla de forma independiente.
- No dibujes jugadores, objetivos, caminos completos, extensiones de agua, edificios completos ni escenas de mapa.

Si no puedes entregar archivos independientes con transparencia real, indícalo expresamente y genera los elementos por separado sobre un fondo uniforme que facilite su recorte. No afirmes que el fondo es transparente si no lo es.

## Resultado esperado

Una biblioteca de recursos consistentes entre sí y adecuados para componer automáticamente diferentes paisajes a partir de los biomas del juego. Prioriza la coherencia visual, la separación limpia de cada elemento y la reutilización frente a la complejidad de cada ilustración.
