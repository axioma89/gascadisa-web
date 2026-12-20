"""Construye el sitio estatico: src/ -> dist/

Uso:  python tools/construir.py

Sin dependencias (solo la biblioteca estandar de Python 3.9+).

Como funciona
- src/sitio.json      datos comunes (telefonos, correo, direccion...). Se usan como {{clave}}.
- src/_layout.html    armazon comun de todas las paginas.
- src/_parciales/     trozos reutilizables: {{> nombre}}
- src/_iconos.json    iconos SVG: {{icono:nombre}}
- src/paginas/*.html  una pagina por archivo, con una cabecera de datos entre lineas '---'.
- src/raiz/           archivos que van tal cual a la raiz del sitio (robots.txt, manifest...).
- src/assets/         css, js, imagenes y fuentes.

Marcadores disponibles dentro del HTML
  {{clave}}             dato de sitio.json o de la cabecera de la pagina
  {{> parcial}}         incluye src/_parciales/parcial.html
  {{icono:nombre}}      inserta el SVG del icono
  {{activo:seccion}}    escribe aria-current="page" si la pagina pertenece a esa seccion
  {{v:assets/x.css}}    ruta del recurso con ?v=<huella>, para que el navegador no use una copia vieja

La construccion falla (codigo de salida 1) si queda un marcador sin resolver, si un enlace
interno apunta a una pagina o ancla que no existe, o si aparece algo que la politica de
seguridad del servidor (CSP en nginx.conf) bloquearia: atributos style="" o <script> en linea.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SRC = RAIZ / "src"
DIST = RAIZ / "dist"

MARCADOR = re.compile(r"\{\{\s*(.+?)\s*\}\}")
CABECERA = re.compile(r"\A---\r?\n(.*?)\r?\n---\r?\n", re.S)

SVG_TRAZO = (
    '<svg class="icono" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" '
    'stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{}</svg>'
)
SVG_RELLENO = (
    '<svg class="icono" viewBox="0 0 24 24" width="24" height="24" fill="currentColor" '
    'aria-hidden="true" focusable="false">{}</svg>'
)


class ErrorDeConstruccion(Exception):
    pass


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def huella(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()[:10]


def separar_cabecera(texto: str, origen: str) -> tuple[dict, str]:
    m = CABECERA.match(texto)
    if not m:
        raise ErrorDeConstruccion(f"{origen}: falta la cabecera de datos entre lineas '---'")
    datos = {}
    for linea in m.group(1).splitlines():
        if not linea.strip() or linea.lstrip().startswith("#"):
            continue
        clave, sep, valor = linea.partition(":")
        if not sep:
            raise ErrorDeConstruccion(f"{origen}: linea de cabecera sin ':' -> {linea!r}")
        datos[clave.strip()] = valor.strip()
    return datos, texto[m.end():]


class Sitio:
    def __init__(self) -> None:
        self.datos = json.loads(leer(SRC / "sitio.json"))
        self.iconos = json.loads(leer(SRC / "_iconos.json"))
        self.layout = leer(SRC / "_layout.html")
        self.parciales = {p.stem: leer(p) for p in sorted((SRC / "_parciales").glob("*.html"))}

    def icono(self, nombre: str, origen: str) -> str:
        if nombre not in self.iconos:
            raise ErrorDeConstruccion(f"{origen}: icono desconocido '{nombre}'")
        cuerpo = self.iconos[nombre]
        if cuerpo.startswith("relleno:"):
            return SVG_RELLENO.format(cuerpo[len("relleno:"):])
        return SVG_TRAZO.format(cuerpo)

    def render(self, texto: str, ctx: dict, origen: str, nivel: int = 0) -> str:
        if nivel > 8:
            raise ErrorDeConstruccion(f"{origen}: inclusiones anidadas en exceso")

        def reemplazo(m: re.Match) -> str:
            marca = m.group(1)
            if marca.startswith(">"):
                nombre = marca[1:].strip()
                if nombre not in self.parciales:
                    raise ErrorDeConstruccion(f"{origen}: parcial desconocido '{nombre}'")
                return self.render(self.parciales[nombre], ctx, f"_parciales/{nombre}.html", nivel + 1)
            if marca.startswith("icono:"):
                return self.icono(marca[len("icono:"):].strip(), origen)
            if marca.startswith("activo:"):
                return ' aria-current="page"' if ctx.get("seccion") == marca[len("activo:"):].strip() else ""
            if marca.startswith("v:"):
                rel = marca[len("v:"):].strip()
                archivo = SRC / rel
                if not archivo.is_file():
                    raise ErrorDeConstruccion(f"{origen}: recurso inexistente '{rel}'")
                return f"/{rel}?v={huella(archivo)}"
            if marca in ctx:
                return str(ctx[marca])
            raise ErrorDeConstruccion(f"{origen}: marcador sin resolver '{{{{{marca}}}}}'")

        return MARCADOR.sub(reemplazo, texto)


def archivo_de_salida(ruta: str) -> Path:
    """'/' -> dist/index.html ; '/nosotros' -> dist/nosotros.html"""
    limpia = ruta.strip("/")
    return DIST / ("index.html" if not limpia else f"{limpia}.html")


def construir() -> list[dict]:
    sitio = Sitio()
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)

    shutil.copytree(SRC / "assets", DIST / "assets")
    for f in sorted((SRC / "raiz").iterdir()):
        if f.is_file():
            texto = sitio.render(leer(f), dict(sitio.datos), f"raiz/{f.name}")
            (DIST / f.name).write_text(texto, encoding="utf-8", newline="\n")
    # El navegador pide /favicon.ico en la raiz aunque la pagina declare otro
    shutil.copyfile(SRC / "assets" / "img" / "favicon.ico", DIST / "favicon.ico")

    paginas = []
    for origen in sorted((SRC / "paginas").glob("*.html")):
        meta, cuerpo = separar_cabecera(leer(origen), origen.name)
        for obligatoria in ("titulo", "descripcion", "ruta"):
            if obligatoria not in meta:
                raise ErrorDeConstruccion(f"{origen.name}: falta '{obligatoria}' en la cabecera")
        ctx = dict(sitio.datos)
        ctx.update(meta)
        ctx.setdefault("seccion", "")
        ctx.setdefault("titulo_completo", f"{meta['titulo']} | {sitio.datos['empresa_corta']}")
        ctx["ruta_canonica"] = meta["ruta"] if meta["ruta"] != "/" else "/"
        indexable = meta.get("indexar", "si") != "no"
        ctx["meta_robots"] = "" if indexable else '<meta name="robots" content="noindex">'
        ctx["contenido"] = sitio.render(cuerpo, ctx, origen.name)
        html = sitio.render(sitio.layout, ctx, "_layout.html")
        salida = archivo_de_salida(meta["ruta"])
        salida.write_text(html, encoding="utf-8", newline="\n")
        paginas.append({"ruta": meta["ruta"], "archivo": salida, "indexable": indexable, "html": html})

    dominio = sitio.datos["dominio"].rstrip("/")
    urls = "".join(
        f"  <url><loc>{dominio}{p['ruta'] if p['ruta'] != '/' else '/'}</loc></url>\n" for p in paginas if p["indexable"]
    )
    (DIST / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n",
        encoding="utf-8",
        newline="\n",
    )
    return paginas


def verificar(paginas: list[dict]) -> list[str]:
    """Revisa enlaces internos, anclas y lo que la CSP del servidor bloquearia."""
    problemas = []
    ids_por_archivo = {p["archivo"]: set(re.findall(r'\bid="([^"]+)"', p["html"])) for p in paginas}
    por_ruta = {p["ruta"]: p["archivo"] for p in paginas}

    for p in paginas:
        nombre = p["archivo"].name
        html = p["html"]
        if re.search(r"<[^>]+\sstyle\s*=", html):
            problemas.append(f"{nombre}: hay un atributo style=\"\" (la CSP lo bloquea; usa una clase)")
        for m in re.finditer(r"<script\b([^>]*)>", html):
            atributos = m.group(1)
            if "src=" not in atributos and "application/ld+json" not in atributos:
                problemas.append(f"{nombre}: <script> en linea (la CSP lo bloquea)")
        if re.search(r"<[^>]+\son[a-z]+\s*=", html):
            problemas.append(f"{nombre}: manejador de eventos en linea (onclick=...) bloqueado por la CSP")

        destinos = re.findall(r'\b(?:href|src)="([^"]+)"', html)
        for conjunto in re.findall(r'\bsrcset="([^"]+)"', html):
            destinos += [parte.strip().split(" ")[0] for parte in conjunto.split(",")]
        for destino in destinos:
            if destino.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
                continue
            ruta, _, ancla = destino.partition("#")
            ruta = ruta.split("?")[0]
            if ruta == "":
                archivo = p["archivo"]
            elif not ruta.startswith("/"):
                problemas.append(f"{nombre}: enlace relativo '{destino}' (usa rutas que empiecen por /)")
                continue
            elif ruta in por_ruta:
                archivo = por_ruta[ruta]
            else:
                archivo = DIST / ruta.lstrip("/")
                if not archivo.is_file():
                    problemas.append(f"{nombre}: enlace roto '{destino}'")
                continue
            if ancla and ancla not in ids_por_archivo.get(archivo, set()):
                problemas.append(f"{nombre}: el ancla '#{ancla}' no existe en {archivo.name}")
    return problemas


def main() -> int:
    try:
        paginas = construir()
    except ErrorDeConstruccion as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    problemas = verificar(paginas)
    for p in paginas:
        print(f"  {p['ruta']:28} -> {p['archivo'].relative_to(RAIZ)}  ({len(p['html']) / 1024:.1f} KB)")
    if problemas:
        print("\nPROBLEMAS:", file=sys.stderr)
        for linea in problemas:
            print(f"  - {linea}", file=sys.stderr)
        return 1
    total = sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file())
    print(f"\nOK: {len(paginas)} paginas en dist/ ({total / 1024:.0f} KB en total)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
