"""Cliente de la API de ComfyUI: subir una foto, encargar un flujo y recoger el vídeo.

Cómo habla con ComfyUI (VERIFICADO en docs.comfy.org, 28-nov-2026):
- ``GET /system_stats``: versión y tarjeta gráfica (memoria libre y total).
- ``POST /upload/image``: sube la foto del producto a la carpeta de entrada.
- ``POST /prompt`` con ``{"prompt": <flujo en formato API>, "client_id": ...}``:
  encola el trabajo y devuelve su ``prompt_id``. Si el flujo está mal,
  devuelve ``error`` o ``node_errors``.
- ``GET /history/<prompt_id>``: el estado y las salidas cuando termina.
- ``GET /view?filename=...&subfolder=...&type=...``: descarga un fichero.

Se consulta ``/history`` cada pocos segundos en vez de usar el websocket: es
más sencillo, va contra el propio PC (127.0.0.1) y un vídeo tarda minutos.

El flujo NO se escribe a mano aquí: se exporta desde ComfyUI («Exportar
(API)») y se marcan en él los huecos ``{{IMAGEN}}``, ``{{TEXTO}}`` y
``{{SEMILLA}}`` (ver ``flujos/README.md``). Así no adivinamos nombres de
nodos que cambian con cada versión de ComfyUI.
"""

from __future__ import annotations

import copy
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Callable, Protocol

HUECO = re.compile(r"\{\{([A-Z_]+)\}\}")


class ErrorComfy(RuntimeError):
    """ComfyUI rechazó algo o no respondió como se esperaba."""


class Transporte(Protocol):
    def get(self, ruta: str) -> bytes: ...
    def post(self, ruta: str, cuerpo: bytes, tipo: str) -> bytes: ...


