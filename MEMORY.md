## Estado actual (corte 20/12/2026)
- v1 publicada en https://gascadisa.com el 20/12/2026 (Let's Encrypt, vence 20/03/2027 y Traefik lo
  renueva solo). www.gascadisa.com redirige 301 al dominio raíz (nginx).
- Páginas: inicio, solicitar servicio, nosotros, atención al usuario, seguridad, tarifas,
  información legal, privacidad y 404.
- URL técnica de prueba que sigue activa: http://gascadisa-web-62-171-134-43.sslip.io (sin HTTPS y
  marcada como noindex; Chrome puede bloquearla por ser http).
- DNS en Namecheap: registros A `@` y `www` → 62.171.134.43 (20/12/2026). El correo del dominio
  (Private Email, registros MX) no se tocó. Hay un registro A `hermes` de otro servicio: no tocar.
- Los formularios no guardan ni envían nada: arman el mensaje y abren WhatsApp o el correo del usuario.

## Pendientes (requieren datos de la empresa)
- Confirmar si la línea de emergencias es el mismo 311 899 5725 y si atiende 24 horas (el sitio no
  promete horario).
- Horario de atención del punto de Cumaribo y puntos de pago autorizados: no se publican todavía.
- Tarifas vigentes y contrato de condiciones uniformes: las secciones están listas, falta subir los
  documentos aprobados.
- Revisión jurídica de `src/paginas/privacidad.html` (plantilla base Ley 1581 de 2012).
- Validar los textos de historia y compromiso en `nosotros.html` y los pies de foto (fechas y lugares).
- Opcional: cifras reales (usuarios conectados, kilómetros de red), redes sociales, Google Search
  Console con `sitemap.xml`.
