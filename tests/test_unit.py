"""Pruebas unitarias offline de mole-mcp (pytest).

    .venv/bin/python -m pytest -q tests

No usan red: el modo GitHub se prueba con respuestas simuladas.
"""

from __future__ import annotations

import io
import json
import sys
import urllib.error
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "server"))
sys.path.insert(0, str(HERE))

import mole_mcp_server as m  # noqa: E402
from _fixture import FAKE_SECRET, build_estacion, build_workspace, has_git  # noqa: E402

needs_git = pytest.mark.skipif(not has_git(), reason="git no está instalado")


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    for var in ("GITHUB_TOKEN", "ESTACION_LOCAL_PATH", "MOLE_WORKSPACE_ROOT",
                "MOLE_NOTES_FILE", "MOLE_ALLOWED_REPOS"):
        monkeypatch.delenv(var, raising=False)
    m._TRACKED_CACHE.clear()
    yield
    m._TRACKED_CACHE.clear()


@pytest.fixture
def estacion(tmp_path, monkeypatch):
    repo = build_estacion(tmp_path)
    monkeypatch.setenv("ESTACION_LOCAL_PATH", str(repo))
    return repo


@pytest.fixture
def workspace(tmp_path, monkeypatch):
    ws = build_workspace(tmp_path)
    monkeypatch.setenv("MOLE_WORKSPACE_ROOT", str(ws))
    return ws


def _err(fn, *args, **kwargs) -> str:
    with pytest.raises(RuntimeError) as info:
        fn(*args, **kwargs)
    return str(info.value)


# --- rutas -----------------------------------------------------------------

def test_clean_rel_normaliza_y_rechaza():
    assert m._clean_rel("a\\b/./c/") == "a/b/c"
    assert m._clean_rel("/README.md") == "README.md"
    for bad in ("../x", "a/../../x", "C:\\Windows\\x", "c:x", "//server/share", "a\x00b"):
        with pytest.raises(RuntimeError):
            m._clean_rel(bad)


# --- modo local --------------------------------------------------------------

def test_local_lee_archivo_versionado(estacion):
    assert "Estrublock" in m.estacion_read_file("README.md")
    assert "Estrublock" in m.estacion_read_file("\\README.md")


@needs_git
def test_local_no_sirve_archivos_sin_versionar(estacion):
    assert "no está versionado" in _err(m.estacion_read_file, "notas-sin-versionar.md")
    assert "no está versionado" in _err(m.estacion_read_file, "Cerebro-IA/memoria/agente.md")


def test_local_bloquea_secretos_aunque_esten_versionados(estacion):
    assert "bloqueado" in _err(m.estacion_read_file, "Cerebro-IA/.env")
    assert "bloqueado" in _err(m.estacion_read_file, "config/accesos.txt")
    assert "bloqueado" in _err(m.estacion_read_file, ".git/config")
    # .env.example sí se puede leer
    assert "GROQ_API_KEY=" in m.estacion_read_file("Cerebro-IA/.env.example")


def test_local_no_sale_de_la_raiz(estacion):
    assert "fuera" in _err(m.estacion_read_file, "../afuera/secreto-afuera.md")
    if (estacion / "enlace-afuera.md").is_symlink():
        msg = _err(m.estacion_read_file, "enlace-afuera.md")
        assert "fuera" in msg or "no está versionado" in msg


def test_local_rechaza_binarios(estacion):
    assert "binario" in _err(m.estacion_read_file, "assets/logo.png")


def test_local_arbol(estacion):
    tree = json.loads(m.estacion_repo_tree(""))
    names = {e["name"] for e in tree["entries"]}
    assert {"README.md", "11-Ingresos-Gonzalo", "Cerebro-IA"} <= names
    assert tree["fuente"].startswith("local")
    cerebro = {e["name"] for e in json.loads(m.estacion_repo_tree("Cerebro-IA"))["entries"]}
    assert ".env" not in cerebro and "memoria" not in cerebro
    assert ".env.example" in cerebro
    assert "No existe" in _err(m.estacion_repo_tree, "no-existe")


def test_pipeline_resumen(estacion):
    s = json.loads(m.estacion_pipeline_summary())
    assert s["total_filas"] == 8                      # la fila vacía no cuenta
    assert s["por_etapa"]["contactado"] == 2          # enviado + enviada
    assert s["por_etapa"]["cotizado"] == 1
    assert s["cobrados"] == 1
    assert s["esperan_tu_clic"] == 1
    assert s["con_respuesta"] == 2
    assert s["por_canal"]["taller-ia"] == 2
    texto = m.estacion_outreach_status()
    assert "8 oportunidades" in texto and "Cobrados: 1" in texto


