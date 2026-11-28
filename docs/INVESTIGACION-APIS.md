# Publicar, buscar productos, generar vídeo y tiendas: qué permite cada plataforma

Investigación de mesa del 28-nov-2026. Fuentes primarias (documentación
oficial) siempre que se pudo. Se respetó robots.txt: `www.tiktok.com` prohíbe
a los agentes de Claude y `library.tiktok.com` prohíbe `/ads` y `/api`, así
que no se abrieron; sí `developers.tiktok.com` (sin robots.txt) y
`ads.tiktok.com` (lo permite).

Marcas: **VERIFICADO** = leído en la fuente oficial · **SECUNDARIO** = fuente
no oficial · **SIN VERIFICAR**.

## Lo que cambia nuestro plan

1. **TikTok no deja automatizar la publicación en la cuenta propia.** Su
   auditoría excluye expresamente «una utilidad para subir contenido a las
   cuentas que gestionas tú o tu equipo», y sin auditoría todo sale privado.
   La vía que sí encaja es **Upload**: el vídeo llega a la bandeja de TikTok
   y una persona lo publica desde la app (encaja con la aprobación humana).
2. **Instagram y Facebook sí**, con cuentas propias y acceso Standard (sin
   revisión de la app), y los dos tienen un campo para marcar el vídeo como IA.
3. **Para espiar a la competencia hay vías oficiales**: la biblioteca de
   anuncios de Meta (UE) y la Commercial Content API de TikTok (UE, con la URL
   del vídeo y el alcance). FastMoss tiene API oficial de pago por llamada.
4. **Vídeo en local**: Wan 2.2 5B (Apache 2.0, cabe en 24 GB, ~9 min por clip
   de 5 s a 720p) y LTX-2.x (gratis por debajo de 10 M$ de ingresos; obliga a
   avisar de que es IA, que ya hacemos). **HunyuanVideo no se puede usar en
   España**: su licencia excluye la UE.
5. **Shopify**: tiendas de desarrollo gratis para probar (no se convierten en
   tiendas reales); cada tienda real paga su plan, así que una tienda por
   nicho multiplica el coste. Editar temas por API exige una excepción de
   Shopify.
6. **Higgsfield tiene API de pago por segundo**: un clip de 5 s sale por
   ~0,13-0,63 $ según el modelo. Sirve de referencia de calidad y de coste
   frente a ComfyUI.

## 1. Publicar vídeos por API oficial

### TikTok (Content Posting API)

- Permiso `video.publish` aprobado y autorizado por el usuario. Dos vías:
  Direct Post (publica) y Upload (`video.upload`, deja el vídeo en la bandeja
  y el usuario «must click on inbox notifications to continue the editing
  flow in TikTok and complete the post»). VERIFICADO:
  https://developers.tiktok.com/doc/content-posting-api-get-started y
  https://developers.tiktok.com/doc/content-posting-api-get-started-upload-content
- Sin auditoría: «All content posted by unaudited clients will be restricted
  to private viewing mode»; solo `SELF_ONLY` y con la cuenta en privado; 5
  usuarios en 24 h como máximo. VERIFICADO:
  https://developers.tiktok.com/doc/content-posting-api-reference-direct-post y
  https://developers.tiktok.com/doc/content-sharing-guidelines
- No son usos previstos de la auditoría: «A utility tool to help upload
  contents to the account(s) you or your team manages» ni «An app that copies
  arbitrary contents from other platforms». VERIFICADO (content-sharing-guidelines).
- La pantalla de publicar exige vista previa, consentimiento expreso,
  privacidad elegida a mano sin valor por defecto, comentarios/dúos/stitch
  desmarcados e interruptor de contenido comercial. VERIFICADO (misma URL).
- Límites: 6 peticiones/minuto por token; ~15 publicaciones al día por
  cuenta entre todas las apps. VERIFICADO.
- Etiqueta de IA: campo `is_aigc`. VERIFICADO. Si la política de TikTok lo
  hace obligatorio: SIN VERIFICAR (está en tiktok.com, vetado por su robots).
  Nosotros lo marcamos siempre (regla del repo).

### Instagram

- Cuenta profesional; con Instagram Login no hace falta página de Facebook.
  Permisos `instagram_business_basic` + `instagram_business_content_publish`.
  VERIFICADO: https://developers.facebook.com/docs/instagram-platform/overview y
  https://developers.facebook.com/docs/instagram-platform/content-publishing
- Acceso Standard basta para cuentas propias; Advanced (App Review y
  verificación de empresa) solo para servir a cuentas ajenas. VERIFICADO.
