# Etapa 1: construye el sitio estatico (src/ -> dist/) con el generador en Python, sin dependencias
FROM python:3.12-alpine AS construccion
WORKDIR /app
COPY tools/construir.py tools/construir.py
COPY src/ src/
RUN python tools/construir.py

# Etapa 2: nginx sirve el resultado
FROM nginx:stable-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=construccion /app/dist/ /usr/share/nginx/html/

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD wget -q --spider http://127.0.0.1/ || exit 1
