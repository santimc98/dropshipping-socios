# CLAUDE.md — Dropshipping con socios

## Qué es

Santi y dos socios que ya venden por dropshipping (proveedor chino con
productos de todo tipo, tiendas Shopify y cuentas en redes por nicho)
automatizan su proceso con agentes de IA:

1. **Vídeo de producto**: la fábrica hace vídeos para TikTok, Instagram y
   Facebook. ComfyUI (en el PC de Santi, WSL, RTX 5090 Laptop de 24 GB) genera
   los clips y Remotion los monta con textos y precio.
2. **Webs por nicho**: tiendas Shopify generadas por agentes.
3. **Búsqueda de productos**: qué se está haciendo viral y qué anuncia la
   competencia, solo con fuentes oficiales o de pago con permiso.
4. **Publicación**: por las API oficiales de cada red.

Primero todo funciona **en local**; al servidor solo va lo que ya funciona.
Nace del proyecto `santimc98/agentes-en-produccion` (harness de
guardarraíles, filtro de productos y fábrica de anuncios con Remotion), que
se reutiliza pero no se mezcla: este repo es de la sociedad.

Santi es principiante en programación y trabaja con vibecoding. **Explica
siempre lo que haces y por qué, en español, sin asumir conocimientos
avanzados.**

## Reglas que no se saltan

- **Nada de raspar redes sociales.** Ningún agente abre tiktok.com, x.com ni
  sus espejos, ni usa yt-dlp o similares. Productos y competencia, solo de
  fuentes oficiales (biblioteca de anuncios de Meta) o de herramientas de
  pago cuyas condiciones permitan el uso automatizado. Se respeta robots.txt.
  Riesgo si no: cierre de las cuentas de los socios.
- **Inspirarse sí, copiar no.** Replicar los vídeos de los socios, sí (son
  suyos). De la competencia no se copian vídeos, textos, marcas ni música.
- **Todo vídeo con IA va etiquetado como IA** en la plataforma (TikTok,
  Instagram y Facebook lo exigen; AI Act art. 50).
- **Nada se publica ni se gasta sin aprobación humana** hasta que las
  métricas digan otra cosa. Autonomía por defecto: borrador.
- **Anuncios honestos**: sin promesas falsas, cifras inventadas, testimonios
  falsos ni urgencia falsa (la fábrica lo comprueba en código; una persona
  revisa cada vídeo).
- **Datos personales de clientes** (pedidos, emails, direcciones): solo con
  un modelo en la UE con contrato de encargado (Claude en Bedrock/Vertex
  UE), nunca por OpenRouter ni enrutadores globales.
- **Credenciales**: nunca en el repositorio. Todo en `.env` (ver
  `.env.example`). Las cuentas de redes y Shopify son de los socios: tokens
  con el mínimo permiso y revocables.
- Toda acción con efecto externo se anota ANTES de ejecutarse; si el
  registro falla, no se ejecuta.

## Reglas de desarrollo

- Python 3.11+, `uv`, Pydantic para los contratos entre piezas.
- Tests con pytest, sin red ni claves (datos inventados).
- Commits pequeños y en español. Ramas y PRs; nada directo a `main`.
- Medir antes de automatizar: cada pieza se prueba contra lo que ya hacen
  los socios a mano (p. ej., réplica de vídeo juzgada a ciegas).

## Documentación

- `docs/DEVLOG.md`: entrada breve al terminar cada bloque.
- Decisiones: una línea con fecha en la sección de abajo.

## Decisiones

- **28-nov-2026 · Nace la sociedad** (Santi): repo privado aparte;
  fuentes de productos solo oficiales o de pago; primero en local. Antes de
  automatizar con las cuentas de los socios, acuerdo de socios por escrito
  (dueño del código, vendedor ante la ley, reparto).
- **28-nov-2026 · ComfyUI se usa desde el PC de Santi** (plan B): Remote
  Control no deja usar carpetas de su PC desde la nube (app de Windows
  6.28899.6, probado con una carpeta nueva). El código se escribe en la nube
  y una sesión de Claude en su PC lo ejecuta contra ComfyUI
  (`http://127.0.0.1:8188`). ComfyUI comparte la tarjeta con el modelo de
  Compi: generar vídeo lo deja sin memoria. Nadie abre `~/.openclaw` salvo
  la carpeta de modelos de ComfyUI (allí están las credenciales de Compi).

## Estado (28-nov-2026)

- Esperando de los socios: 3-5 vídeos que les funcionaron, con las fotos del
  producto, y su gasto y ventas en anuncios.
- Primera prueba: réplica a ciegas de esos vídeos con ComfyUI
  (`docs/PRUEBA-REPLICA.md`, por firmar). Primer producto: Colormas Blanket
  (de los socios).
- Hecho: `uv run fabrica` (cliente de ComfyUI). Falta la plantilla del flujo
  de Wan 2.2 5B (`flujos/README.md`), que se exporta en el PC de Santi.