- Reel: contenedor `media_type=REELS` con `video_url` (el vídeo tiene que
  estar en un servidor público al publicar) y luego `/media_publish`.
  Etiqueta de IA: `is_ai_generated=true`. VERIFICADO.
- Límite diario: la página dice 100 en un sitio y 50 en otro; el real se
  consulta en `GET /<IG_ID>/content_publishing_limit`. VERIFICADO.

### Facebook (Reels en páginas)

- `/{page-id}/video_reels` en tres fases (start, subida a
  `rupload.facebook.com`, finish con PUBLISHED, DRAFT o SCHEDULED). Permisos
  `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`. 9:16,
  1080×1920 recomendado, 3-90 s, 24-60 fps. 30 publicaciones por página en
  24 h. Etiqueta `is_ai_generated`. VERIFICADO:
  https://developers.facebook.com/docs/video-api/guides/reels-publishing
- Que con páginas propias no haga falta App Review: SIN VERIFICAR (se deduce
  de https://developers.facebook.com/docs/graph-api/overview/access-levels).

## 2. Fuentes legales de productos y anuncios

### Biblioteca de anuncios de Meta (Ad Library API)

- Con `ad_type=ALL` devuelve anuncios de todos los temas servidos en la UE.
  VERIFICADO: https://developers.facebook.com/docs/graph-api/reference/ads_archive/
  y https://transparency.meta.com/en-us/researchtools/ad-library-tools
- Campos: textos, títulos y llamada a la acción; fechas de inicio y fin;
  `ad_snapshot_url`; plataformas; página; idiomas. Solo en la UE: alcance
  total y por edad, país y sexo, y segmentación. **Sin gasto ni impresiones**
  en anuncios comerciales, y sin URL directa del vídeo. VERIFICADO:
  https://developers.facebook.com/docs/graph-api/reference/archived-ad/
- Señal útil: un anuncio que lleva semanas activo y con mucho alcance es
  probablemente rentable (esto es una inferencia nuestra, no un dato de Meta).
- Acceso: confirmar identidad y país con documento oficial, cuenta de
  desarrollador y app. SECUNDARIO:
  https://www.lilachbullock.com/meta-ad-library-api/ (la página oficial dio 403).

### TikTok (Commercial Content API y Creative Center)

- Commercial Content API: oficial, abierta «to the public and researchers»
  con cuenta de desarrollador y formulario (~2 días hábiles). Solo anuncios
  de la UE, disponibles un año. Campos: fechas, URL de los vídeos, imágenes,
  usuarios alcanzados, anunciante. 10 resultados por llamada. VERIFICADO:
  https://developers.tiktok.com/products/commercial-content-api y
  https://developers.tiktok.com/doc/commercial-content-api-query-ads
  Que sus condiciones permitan uso comercial: SIN VERIFICAR.
- Creative Center (Top Ads, Top Products): web sin login, sin API oficial
  encontrada; lo que circula son scrapers de terceros, que no usamos.
  VERIFICADO: https://ads.tiktok.com/help/article/how-to-use-top-products

### Herramientas de pago

| Herramienta | API | Precio | Estado |
|---|---|---|---|
| FastMoss | Oficial, desde 0,01 $/llamada, Bearer; productos top, creadores, tiendas, vídeos | por uso | VERIFICADO en su web (https://developers.fastmoss.com/api/overview.html); regiones y términos SIN VERIFICAR |
| Minea | No consta | 49 / 99 / 199 $/mes | precios VERIFICADOS en su web (https://www.minea.com/pricing); API y términos SIN VERIFICAR |
| Kalodata | Solo Enterprise, a medida | 59-130 $/mes | SECUNDARIO (https://creatify.ai/es/blog/kalodata-pricing-plans-and-what-you-ll-actually-pay-in-2026) |
| PiPiADS | Solo Enterprise (~900 $) | 49 / 99 $/mes | SECUNDARIO (https://affninja.com/pipiads-pricing/) |

Si los socios ya pagan alguna, primero se leen sus términos de uso.

## 3. ComfyUI con 24 GB de VRAM

- API: `POST /prompt` con el flujo en formato API; progreso por websocket
  `ws://HOST/ws?clientId=<uuid>` (termina con `executing` y `node=None`);
  resultados en `/history/{prompt_id}` y `/view`; fotos con `/upload/image`.
  VERIFICADO: https://docs.comfy.org/development/comfyui-server/comms_routes y
  https://github.com/comfyanonymous/ComfyUI/blob/master/script_examples/websockets_api_example.py

| Modelo | Imagen→vídeo | Licencia | 24 GB | Notas |
|---|---|---|---|---|
| Wan 2.2 TI2V-5B | Sí, 720p 24 fps, vertical 704×1280 | Apache 2.0, comercial | Sí | «5-second 720P video in under 9 minutes» en GPU de consumo. VERIFICADO: https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B y https://docs.comfy.org/tutorials/video/wan/wan2_2 |
| Wan 2.2 I2V-A14B | Sí, 480p/720p | Apache 2.0 | Oficial: 80 GB; en 24 GB con fp8/GGUF SIN VERIFICAR | https://huggingface.co/Wan-AI/Wan2.2-I2V-A14B |
| LTX-2.x (Lightricks) | Sí, con audio, 9:16 | Community License: gratis bajo 10 M$/año; obliga a avisar de que es IA y a no quitar marcas | 16 GB recomendados (NVIDIA) | VERIFICADO: https://github.com/Lightricks/LTX-2/blob/main/LICENSE-2_x y https://www.nvidia.com/en-gb/geforce/news/rtx-ai-video-generation-guide ; tiempos SIN VERIFICAR |
| HunyuanVideo 1.5 | Sí | **Excluye la UE** | Sí | **No se usa.** VERIFICADO: https://huggingface.co/tencent/HunyuanVideo-1.5/blob/main/LICENSE |

Las versiones de Wan posteriores a la 2.2 (2.6, 3.0) solo aparecen en
plataformas de pago como Higgsfield; sus pesos no están publicados. SIN
VERIFICAR que no los haya en otro sitio.

## 4. Shopify

- Tiendas de desarrollo gratis (Dev Dashboard o `shopify store create dev`),
  hasta 250, con contraseña, solo pedidos de prueba, **no se convierten en
  tiendas reales**. VERIFICADO:
  https://shopify.dev/docs/apps/build/dev-dashboard/development-stores
- Admin API GraphQL: `productSet` (productos), `pageCreate` (páginas).
  `themeCreate` y `themeFilesUpsert` exigen `write_themes` **y una excepción
  de Shopify**. VERIFICADO:
  https://shopify.dev/docs/api/admin-graphql/latest/mutations/themeFilesUpsert
  Si `shopify theme push` (CLI) lo evita: SIN VERIFICAR.
- Tiendas reales: se crean a mano; no se encontró API. SIN VERIFICAR.
- Precios (la web dio dólares): Basic 39 $/mes (29 $ anual), Grow 105/79 $,
  Advanced 399/299 $; tiendas extra gratis solo en Plus. VERIFICADO:
  https://www.shopify.com/es-es/precios?country=es&lang=es
  → Una tienda por nicho = un plan por tienda; una tienda con colecciones =
  un plan.

## 5. Higgsfield

- Plataforma de pago con más de 50 modelos de vídeo e imagen. La API va
  aparte de los planes: prepago (mínimo 5 $), por segundo, los fallos no se
  cobran, y lo generado es tuyo. VERIFICADO en su web:
  https://higgsfield.ai/creator-hub/help-center/integrations/what-is-the-higgsfield-api
- Precios por segundo (con promoción activa) en https://higgsfield.ai/higgsfield-api:
  Wan 3.0 0,0375 $; Kling 2.5 0,0315 $; Kling 3.0 0,0714 $; Seedance 2.0
  0,0804 $; MiniMax H3 Lite 0,025 $. Un clip de 5 s: ~0,13-0,63 $.
- Planes: Starter 19 $/mes, Plus 59 $, Ultra 129 $ (créditos que caducan).
  VERIFICADO: https://higgsfield.ai/pricing.md

## Lo que no se pudo verificar

1. Si TikTok aprobaría la auditoría para publicar en la cuenta propia, y los
   límites de la vía Upload sin auditoría.
2. Si la política de TikTok obliga a etiquetar el contenido de IA.
3. El límite real de Instagram (50 o 100).
4. Que los Reels en páginas propias de Facebook no necesiten App Review.
5. Los requisitos oficiales de la Ad Library API de Meta y el uso comercial
   de la Commercial Content API de TikTok.
6. Que no haya API oficial del Creative Center de TikTok.
7. Términos, exportación y precios oficiales de Kalodata, Minea y PiPiADS, y
   las regiones de FastMoss.
8. Wan 2.2 14B y LTX-2.5 en 24 GB y sus tiempos reales en una 3090/4090.
9. Pesos abiertos de Wan posteriores a la 2.2.
10. Precios de Shopify en euros, que no haya API para crear tiendas reales y
    si `shopify theme push` evita la excepción de temas.
11. Cuántos créditos de Higgsfield cuesta cada vídeo en los planes.
