"""``uv run fabrica``: comprobar ComfyUI y generar un clip a partir de una foto.

Ejemplos (en el PC de Santi, con ComfyUI encendido):

    uv run fabrica comprobar
    uv run fabrica generar --flujo flujos/wan22_5b_imagen_a_video.json \\
        --imagen entrada/colormas/foto1.jpg \\
        --texto "a soft fleece blanket being unfolded on a sofa, warm light"

Los resultados van a ``salida/`` (fuera de git), y cada encargo se apunta en
``salida/registro.jsonl`` ANTES de mandarlo: si no se puede apuntar, no se
manda.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from .comfy import ClienteComfy, ErrorComfy, TransporteHTTP, rellenar_flujo

URL_POR_DEFECTO = "http://127.0.0.1:8188"
# Wan 2.2 5B cabe con ~8 GB gracias a la descarga a CPU, pero va mucho más
# rápido con la tarjeta libre. Por debajo de esto avisamos: lo normal es que
# el modelo de Compi esté ocupando la memoria.
VRAM_AVISO_GB = 16


def anotar(registro: Path, datos: dict) -> None:
    registro.parent.mkdir(parents=True, exist_ok=True)
    with registro.open("a", encoding="utf-8") as f:
        f.write(json.dumps(datos, ensure_ascii=False) + "\n")


def _cliente(url: str) -> ClienteComfy:
    return ClienteComfy(TransporteHTTP(url))


def vram_nvidia_smi() -> list[tuple[float, float]] | None:
    """(GB usados, GB totales) por tarjeta según nvidia-smi, o None si no se puede.

    ComfyUI en WSL no ve la memoria que ocupan OTROS programas (p. ej. el
    modelo de Compi en Ollama) y dice que está libre. nvidia-smi sí la ve.
    """
    if not shutil.which("nvidia-smi"):
        return None
    try:
        salida = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=10, check=True).stdout
        tarjetas = []
        for linea in salida.strip().splitlines():
            usados, total = (round(int(x) / 1024, 1) for x in linea.split(","))
            tarjetas.append((usados, total))
        return tarjetas
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def comprobar(args: argparse.Namespace) -> int:
    estado = _cliente(args.url).estado()
    print(f"ComfyUI {estado['version']} responde en {args.url}")
    smi = vram_nvidia_smi() or []
    for i, t in enumerate(estado["tarjetas"]):
        if i < len(smi):
            usados, total = smi[i]
            t["vram_libre_gb"] = round(total - usados, 1)
            fuente = "según nvidia-smi"
        else:
            fuente = "según ComfyUI; puede no contar otros programas"
        print(f"- {t['nombre']}: {t['vram_libre_gb']} GB libres de {t['vram_total_gb']} GB "
              f"({fuente})")
        if t["vram_libre_gb"] < VRAM_AVISO_GB:
            print(f"  AVISO: menos de {VRAM_AVISO_GB} GB libres. ¿Está Compi usando la "
                  "tarjeta? El vídeo irá muy lento o fallará por falta de memoria.")
    return 0


def generar(args: argparse.Namespace) -> int:
    imagen = Path(args.imagen)
    if not imagen.is_file():
        print(f"No existe la imagen {imagen}", file=sys.stderr)
        return 2
    flujo = json.loads(Path(args.flujo).read_text(encoding="utf-8"))
    semilla = args.semilla if args.semilla is not None else random.randint(0, 2**31 - 1)
    salida = Path(args.salida)
    cliente = _cliente(args.url)

    nombre_en_comfy = cliente.subir_imagen(imagen)
    listo = rellenar_flujo(flujo, {"IMAGEN": nombre_en_comfy, "TEXTO": args.texto,
                                   "SEMILLA": semilla})
    ahora = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    encargo = {"fecha": ahora, "flujo": args.flujo, "imagen": str(imagen),
               "texto": args.texto, "semilla": semilla, "estado": "encargado"}
    anotar(salida / "registro.jsonl", encargo)  # si falla, no se manda nada

    pid = cliente.encolar(listo)
    print(f"Encargado a ComfyUI (trabajo {pid}). Esperando; un clip puede tardar minutos…")
    entrada = cliente.esperar(pid, maximo_s=args.esperar_max)
    carpeta = salida / f"{ahora}-{pid[:8]}"
    rutas = [cliente.descargar(f, carpeta) for f in cliente.salidas(entrada)]
    (carpeta / "encargo.json").write_text(
        json.dumps({**encargo, "prompt_id": pid, "estado": "hecho",
                    "ficheros": [p.name for p in rutas]}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    anotar(salida / "registro.jsonl", {**encargo, "prompt_id": pid, "estado": "hecho",
                                         "ficheros": [str(p) for p in rutas]})
    if not rutas:
        print("ComfyUI terminó pero no devolvió ficheros: ¿el flujo tiene un nodo que guarde "
              "el vídeo?", file=sys.stderr)
        return 1
    for p in rutas:
        print(f"Listo: {p}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="fabrica", description="Fábrica de vídeo con ComfyUI")
    p.add_argument("--url", default=os.environ.get("COMFYUI_URL", URL_POR_DEFECTO),
                   help=f"dirección de ComfyUI (por defecto {URL_POR_DEFECTO})")
    sub = p.add_subparsers(dest="orden", required=True)
    sub.add_parser("comprobar", help="¿responde ComfyUI y cuánta memoria hay libre?")
    g = sub.add_parser("generar", help="genera un clip a partir de una foto")
    g.add_argument("--flujo", required=True, help="plantilla exportada (flujos/*.json)")
    g.add_argument("--imagen", required=True, help="foto del producto")
    g.add_argument("--texto", required=True, help="descripción de la escena (en inglés)")
    g.add_argument("--semilla", type=int, help="para repetir un resultado")
    g.add_argument("--salida", default="salida", help="carpeta de resultados (fuera de git)")
    g.add_argument("--esperar-max", type=float, default=1800, help="segundos como mucho")
    args = p.parse_args(argv)
    try:
        return comprobar(args) if args.orden == "comprobar" else generar(args)
    except ErrorComfy as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
