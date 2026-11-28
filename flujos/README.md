# Flujos de ComfyUI (plantillas)

La fábrica no escribe los flujos de ComfyUI a mano: se **exportan desde
ComfyUI** y se marcan en ellos tres huecos que el programa rellena en cada
encargo. Así no adivinamos nombres de nodos, que cambian entre versiones.

| Hueco | Qué pone el programa |
|---|---|
| `{{IMAGEN}}` | el nombre de la foto del producto, ya subida a ComfyUI |
| `{{TEXTO}}` | la descripción de la escena (`--texto`) |
| `{{SEMILLA}}` | un número (`--semilla`, o uno al azar) |

## Cómo crear una plantilla (se hace una vez por modelo)

1. En ComfyUI (navegador, `http://127.0.0.1:8188`), abre la plantilla de
   imagen→vídeo del modelo. Para empezar: **Wan 2.2 5B** (Apache 2.0, uso
   comercial permitido; ver `docs/INVESTIGACION-APIS.md`). En el menú de
   plantillas («Browse Templates» → Video). Si faltan modelos, ComfyUI dice
   cuáles descargar.
2. Pon el vídeo en **vertical**: anchura 704 y altura 1280 en el nodo de
   tamaño (o deja que siga a la foto si la foto ya es vertical).
3. Prueba que genera algo desde la propia web de ComfyUI con una foto
   cualquiera.
4. Exporta en formato API: menú **Workflow → Export (API)**. Si no aparece,
   activa el modo desarrollador en los ajustes de ComfyUI.
5. Abre el `.json` exportado y cambia, a mano:
   - el nombre de la foto en el nodo `LoadImage` → `"{{IMAGEN}}"`;
   - el texto positivo (nodo `CLIPTextEncode` con la descripción) →
     `"{{TEXTO}}"`;
   - la semilla (`seed` o `noise_seed` del muestreador) → `"{{SEMILLA}}"`,
     con comillas.
6. Guárdalo aquí, por ejemplo `flujos/wan22_5b_imagen_a_video.json`.

Comprobación: `uv run fabrica generar --flujo flujos/<tu_flujo>.json
--imagen <foto> --texto "..."`. Si a la plantilla le falta o le sobra un
hueco, el programa lo dice antes de mandar nada.

## Modelos que NO se usan

- **HunyuanVideo**: su licencia excluye la Unión Europea.
