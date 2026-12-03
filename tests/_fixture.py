"""Datos de prueba offline: un estacion-ia falso (con Git si está instalado)
y un workspace falso, con trampas a propósito (.env, memoria, enlaces que
salen de la raíz, binarios) para comprobar que el servidor no las sirve."""

from __future__ import annotations

import os
import shutil
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

FAKE_SECRET = "FAKE_SECRET_NO_ES_REAL_123"

PIPELINE = """fecha,canal,empresa,contacto,email,puesto_o_servicio,pais,pago_estimado,estado,fecha_contacto,respuesta,siguiente_paso,fuente,notas
2026-11-01,taller-ia,Empresa A,Ana,a@example.com,Taller,México,,enviado,2026-11-02,,seguimiento,lote,
2026-11-01,taller-ia,Empresa B,Beto,b@example.com,Taller,México,,enviada,2026-11-02,,seguimiento,lote,
2026-11-01,speaker,Empresa C,Caro,c@example.com,Charla,México,,respondido,2026-11-02,27-oct por correo: interesa,llamar,lote,
2026-11-01,estrublock-b2b,Empresa D,Dani,d@example.com,Block,México,,cobrado,2026-11-02,pagó,entregar,lote,
2026-11-01,web,Empresa E,Eva,e@example.com,Sitio,México,,borrador,,,esperar clic,lote,
2026-11-01,web,Empresa F,Fer,f@example.com,Sitio,México,,identificado,,,contactar,lote,
2026-11-01,OBC,Empresa G,Gil,g@example.com,OBC,México,,rebotado,2026-11-02,,nada,lote,
2026-11-01,OBC,Empresa H,Hugo,h@example.com,OBC,México,,cotizado-parcial,2026-11-02,,cerrar,lote,
,,,,,,,,,,,,,
"""

LEADS = """negocio,ciudad,url,problema,puntaje,estado,ultimo_contacto
Dental Uno,Zapopan (Chapalita),https://uno.example,Sin agenda,9,borrador,
Dental Dos,Zapopan,,Sin sitio,7,borrador,
Taller Tres,Guadalajara (Centro),https://tres.example,Sitio lento,8,cerrado-sin-respuesta,2026-11-20
Cafe Cuatro,Tlaquepaque,https://cuatro.example,Sin SSL,5,descartado,2026-11-18
"""

SUPRESION = """fecha,correo,motivo
2026-11-09,rebote@example.com,rebote: la direccion no existe
2026-11-10,Baja@Example.com,pidió no contactar
"""


def _w(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def _git(repo: Path, *args: str, date: str | None = None) -> None:
    env = dict(os.environ)
    env.update({"GIT_AUTHOR_NAME": "Prueba", "GIT_AUTHOR_EMAIL": "prueba@example.com",
                "GIT_COMMITTER_NAME": "Prueba", "GIT_COMMITTER_EMAIL": "prueba@example.com",
                "GIT_CONFIG_NOSYSTEM": "1"})
    if date:
        env["GIT_AUTHOR_DATE"] = date
        env["GIT_COMMITTER_DATE"] = date
    subprocess.run(["git", "-C", str(repo), "-c", "commit.gpgsign=false", *args],
                   check=True, capture_output=True, env=env)


def has_git() -> bool:
    return shutil.which("git") is not None


def build_estacion(base: Path) -> Path:
    """Crea base/estacion-ia (repo falso) y base/afuera (fuera de la raíz)."""
    repo = base / "estacion-ia"
    outside = base / "afuera"
    _w(outside / "secreto-afuera.md", "contenido que nunca debe salir\n")

    _w(repo / "README.md", "# Estación de prueba\nEstrublock vende block.\n")
    _w(repo / "11-Ingresos-Gonzalo/datos/pipeline.csv", PIPELINE)
    _w(repo / "11-Ingresos-Gonzalo/datos/supresion.csv", SUPRESION)
    _w(repo / "03-Agencia-Web-y-Diseno/datos/leads.csv", LEADS)
    _w(repo / "03-Agencia-Web-y-Diseno/entregables/VIEJO.md", "entregable viejo\n")
    _w(repo / "Cerebro-IA/.env.example", "GROQ_API_KEY=\n")
    _w(repo / "config/accesos.txt", "usuario y contraseña versionados por error\n")
    (repo / "assets").mkdir(parents=True, exist_ok=True)
    (repo / "assets/logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00binario")
    try:
        os.symlink(outside / "secreto-afuera.md", repo / "enlace-afuera.md")
    except (OSError, NotImplementedError):
        pass   # Windows sin permiso de enlaces: esas pruebas se saltan

    if has_git():
        now = datetime.now(timezone.utc)
        old = (now - timedelta(days=60)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        new = (now - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S+00:00")
        _git(repo, "init", "-q")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "inicio con entregable viejo", date=old)
        _w(repo / "03-Agencia-Web-y-Diseno/entregables/PROPUESTA-NUEVA.md", "propuesta nueva\n")
        _w(repo / "Cerebro-IA/empresas/ndg/entregables/2026-12/brief.md", "brief\n")
        _git(repo, "add", "-A")
        _git(repo, "commit", "-q", "-m", "entregables nuevos de la semana", date=new)
    else:
        _w(repo / "03-Agencia-Web-y-Diseno/entregables/PROPUESTA-NUEVA.md", "propuesta nueva\n")
        _w(repo / "Cerebro-IA/empresas/ndg/entregables/2026-12/brief.md", "brief\n")
        old_ts = (datetime.now() - timedelta(days=60)).timestamp()
        os.utime(repo / "03-Agencia-Web-y-Diseno/entregables/VIEJO.md", (old_ts, old_ts))

    # Archivos SIN versionar (en la laptop real: .env, memoria, logs...).
    _w(repo / "Cerebro-IA/.env", f"GROQ_API_KEY={FAKE_SECRET}\n")
    _w(repo / "Cerebro-IA/memoria/agente.md", f"memoria privada {FAKE_SECRET}\n")
    _w(repo / "notas-sin-versionar.md", "borrador local sin versionar\n")
    return repo


def build_workspace(base: Path) -> Path:
    ws = base / "workspace"
    outside = base / "afuera-ws"
    _w(outside / "secreto.md", "secreto fuera del workspace\n")
    _w(ws / "a.md", "nota a\n")
    _w(ws / "sub/b.md", "nota b\n")
    _w(ws / "datos.csv", "x,y\n1,2\n")
    _w(ws / ".env", f"TOKEN={FAKE_SECRET}\n")
    _w(ws / "grande.md", "x" * 300_000)
    try:
        os.symlink(outside / "secreto.md", ws / "enlace-afuera.md")
        os.symlink(outside, ws / "carpeta-afuera", target_is_directory=True)
    except (OSError, NotImplementedError):
        pass
    return ws
