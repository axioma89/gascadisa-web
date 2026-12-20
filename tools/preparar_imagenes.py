"""Genera las imagenes optimizadas del sitio a partir de los originales.

Uso:    python tools/preparar_imagenes.py
Lee:    originales/   (fotos y logo tal como llegan; la carpeta NO se sube al repositorio)
Escribe: src/assets/img/

Que hace:
- Fotos: recorte a proporcion fija, dos anchos por foto, formato WebP.
- Marca: logo-mark.svg (vector calcado del logo oficial) e iconos PNG/ICO dibujados con los
  mismos poligonos, para que queden nitidos a cualquier tamano.
- logo-oficial.png: el logo completo (marca + nombre + eslogan) recortado al contenido.
- og-image.jpg: imagen 1200x630 para compartir en redes.

Requiere Pillow (pip install pillow).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "originales"
DESTINO = RAIZ / "src" / "assets" / "img"

AZUL_LOGO = (20, 50, 84)      # #143254
ROJO_LOGO = (214, 16, 49)     # #D61031
BLANCO = (255, 255, 255)
PETROLEO = (11, 45, 57)       # #0B2D39

# Poligonos de la marca en coordenadas del logo original (624 x 606).
MARCA_X0, MARCA_Y0, MARCA_ANCHO, MARCA_ALTO = 40, 16.5, 541, 393
POLIGONOS = [
    (AZUL_LOGO, [(40, 389), (120, 389), (120, 234), (187, 181), (187, 389), (198, 389), (198, 70.5),
                 (266, 16.5), (266, 389), (277, 389), (277, 116.5), (344, 63), (344, 409.5), (40, 409.5)]),
    (ROJO_LOGO, [(277, 19.5), (329.5, 60), (277, 101)]),
    (ROJO_LOGO, [(355, 62.5), (422, 117), (422, 389), (433, 389), (433, 176.5), (500.5, 230.5),
                 (500.5, 389), (581, 389), (581, 409.5), (355, 409.5)]),
]

# nombre de salida -> (archivo original, caja de recorte (izq, arriba, der, abajo) en fraccion 0-1, anchos)
FOTOS = {
    # Encendido de la llama: 3:2, conserva la tea y a las personas del frente
    "encendido-llama": ("encendido-llama.jpeg", (0.07, 0.0, 0.91, 1.0), (1600, 900)),
    # Fotos de obra: retrato 4:5
    "excavacion-zanja": ("excavacion-zanja.jpg", (0.0, 0.03, 1.0, 0.971), (800, 480)),
    "instalacion-tuberia": ("instalacion-tuberia.jpg", (0.0, 0.045, 1.0, 0.986), (800, 480)),
    # Captura de pantalla: se recorta el control de volumen del borde derecho
    "entrega-estufa": ("entrega-estufa.jpeg", (0.0, 0.185, 0.824, 1.0), (800, 480)),
}


def recortar(img: Image.Image, caja) -> Image.Image:
    ancho, alto = img.size
    izq, arr, der, aba = caja
    return img.crop((round(izq * ancho), round(arr * alto), round(der * ancho), round(aba * alto)))


def fotos() -> None:
    for nombre, (archivo, caja, anchos) in FOTOS.items():
        src = ImageOps.exif_transpose(Image.open(ORIGEN / archivo)).convert("RGB")
        rec = recortar(src, caja)
        for ancho in anchos:
            ancho_final = min(ancho, rec.width)
            alto = round(rec.height * ancho_final / rec.width)
            rec.resize((ancho_final, alto), Image.LANCZOS).save(
                DESTINO / f"{nombre}-{ancho}.webp", "WEBP", quality=76, method=6
            )


def marca(lado_ancho: int, lado_alto: int, proporcion: float, fondo=BLANCO) -> Image.Image:
    """Lienzo `fondo` con la marca centrada ocupando `proporcion` del ancho."""
    ss = 4  # supersampling para bordes suaves
    W, H = lado_ancho * ss, lado_alto * ss
    img = Image.new("RGB", (W, H), fondo)
    d = ImageDraw.Draw(img)
    k = (W * proporcion) / MARCA_ANCHO
    ox = (W - MARCA_ANCHO * k) / 2 - MARCA_X0 * k
    oy = (H - MARCA_ALTO * k) / 2 - MARCA_Y0 * k
    for color, pts in POLIGONOS:
        d.polygon([(ox + x * k, oy + y * k) for x, y in pts], fill=color)
    return img.resize((lado_ancho, lado_alto), Image.LANCZOS)


def marca_svg() -> None:
    def ruta(pts):
        return "M" + "L".join(f"{x:g} {y:g}" for x, y in pts) + "Z"

    azul = "#%02X%02X%02X" % AZUL_LOGO
    rojo = "#%02X%02X%02X" % ROJO_LOGO
    cuerpo = "".join(
        f'<path fill="{azul if color == AZUL_LOGO else rojo}" d="{ruta(pts)}"/>' for color, pts in POLIGONOS
    )
    caja = f"{MARCA_X0:g} {MARCA_Y0:g} {MARCA_ANCHO:g} {MARCA_ALTO:g}"
    (DESTINO / "logo-mark.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{caja}" role="img" aria-label="Gas Cadisa">{cuerpo}</svg>\n',
        encoding="utf-8",
    )
    # Favicon vectorial: la marca sobre un cuadrado blanco redondeado
    lado = 600
    k = lado * 0.78 / MARCA_ANCHO
    tx = (lado - MARCA_ANCHO * k) / 2 - MARCA_X0 * k
    ty = (lado - MARCA_ALTO * k) / 2 - MARCA_Y0 * k
    (DESTINO / "favicon.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lado} {lado}">'
        f'<rect width="{lado}" height="{lado}" rx="96" fill="#FFFFFF"/>'
        f'<g transform="translate({tx:.2f} {ty:.2f}) scale({k:.4f})">{cuerpo}</g></svg>\n',
        encoding="utf-8",
    )


def logo_oficial() -> Image.Image:
    """Logo completo recortado a su contenido, con un margen blanco parejo."""
    src = Image.open(ORIGEN / "logo_cadisa.jpeg").convert("RGB")
    gris = ImageOps.invert(src.convert("L")).point(lambda v: 255 if v > 40 else 0)
    izq, arr, der, aba = gris.getbbox()
    margen = 22
    caja = (max(0, izq - margen), max(0, arr - margen), min(src.width, der + margen), min(src.height, aba + margen))
    return src.crop(caja)


def og_image(logo: Image.Image) -> Image.Image:
    """1200x630: foto del encendido con el logo oficial en una tarjeta blanca."""
    src = Image.open(ORIGEN / "encendido-llama.jpeg").convert("RGB")
    alto = round(src.width * 630 / 1200)
    top = (src.height - alto) // 2 + 40
    top = max(0, min(top, src.height - alto))
    base = src.crop((0, top, src.width, top + alto)).resize((1200, 630), Image.LANCZOS)

    lado = 230
    tarjeta = Image.new("RGB", (lado, lado), BLANCO)
    mini = logo.copy()
    mini.thumbnail((lado - 36, lado - 36), Image.LANCZOS)
    tarjeta.paste(mini, ((lado - mini.width) // 2, (lado - mini.height) // 2))
    mascara = Image.new("L", (lado, lado), 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, lado - 1, lado - 1), radius=26, fill=255)
    base.paste(tarjeta, (44, 44), mascara)
    return base


def main() -> None:
    DESTINO.mkdir(parents=True, exist_ok=True)
    fotos()
    marca_svg()
    marca(180, 180, 0.74).save(DESTINO / "apple-touch-icon.png", optimize=True)
    marca(192, 192, 0.72).save(DESTINO / "icon-192.png", optimize=True)
    marca(512, 512, 0.72).save(DESTINO / "icon-512.png", optimize=True)
    marca(64, 64, 0.84).save(DESTINO / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    logo = logo_oficial()
    logo.save(DESTINO / "logo-oficial.png", optimize=True)
    og_image(logo).save(DESTINO / "og-image.jpg", quality=84, optimize=True, progressive=True)
    for f in sorted(DESTINO.iterdir()):
        dims = ""
        if f.suffix.lower() in {".webp", ".png", ".jpg"}:
            with Image.open(f) as im:
                dims = f"{im.width}x{im.height}"
        print(f"{f.name:32} {f.stat().st_size / 1024:7.1f} KB  {dims}")


if __name__ == "__main__":
    main()
