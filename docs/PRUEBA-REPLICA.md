# Prueba de réplica a ciegas (propuesta — la firman Santi y los socios)

**Pregunta:** ¿puede la fábrica (ComfyUI + montaje) hacer vídeos de producto
tan buenos como los que los socios ya publican con Higgsfield y a mano?

Las reglas se fijan ANTES de ver ningún resultado. Cambiarlas después de ver
los vídeos sería mover la portería.

## Material

- 3-5 vídeos de los socios que funcionaron, en fichero original (no enlaces),
  con las fotos del producto que dio el proveedor y sus resultados
  (visualizaciones y, si hay, ventas). Primer producto: Colormas Blanket.
- Los vídeos y fotos van a `entrada/` (fuera de git), nunca al repositorio.

## Cómo se hace

1. De cada vídeo original se apunta su guion: planos, duración de cada uno,
   texto en pantalla, gancho de los primeros 3 segundos y música.
2. La fábrica hace una réplica con ese guion, partiendo solo de las fotos del
   producto. Cada clip lo genera ComfyUI; el montaje (textos, precio, orden)
   lo hace Remotion.
3. Se apunta el coste: minutos de tarjeta gráfica y, si se usa algún
   servicio de pago, su precio.
4. Alguien que no sea quien montó los vídeos los mezcla y los numera. Cada
   socio ve los pares sin saber cuál es cuál y responde:
   - ¿Cuál es el original?
   - De 1 a 5, ¿publicarías la réplica tal cual?

## Qué cuenta como que funciona (propuesta)

- **Pasa** si, en al menos la mitad de los vídeos, los socios publicarían la
  réplica (nota media ≥ 4) o no aciertan cuál es el original más de lo que
  acertarían a cara o cruz.
- **Pasa con trabajo** si la nota media está entre 3 y 4: se apunta qué
  falla (movimiento del producto, deformaciones, texto, ritmo) y se repite
  una vez.
- **No pasa** si la nota media es < 3: la fábrica local no sustituye todavía
  a Higgsfield. Se compara entonces el coste de usar la API de Higgsfield
  dentro de la misma automatización.

Lo que decide es si los socios lo publicarían. Las visualizaciones reales
vienen después, publicando con su aprobación.