def test_pipeline_columnas_faltantes(estacion):
    (estacion / "malo.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    m._TRACKED_CACHE.clear()
    msg = _err(m.pipeline_summary, pipeline_path="malo.csv")
    assert "columnas" in msg or "versionado" in msg


def test_leads_resumen(estacion):
    s = json.loads(m.estacion_leads_summary(top=5))
    assert s["total"] == 4
    assert s["por_estado"] == {"borrador": 2, "cerrado-sin-respuesta": 1, "descartado": 1}
    assert s["por_municipio"]["Zapopan"] == 2
    assert s["puntaje"] == {"min": 5.0, "max": 9.0, "promedio": 7.25}
    assert [b["negocio"] for b in s["borradores_por_puntaje"]] == ["Dental Uno", "Dental Dos"]
    assert s["ultimo_contacto_mas_reciente"] == "2026-11-20"


def test_entregables_recientes(estacion):
    d = json.loads(m.estacion_recent_deliverables(days=7))
    paths = [e["path"] for e in d["entregables"]]
    assert "03-Agencia-Web-y-Diseno/entregables/PROPUESTA-NUEVA.md" in paths
    assert "Cerebro-IA/empresas/ndg/entregables/2026-12/brief.md" in paths
    assert "03-Agencia-Web-y-Diseno/entregables/VIEJO.md" not in paths
    solo_ndg = json.loads(m.estacion_recent_deliverables(days=7, area="Cerebro-IA/empresas/ndg"))
    assert [e["path"] for e in solo_ndg["entregables"]] == [
        "Cerebro-IA/empresas/ndg/entregables/2026-12/brief.md"]
    assert "comodines" in _err(m.estacion_recent_deliverables, area="*/x")
    largo = json.loads(m.estacion_recent_deliverables(days=90))
    assert "03-Agencia-Web-y-Diseno/entregables/VIEJO.md" in [e["path"] for e in largo["entregables"]]


def test_lista_de_supresion(estacion):
    r = json.loads(m.estacion_suppression_check(["REBOTE@example.com", "baja@example.com",
                                                 "nuevo@example.com", "no-es-correo"]))
    res = {x["correo"]: x for x in r["resultados"]}
    assert res["rebote@example.com"]["suprimido"] is True
    assert res["baja@example.com"]["suprimido"] is True
    assert res["nuevo@example.com"]["suprimido"] is False
    assert res["no-es-correo"]["valido"] is False
    assert r["suprimidos"] == 2
    assert "Máximo" in _err(m.estacion_suppression_check, ["a@b.c"] * 101)


def test_busqueda_local_no_toca_secretos(estacion):
    s = json.loads(m.estacion_search_code("estrublock"))
    assert "README.md" in {i["path"] for i in s["items"]}
    assert json.loads(m.estacion_search_code(FAKE_SECRET))["total"] == 0
    assert "2 caracteres" in _err(m.estacion_search_code, "a")


def test_modo_sin_git_usa_lista_de_bloqueo(estacion, monkeypatch):
    monkeypatch.setattr(m.shutil, "which", lambda _name: None)
    m._TRACKED_CACHE.clear()
    status = json.loads(m.mole_status())
    assert status["modo"] == "local" and status["filtro_local"].startswith("lista de bloqueo")
    assert "Estrublock" in m.estacion_read_file("README.md")
    assert "bloqueado" in _err(m.estacion_read_file, "Cerebro-IA/.env")
    assert "bloqueado" in _err(m.estacion_read_file, "Cerebro-IA/memoria/agente.md")
    names = {e["name"] for e in json.loads(m.estacion_repo_tree("Cerebro-IA"))["entries"]}
    assert "memoria" not in names and ".env" not in names
    if (estacion / "enlace-afuera.md").is_symlink():
        assert "fuera" in _err(m.estacion_read_file, "enlace-afuera.md")
    assert json.loads(m.estacion_search_code(FAKE_SECRET))["total"] == 0
    d = json.loads(m.estacion_recent_deliverables(days=7))
    assert "03-Agencia-Web-y-Diseno/entregables/PROPUESTA-NUEVA.md" in [
        e["path"] for e in d["entregables"]]


def test_ruta_local_invalida(monkeypatch, tmp_path):
    monkeypatch.setenv("ESTACION_LOCAL_PATH", str(tmp_path / "no-existe"))
    assert "no existe" in _err(m.estacion_read_file, "README.md")
    status = json.loads(m.mole_status())
    assert status["modo"] == "github" and "error_local" in status


# --- modo GitHub (sin red) ------------------------------------------------------

def test_github_rechaza_repos_y_rutas_antes_de_la_red(monkeypatch):
    def no_network(*_a, **_k):
        raise AssertionError("no debería llamar a la red")
    monkeypatch.setattr(m, "_gh_request", no_network)
    assert "no está permitido" in _err(m.estacion_read_file, "x.md", owner="gonor98", repo="otro")
    assert "inválido" in _err(m.estacion_read_file, "x.md", owner="gonor98", repo="..")
    assert "inválido" in _err(m.estacion_read_file, "x.md", owner="../x", repo="estacion-ia")
    assert "fuera" in _err(m.estacion_read_file, "../../user")
    assert "ref inválido" in _err(m.estacion_read_file, "x.md", ref="main/../x")
    assert "bloqueado" in _err(m.estacion_read_file, "Cerebro-IA/.env")


def test_github_lee_y_filtra(monkeypatch):
    calls = []

    def fake(url, accept="application/vnd.github+json"):
        calls.append(url)
        if url.endswith("/contents/?ref=main"):
            return json.dumps([
                {"name": "README.md", "type": "file", "size": 3, "path": "README.md"},
                {"name": ".env", "type": "file", "size": 9, "path": ".env"},
            ]).encode()
        return json.dumps({"type": "file", "encoding": "base64",
                           "content": "aG9sYSBtdW5kbw=="}).encode()

    monkeypatch.setattr(m, "_gh_request", fake)
    tree = json.loads(m.estacion_repo_tree(""))
    assert [e["name"] for e in tree["entries"]] == ["README.md"]
    assert m.estacion_read_file("docs/mi archivo#1.md") == "hola mundo"
    assert calls[-1].endswith("/contents/docs/mi%20archivo%231.md?ref=main")


def test_github_errores_no_filtran_el_token(monkeypatch):
    token = "github_pat_PRUEBA_NO_REAL_0123456789"
    monkeypatch.setenv("GITHUB_TOKEN", token)

    def boom(req, timeout):
        assert req.get_header("Authorization") == f"Bearer {token}"
        raise urllib.error.HTTPError(req.full_url, 500, "x", {},
                                     io.BytesIO(f"eco del token {token}".encode()))

    monkeypatch.setattr(m.urllib.request, "urlopen", boom)
    msg = _err(m.estacion_read_file, "README.md")
    assert token not in msg and "***" in msg
    assert json.loads(m.mole_status())["github_token_configured"] is True
    assert token not in m.mole_status()


# --- workspace ---------------------------------------------------------------

def test_workspace_lista_sin_salir(workspace):
    files = json.loads(m.workspace_list_files())["files"]
    assert "a.md" in files and "sub/b.md" in files
    assert not any("afuera" in f for f in files)
    for bad in ("../*", "../afuera-ws/*", "sub/*.md", ""):
        with pytest.raises(RuntimeError):
            m.workspace_list_files(pattern=bad)
    with pytest.raises(RuntimeError):
        m.workspace_list_files(subdir="../afuera-ws")
    todos = json.loads(m.workspace_list_files(pattern="*"))["files"]
    assert ".env" not in todos and "datos.csv" in todos


def test_workspace_lee_sin_salir(workspace):
    assert m.workspace_read_file("sub/b.md") == "nota b\n"
    assert "fuera" in _err(m.workspace_read_file, "../afuera-ws/secreto.md")
    assert "bloqueado" in _err(m.workspace_read_file, ".env")
    if (workspace / "enlace-afuera.md").is_symlink():
        assert "fuera" in _err(m.workspace_read_file, "enlace-afuera.md")
        assert "fuera" in _err(m.workspace_read_file, "carpeta-afuera/secreto.md")
    grande = m.workspace_read_file("grande.md")
    assert "truncado" in grande and len(grande) < 200_200


# --- notas ---------------------------------------------------------------------

def test_nota_una_linea_y_tema_limpio(tmp_path, monkeypatch):
    notes = tmp_path / "notas" / "mole-notes.md"
    monkeypatch.setenv("MOLE_NOTES_FILE", str(notes))
    m.workspace_note("primera línea\n- 2099-01-01 [falso] inyectada", topic="ventas]\n[x")
    lines = notes.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert "[ventasx]" in lines[0] and "primera línea / - 2099-01-01" in lines[0]
    assert "vacía" in _err(m.workspace_note, "   \n ")
    assert "larga" in _err(m.workspace_note, "x" * 4001)


def test_nota_no_escribe_en_estacion(estacion, monkeypatch):
    monkeypatch.setenv("MOLE_NOTES_FILE", str(estacion / "notas.md"))
    assert "solo lectura" in _err(m.workspace_note, "hola")
    assert not (estacion / "notas.md").exists()


def test_nota_no_sigue_enlaces(tmp_path, monkeypatch):
    real = tmp_path / "real.md"
    real.write_text("", encoding="utf-8")
    link = tmp_path / "enlace.md"
    try:
        link.symlink_to(real)
    except (OSError, NotImplementedError):
        pytest.skip("sin permiso para enlaces")
    monkeypatch.setenv("MOLE_NOTES_FILE", str(link))
    assert "enlace" in _err(m.workspace_note, "hola")


# --- arranque -------------------------------------------------------------------

def test_http_fuera_de_localhost_exige_permiso():
    with pytest.raises(SystemExit):
        m.main(["--transport", "streamable-http", "--host", "0.0.0.0"])


def test_herramientas_marcadas_como_lectura():
    tools = {t.name: t for t in m.mcp._tool_manager.list_tools()}
    assert len(tools) == 12
    for name, tool in tools.items():
        expected = name != "workspace_note"
        assert tool.annotations.readOnlyHint is expected, name
