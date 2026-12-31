# Web oficial — GAS CADISA S.A.S. E.S.P.

Sitio estático (HTML + CSS + JS, sin dependencias) que se arma con un generador propio en Python,
se sirve con nginx en Docker y se despliega en Dokploy. La estructura toma como referencia el
sitio de una distribuidora de gas (barra de emergencias, accesos rápidos, atención al usuario,
información legal); los textos, la marca y las fotos son propios.

## Empresa (fuente: certificado de Cámara de Comercio del Huila, renovación 2025)
- Razón social: GAS CADISA S.A.S. E.S.P. | NIT 901.255.334-8 | Matrícula 322977
- Constituida en 2019 como Constructora Cadisa S.A.S.; E.S.P. desde 2024.
- Actividad principal: CIIU 3520 (distribución de combustibles gaseosos por tuberías).
- Punto de atención que se publica: Calle 8 # 12-47, Cumaribo, Vichada.
- Único número de contacto (llamadas, WhatsApp y emergencias): 311 899 5725.
- Correo: gerencia@gascadisa.com | Eslogan: "En Gas Cadisa se cree en los sueños".

Todos estos datos viven en `src/sitio.json`: se cambian ahí y se reflejan en todo el sitio.

## Estructura
- `src/sitio.json` — datos comunes (teléfono, correo, dirección, dominio).
- `src/_layout.html` + `src/_parciales/` — armazón, cabecera, pie, botones flotantes, bloque de ayuda.
- `src/paginas/*.html` — una página por archivo, con cabecera `---` (titulo, descripcion, ruta, seccion).
- `src/_iconos.json` — iconos SVG de trazo; se insertan con `{{icono:nombre}}`.
- `src/assets/` — css, js, fuentes (Inter y Montserrat locales), imágenes ya optimizadas y
  `documentos/` (PDF para descargar).
- `src/raiz/` — archivos de texto de la raíz del sitio (robots.txt, site.webmanifest). Un PDF aquí rompe
  la construcción: se leen como texto.
- `tools/construir.py` — genera `dist/` (no se versiona). Falla si hay enlaces rotos, marcadores sin
  resolver o algo que la CSP bloquearía (`style=""`, `<script>` en línea, `onclick=`).
- `tools/preparar_imagenes.py` — recorta y convierte las fotos de `originales/` (carpeta local, no se
  versiona) y genera logo, favicon e imagen para redes. Requiere Pillow.
- `nginx.conf` + `Dockerfile` — el Dockerfile construye el sitio y lo sirve; nginx redirige
  www → dominio raíz, URLs sin `.html`, cabeceras de seguridad y CSP estricta.

## Trabajar en local
```
python tools/construir.py          # genera dist/
docker build -t gascadisa-web . && docker run --rm -p 8088:80 gascadisa-web
```

## Despliegue
- Repo: https://github.com/axioma89/gascadisa-web (rama `main`). Identidad git local del repo: axioma89.
- Dokploy (dokploy.axiomaiatech.com): proyecto "GAS CADISA S.A.S. E.S.P." `nryO7wg69sX0o_nE8XMt8`,
  entorno production `_T2DZ7RUYAtfhIa83lVvo`, app "web" `X_M4PvGYYDVV4_XAkIaMO`, fuente git por URL,
  build `Dockerfile`.
- Dominios: gascadisa.com y www.gascadisa.com → servidor 62.171.134.43 (registros A en Namecheap,
  certificado Let's Encrypt que renueva Traefik).
- El repo no tiene webhook: tras cada `git push`, lanzar el deploy en Dokploy (MCP `application-deploy`
  o botón Deploy).

## Convenciones
- Marca: azul petróleo `#0B2D39`, azul medio `#1D5B73`, acento ámbar `#F59E0B`; el rojo se reserva
  para emergencias. Títulos en Montserrat, texto en Inter.
- Idioma es-CO, trato de tú, frases cortas. Público: usuarios del servicio en Cumaribo.
- No publicar cifras, tarifas, horarios, número de usuarios ni datos de contratos que la empresa no
  haya confirmado. Tampoco la dirección registrada en Neiva ni datos personales del representante.
- Lo regulatorio (plazos de PQR, revisión periódica, recursos) cita la norma: si se edita, verificarla.
- Cargos de `/tarifas`: salen de la Resolución CREG 502 242 de 2026 (artículos 5 y 8), en pesos del
  31/12/2024. No son la tarifa final por m³: no presentarlos como si lo fueran.
- Los PDF oficiales se publican sin la constancia de firmas electrónicas, que trae datos personales de los
  firmantes. De la resolución van las hojas 1 a 19.
- El repositorio es público: no dejar en estas notas datos internos de la empresa ni de trámites.
- CSS y JS se enlazan con `?v=<huella>` automática. Una imagen que se reemplace debe guardarse con
  otro nombre (caché de 7 días).

> Estado y pendientes: ver MEMORY.md
