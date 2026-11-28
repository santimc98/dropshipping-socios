"""Pruebas del cliente de ComfyUI con un ComfyUI de mentira (sin red ni GPU)."""

import json
from pathlib import Path

import pytest

from fabrica import cli
from fabrica.comfy import ClienteComfy, ErrorComfy, rellenar_flujo

FLUJO = {
    "6": {"class_type": "CLIPTextEncode", "inputs": {"text": "{{TEXTO}}, product shot"}},
    "52": {"class_type": "LoadImage", "inputs": {"image": "{{IMAGEN}}"}},
    "3": {"class_type": "KSampler", "inputs": {"seed": "{{SEMILLA}}", "steps": 20}},
}


class ComfyFalso:
    """Hace de ComfyUI: apunta las peticiones y responde como lo haría él."""

    def __init__(self, vueltas_hasta_terminar=2, error_flujo=None, falla=False):
        self.peticiones = []
        self.vueltas = vueltas_hasta_terminar
        self.error_flujo = error_flujo
        self.falla = falla
        self.encolado = None

    def get(self, ruta):
        self.peticiones.append(("GET", ruta))
        if ruta == "/system_stats":
            return json.dumps({"system": {"comfyui_version": "0.34.0"}, "devices": [
                {"name": "cuda:0 NVIDIA GeForce RTX 5090", "vram_total": 32 * 1024**3,
                 "vram_free": 10 * 1024**3}]}).encode()
        if ruta.startswith("/history/"):
            self.vueltas -= 1
            if self.vueltas > 0:
                return b"{}"
            estado = ({"status_str": "error", "completed": False, "messages": [["x", "OOM"]]}
                      if self.falla else {"status_str": "success", "completed": True})
            return json.dumps({"abc123": {"status": estado, "outputs": {
                "58": {"images": [{"filename": "clip_00001.mp4", "subfolder": "video",
                                   "type": "output"}], "animated": [True]}}}}).encode()
        if ruta.startswith("/view?"):
            return b"VIDEO"
        raise AssertionError(ruta)

    def post(self, ruta, cuerpo, tipo):
        self.peticiones.append(("POST", ruta))
        if ruta == "/upload/image":
            assert tipo.startswith("multipart/form-data")
            assert b'name="image"; filename="foto.jpg"' in cuerpo
            return json.dumps({"name": "foto.jpg", "subfolder": "", "type": "input"}).encode()
        if ruta == "/prompt":
            self.encolado = json.loads(cuerpo)["prompt"]
            if self.error_flujo:
                return json.dumps({"error": self.error_flujo, "node_errors": {"3": "mal"}}).encode()
            return json.dumps({"prompt_id": "abc123", "number": 0, "node_errors": {}}).encode()
        raise AssertionError(ruta)


def cliente(falso):
    return ClienteComfy(falso, dormir=lambda s: None)


# ── Rellenar la plantilla ─────────────────────────────────────────────────

def test_rellena_huecos_y_conserva_el_tipo_del_numero():
    listo = rellenar_flujo(FLUJO, {"TEXTO": "a blanket", "IMAGEN": "foto.jpg", "SEMILLA": 42})
    assert listo["6"]["inputs"]["text"] == "a blanket, product shot"
    assert listo["52"]["inputs"]["image"] == "foto.jpg"
    assert listo["3"]["inputs"]["seed"] == 42  # número, no "42"
    assert FLUJO["3"]["inputs"]["seed"] == "{{SEMILLA}}"  # la plantilla no se toca


def test_falta_un_valor_es_error():
    with pytest.raises(ErrorComfy, match="SEMILLA"):
        rellenar_flujo(FLUJO, {"TEXTO": "x", "IMAGEN": "y"})


def test_valor_que_no_usa_ningun_hueco_es_error():
    sin_semilla = {k: v for k, v in FLUJO.items() if k != "3"}
    with pytest.raises(ErrorComfy, match="no tiene los huecos: SEMILLA"):
        rellenar_flujo(sin_semilla, {"TEXTO": "x", "IMAGEN": "y", "SEMILLA": 1})


# ── Hablar con ComfyUI ────────────────────────────────────────────────────

def test_estado_da_la_memoria_en_gb():
    e = cliente(ComfyFalso()).estado()
    assert e["version"] == "0.34.0"
    assert e["tarjetas"][0]["vram_total_gb"] == 32.0
    assert e["tarjetas"][0]["vram_libre_gb"] == 10.0


def test_flujo_rechazado_lo_dice():
    with pytest.raises(ErrorComfy, match="rechazó el flujo"):
        cliente(ComfyFalso(error_flujo={"type": "prompt_outputs_failed_validation"})).encolar({})