class TransporteHTTP:
    """Habla con ComfyUI por HTTP usando solo la biblioteca estándar."""

    def __init__(self, url_base: str, timeout: float = 60.0) -> None:
        self.url_base = url_base.rstrip("/")
        self.timeout = timeout

    def _pedir(self, peticion: urllib.request.Request) -> bytes:
        try:
            with urllib.request.urlopen(peticion, timeout=self.timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            detalle = e.read().decode("utf-8", "replace")[:2000]
            raise ErrorComfy(f"ComfyUI respondió {e.code}: {detalle}") from e
        except urllib.error.URLError as e:
            raise ErrorComfy(
                f"No se puede conectar con ComfyUI en {self.url_base} ({e.reason}). "
                "¿Está encendido?"
            ) from e

    def get(self, ruta: str) -> bytes:
        return self._pedir(urllib.request.Request(self.url_base + ruta))

    def post(self, ruta: str, cuerpo: bytes, tipo: str) -> bytes:
        peticion = urllib.request.Request(
            self.url_base + ruta, data=cuerpo, headers={"Content-Type": tipo}, method="POST")
        return self._pedir(peticion)


def _json(datos: bytes, que: str) -> Any:
    try:
        return json.loads(datos)
    except json.JSONDecodeError as e:
        raise ErrorComfy(f"{que}: ComfyUI no devolvió JSON ({datos[:200]!r})") from e


def rellenar_flujo(flujo: dict[str, Any], valores: dict[str, Any]) -> dict[str, Any]:
    """Devuelve una copia del flujo con los huecos ``{{CLAVE}}`` rellenos.

    - Un texto que es SOLO el hueco (``"{{SEMILLA}}"``) se sustituye por el
      valor con su tipo (un número sigue siendo número).
    - Un hueco dentro de un texto más largo se sustituye como texto.
    - Si falta un valor para algún hueco, o sobra un valor que ningún hueco
      usa, es un error: así se nota una plantilla que perdió un hueco.
    """
    usados: set[str] = set()
    faltan: set[str] = set()

    def sustituir(nodo: Any) -> Any:
        if isinstance(nodo, dict):
            return {k: sustituir(v) for k, v in nodo.items()}
        if isinstance(nodo, list):
            return [sustituir(v) for v in nodo]
        if isinstance(nodo, str):
            solo = HUECO.fullmatch(nodo)
            if solo:
                clave = solo.group(1)
                if clave not in valores:
                    faltan.add(clave)
                    return nodo
                usados.add(clave)
                return valores[clave]

            def poner(m: re.Match[str]) -> str:
                clave = m.group(1)
                if clave not in valores:
                    faltan.add(clave)
                    return m.group(0)
                usados.add(clave)
                return str(valores[clave])

            return HUECO.sub(poner, nodo)
        return nodo

    nuevo = sustituir(copy.deepcopy(flujo))
    if faltan:
        raise ErrorComfy(f"Faltan valores para los huecos: {', '.join(sorted(faltan))}")
    sobran = set(valores) - usados
    if sobran:
        raise ErrorComfy(
            f"La plantilla no tiene los huecos: {', '.join(sorted(sobran))}. "
            "Revisa el flujo exportado (flujos/README.md)."
        )
    return nuevo


def _multipart(campos: dict[str, str], fichero: tuple[str, str, bytes]) -> tuple[bytes, str]:
    frontera = uuid.uuid4().hex
    partes: list[bytes] = []
    for nombre, valor in campos.items():
        partes.append(
            f'--{frontera}\r\nContent-Disposition: form-data; name="{nombre}"\r\n\r\n{valor}\r\n'
            .encode())
    campo, nombre_fichero, datos = fichero
    partes.append(
        (f'--{frontera}\r\nContent-Disposition: form-data; name="{campo}"; '
         f'filename="{nombre_fichero}"\r\nContent-Type: application/octet-stream\r\n\r\n')
        .encode() + datos + b"\r\n")
    partes.append(f"--{frontera}--\r\n".encode())
    return b"".join(partes), f"multipart/form-data; boundary={frontera}"


class ClienteComfy:
    def __init__(self, transporte: Transporte,
                 dormir: Callable[[float], None] = time.sleep,
                 reloj: Callable[[], float] = time.monotonic) -> None:
        self.t = transporte
        self.dormir = dormir
        self.reloj = reloj
        self.client_id = uuid.uuid4().hex

    def estado(self) -> dict[str, Any]:
        """Versión de ComfyUI y memoria de cada tarjeta gráfica, en GB."""
        datos = _json(self.t.get("/system_stats"), "system_stats")
        sistema = datos.get("system", {})
        tarjetas = [
            {
                "nombre": d.get("name", "?"),
                "vram_total_gb": round(d.get("vram_total", 0) / 1024**3, 1),
                "vram_libre_gb": round(d.get("vram_free", 0) / 1024**3, 1),
            }
            for d in datos.get("devices", [])
        ]
        return {"version": sistema.get("comfyui_version", "?"), "tarjetas": tarjetas}

    def subir_imagen(self, ruta: Path) -> str:
        """Sube la foto a la carpeta de entrada de ComfyUI y devuelve su nombre allí."""
        cuerpo, tipo = _multipart({"overwrite": "true"}, ("image", ruta.name, ruta.read_bytes()))
        datos = _json(self.t.post("/upload/image", cuerpo, tipo), "upload/image")
        nombre = datos.get("name")
        if not nombre:
            raise ErrorComfy(f"ComfyUI no devolvió el nombre de la imagen subida: {datos}")
        sub = datos.get("subfolder") or ""
        return f"{sub}/{nombre}" if sub else nombre

    def encolar(self, flujo: dict[str, Any]) -> str:
        """Encarga el flujo y devuelve su ``prompt_id``."""
        cuerpo = json.dumps({"prompt": flujo, "client_id": self.client_id}).encode()
        datos = _json(self.t.post("/prompt", cuerpo, "application/json"), "prompt")
        if datos.get("error") or datos.get("node_errors"):
            raise ErrorComfy(
                "ComfyUI rechazó el flujo: "
                + json.dumps({"error": datos.get("error"), "node_errors": datos.get("node_errors")},
                             ensure_ascii=False)[:2000])
        pid = datos.get("prompt_id")
        if not pid:
            raise ErrorComfy(f"ComfyUI no devolvió prompt_id: {datos}")
        return pid

    def esperar(self, prompt_id: str, maximo_s: float = 1800, cada_s: float = 5) -> dict[str, Any]:
        """Espera a que el trabajo termine y devuelve su entrada del historial."""
        limite = self.reloj() + maximo_s
        while True:
            datos = _json(self.t.get(f"/history/{urllib.parse.quote(prompt_id)}"), "history")
            entrada = datos.get(prompt_id)
            if entrada:
                estado = entrada.get("status", {})
                if estado.get("status_str") == "error":
                    mensajes = json.dumps(estado.get("messages", []), ensure_ascii=False)[:2000]
                    raise ErrorComfy(f"El trabajo {prompt_id} falló en ComfyUI: {mensajes}")
                if estado.get("completed"):
                    return entrada
            if self.reloj() >= limite:
                raise ErrorComfy(
                    f"El trabajo {prompt_id} no terminó en {maximo_s:.0f} s. Sigue en la cola "
                    "de ComfyUI: míralo en su web antes de volver a lanzarlo.")
            self.dormir(cada_s)

    @staticmethod
    def salidas(entrada: dict[str, Any]) -> list[dict[str, str]]:
        """Ficheros producidos (vídeos, imágenes), sean del nodo que sean."""
        ficheros = []
        for salida in entrada.get("outputs", {}).values():
            for lista in salida.values():
                if isinstance(lista, list):
                    for f in lista:
                        if isinstance(f, dict) and f.get("filename"):
                            ficheros.append({
                                "filename": f["filename"],
                                "subfolder": f.get("subfolder", ""),
                                "type": f.get("type", "output"),
                            })
        return ficheros

    def descargar(self, fichero: dict[str, str], carpeta: Path) -> Path:
        nombre = Path(fichero["filename"]).name  # nunca rutas que salgan de la carpeta
        consulta = urllib.parse.urlencode(fichero)
        carpeta.mkdir(parents=True, exist_ok=True)
        destino = carpeta / nombre
        destino.write_bytes(self.t.get(f"/view?{consulta}"))
        return destino
