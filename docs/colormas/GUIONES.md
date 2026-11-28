# Colormas Blanket: guiones de los 4 vídeos de los socios

Analizados el 28-nov-2026 a partir de los ficheros que pasaron los socios
(vídeos propios de la cuenta de Colormas; los ficheros NO van a git). Los
cortes salen de detectar cambios de escena con ffmpeg; las descripciones,
de mirar los fotogramas.

## Lo que tienen en común (la fórmula)

- **Formato**: vertical 720×1280, 30 fps, 12-13 s.
- **Estructura**: un **gancho de 4-5 s** (una escena con historia) y después
  **6-7 planos rápidos de ~1-1,5 s** que enseñan el producto en uso.
- **Un solo texto** arriba en el centro durante todo el vídeo, blanco con
  emojis (🎄🖍️🤭). El texto es el gancho; no hay más rótulos ni precio.
- **Planos que se repiten** entre vídeos: la manta extendida en la cama, la
  caja de rotuladores, la mano cogiendo un rotulador, primer plano coloreando,
  una persona coloreando en el sofá, familia o pareja coloreando. Los vídeos
  3 y 4 comparten varios planos: los socios ya reutilizan clips.
- **Ambiente**: Navidad en casa (árbol, chimenea, luces, pijamas a juego).
- **Audio**: lleva pista de audio (música, por confirmar si es de la
  biblioteca de TikTok; para anuncios hace falta música con licencia
  comercial).

## Vídeo 1 · «POV: you finally found the perfect Christmas gift 🤭🎄🖍️» (12,7 s)

| Segundos | Plano |
|---|---|
| 0-4,1 | Gancho: dos mujeres en un gran almacén navideño, con cara de sorpresa (se les cae la bebida) |
| 4,1-6,0 | Carro de la compra delante de un expositor lleno de cajas verdes de Colormas |
| 6,0-7,0 | La manta (diseño pueblo) extendida en una cama, dormitorio con luces |
| 7,0-8,2 | Manos abriendo los rotuladores sobre la manta; primer plano coloreando |
| 8,2-9,7 | Tres niños en pijama de rayas tapados con la manta en el sofá |
| 9,7-11,2 | Padre y niña pequeña coloreando en el suelo junto a la chimenea |
| 11,2-12,7 | Dos niños coloreando en la cama de noche con linterna |

## Vídeo 2 · «Do NOT let a Christmas lover see this… 🤭🎄🖍️» (13,2 s)

| Segundos | Plano |
|---|---|
| 0-5,0 | Gancho: mujer en pijama navideño quita una sábana de una mesa y descubre las cajas de regalo; niños mirando desde el sofá |
| 5,0-6,3 | La manta extendida en una cama |
| 6,3-7,2 | Caja de rotuladores abierta, mano |
| 7,2-8,4 | Mano sacando un rotulador |
| 8,4-9,7 | Mujer coloreando el árbol de la manta en el sofá |
| 9,7-11,2 | Madre y dos niños coloreando en el sofá |
| 11,2-13,2 | Dos niños en la cama con la manta ya coloreada |

## Vídeo 3 · «I regret buying this for her… 🤭🎄🖍️» (12,0 s)

| Segundos | Plano |
|---|---|
| 0-1,8 | Gancho (punto de vista de ella): piernas con pijama de cuadros en el sofá; él entra con la manta doblada y los rotuladores |
| 1,8-4,1 | Él le deja la manta y los rotuladores en el regazo |
| 4,1-5,7 | La manta (diseño clásico) desplegándose sobre una cama |
| 5,7-6,6 | Manos sacando un rotulador de la caja |
| 6,6-7,7 | Primer plano coloreando |
| 7,7-9,9 | Ella coloreando en el sofá, manta a medio colorear |
| 9,9-12,0 | Pareja en pijama navideño coloreando juntos |

## Vídeo 4 · «I regret buying this for her… 🤭🎄🖍️» (12,3 s)

| Segundos | Plano |
|---|---|
| 0-5,0 | Gancho (punto de vista de ella, pijama rojo): él trae la manta doblada y los rotuladores y se los deja encima |
| 5,0-6,0 | La manta desplegándose sobre una cama |
| 6,0-6,9 | Caja de rotuladores |
| 6,9-7,9 | Mano sacando un rotulador |
| 7,9-9,2 | Primer plano coloreando un Papá Noel |
| 9,2-10,5 | Mujer de jersey rojo coloreando en el sofá, con palomitas |
| 10,5-12,3 | Mujer coloreando junto a una ventana nevada, con un té |

**Ojo:** en el gancho del vídeo 4 la manta doblada es beige con muñecos de
nieve, un diseño que no está en la tienda; luego es la negra clásica. En las
réplicas el producto tiene que ser siempre el que se vende (se parte de las
fotos reales del producto).

## Cómo lo replica la fábrica

En vez de 4 vídeos sueltos, una **biblioteca de planos** del producto que se
combinan:

1. **Planos de producto** (1-2 s, se generan una vez por diseño): manta
   extendida en la cama, caja de rotuladores, mano sacando un rotulador,
   primer plano coloreando, manta terminada.
2. **Planos de uso** (1,5-2 s): persona en el sofá, pareja, familia, niños
   en la cama, junto a la ventana.
3. **Ganchos** (4-5 s): sorpresa en la tienda, destapar el regalo, «él me lo
   trae» en punto de vista. Son los más difíciles de generar: personas
   moviéndose con el producto en las manos.

Con unos 12-15 planos por diseño, el montaje (Remotion) saca muchas
versiones: cada gancho × 3 diseños × inglés y español × 9:16 / 4:5 / 1:1 ×
8, 13 y 20 s. Lo que cuesta tarjeta gráfica son los planos; las versiones
casi no cuestan.

Mercados: Estados Unidos (inglés) e Hispanoamérica (español).