def test_espera_hasta_que_termina_y_encuentra_el_video():
    c = cliente(ComfyFalso(vueltas_hasta_terminar=3))
    entrada = c.esperar("abc123")
    assert c.salidas(entrada) == [
        {"filename": "clip_00001.mp4", "subfolder": "video", "type": "output"}]


def test_trabajo_fallido_lo_dice():
    with pytest.raises(ErrorComfy, match="falló en ComfyUI"):
        cliente(ComfyFalso(falla=True, vueltas_hasta_terminar=1)).esperar("abc123")


def test_no_espera_para_siempre():
    t = [0.0]

    def reloj():
        t[0] += 100
        return t[0]

    c = ClienteComfy(ComfyFalso(vueltas_hasta_terminar=10**6), dormir=lambda s: None, reloj=reloj)
    with pytest.raises(ErrorComfy, match="no terminó"):
        c.esperar("abc123", maximo_s=500)


def test_descargar_no_sale_de_la_carpeta(tmp_path):
    c = cliente(ComfyFalso())
    destino = c.descargar({"filename": "../../malo.mp4", "subfolder": "", "type": "output"},
                          tmp_path / "out")
    assert destino == tmp_path / "out" / "malo.mp4"


# ── La orden completa ─────────────────────────────────────────────────────

def test_generar_apunta_antes_de_mandar_y_descarga(tmp_path, monkeypatch):
    falso = ComfyFalso()
    monkeypatch.setattr(cli, "_cliente", lambda url: cliente(falso))
    (tmp_path / "flujo.json").write_text(json.dumps(FLUJO))
    (tmp_path / "foto.jpg").write_bytes(b"JPG")
    salida = tmp_path / "salida"

    codigo = cli.main(["generar", "--flujo", str(tmp_path / "flujo.json"),
                       "--imagen", str(tmp_path / "foto.jpg"), "--texto", "a blanket",
                       "--semilla", "7", "--salida", str(salida)])

    assert codigo == 0
    assert falso.encolado["3"]["inputs"]["seed"] == 7
    lineas = [json.loads(l) for l in (salida / "registro.jsonl").read_text().splitlines()]
    assert [l["estado"] for l in lineas] == ["encargado", "hecho"]
    videos = list(salida.glob("*/clip_00001.mp4"))
    assert len(videos) == 1 and videos[0].read_bytes() == b"VIDEO"


def test_si_no_se_puede_apuntar_no_se_manda(tmp_path, monkeypatch):
    falso = ComfyFalso()
    monkeypatch.setattr(cli, "_cliente", lambda url: cliente(falso))

    def roto(*a, **k):
        raise OSError("disco lleno")

    monkeypatch.setattr(cli, "anotar", roto)
    (tmp_path / "flujo.json").write_text(json.dumps(FLUJO))
    (tmp_path / "foto.jpg").write_bytes(b"JPG")
    with pytest.raises(OSError):
        cli.main(["generar", "--flujo", str(tmp_path / "flujo.json"), "--imagen",
                  str(tmp_path / "foto.jpg"), "--texto", "x", "--salida", str(tmp_path / "s")])
    assert ("POST", "/prompt") not in falso.peticiones


def test_comprobar_avisa_si_hay_poca_memoria(monkeypatch, capsys):
    monkeypatch.setattr(cli, "_cliente", lambda url: cliente(ComfyFalso()))
    # Sin esto, en el PC de Santi leería el nvidia-smi real y el resultado
    # dependería de la memoria libre en ese momento.
    monkeypatch.setattr(cli, "vram_nvidia_smi", lambda: None)
    assert cli.main(["comprobar"]) == 0
    out = capsys.readouterr().out
    assert "RTX 5090" in out and "AVISO" in out and "Compi" in out


def test_comprobar_usa_nvidia_smi_si_esta(monkeypatch, capsys):
    """ComfyUI dice 10 GB libres, pero nvidia-smi ve 20 de 24 usados: manda nvidia-smi."""
    monkeypatch.setattr(cli, "_cliente", lambda url: ClienteComfy(ComfyFalso()))
    monkeypatch.setattr(cli, "vram_nvidia_smi", lambda: [(20.0, 24.0)])
    assert cli.main(["comprobar"]) == 0
    salida = capsys.readouterr().out
    assert "4.0 GB libres" in salida and "nvidia-smi" in salida and "AVISO" in salida


def test_comprobar_sin_nvidia_smi_usa_comfyui(monkeypatch, capsys):
    monkeypatch.setattr(cli, "_cliente", lambda url: ClienteComfy(ComfyFalso()))
    monkeypatch.setattr(cli, "vram_nvidia_smi", lambda: None)
    assert cli.main(["comprobar"]) == 0
    assert "10.0 GB libres" in capsys.readouterr().out
