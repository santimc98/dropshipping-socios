# DEVLOG

Entradas nuevas arriba.

---

## 2026-11-28 · Primer vídeo largo de la manta de flores 🌻

Cadena completa en local: foto real de la manta → 7 escenas con
Qwen-Image-Edit 2511 (~35 s cada una) → 7 clips de 5 s con Wan 2.2 14B
(~11,5 min cada uno, ~1 h 20 min en total) → montaje de 14 s con los
mejores trozos (`planos/manta_flores.json`). El estampado se mantiene en
todos los planos y en el primer plano sí se colorea. Fallos vistos: la
caja de rotuladores se deforma al final del plano 3 y en el 6 los niños
tienen papeles. Falta: texto del gancho, música con licencia y etiqueta
de IA al publicar.

## 2026-11-28 · Primer clip con Wan 2.2 5B ⏱️

Plantilla `flujos/wan22_5b_imagen_a_video.json` (704×1280, 121 fotogramas
a 24 fps = 5 s, 20 pasos). Primer clip, con la foto de una manta para
colorear del socio: **643 s (10 min 43 s)** en la RTX 5090 Laptop de 24 GB
con Compi parado, incluida la primera carga de los modelos. Hubo que
actualizar el PyTorch de ComfyUI a 2.11 cu128 (el 2.7 cu126 no funciona en
la serie 5000). Calidad: aparece una mano con rotulador sobre la manta,
pero la manta se ve como una lámina pequeña y no llega a colorear; la foto
de entrada con bordes de relleno no ayuda. `fabrica comprobar` ahora mide la
VRAM con nvidia-smi: ComfyUI en WSL no ve lo que ocupa Ollama.
Siguiente: probar Wan 2.2 14B (Apache 2.0) con la misma foto y comparar.

## 2026-11-28 · Cliente de ComfyUI y prueba de réplica 🎬

`uv run fabrica comprobar` (versión y memoria libre de la tarjeta, con
aviso si Compi la ocupa) y `uv run fabrica generar` (sube la foto, rellena
la plantilla, apunta el encargo ANTES de mandarlo, espera y descarga el
vídeo). Las plantillas se exportan desde ComfyUI con tres huecos
(`flujos/README.md`): no adivinamos nombres de nodos. 12 tests con un
ComfyUI de mentira. Propuesta de la prueba a ciegas en
`docs/PRUEBA-REPLICA.md`. Remote Control no sirve aún desde la nube con la
app de Windows: el PC de Santi ejecuta lo que se escribe aquí.

## 2026-11-28 · Nace el repo 🤝

Santi se asocia con dos vendedores de dropshipping para automatizar su
proceso. Repo privado con sus reglas (`CLAUDE.md`). Siguiente: recibir 3-5
vídeos ganadores de los socios y hacer la prueba de réplica a ciegas con
ComfyUI.
