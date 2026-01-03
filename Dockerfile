# Lean All-in-One Docker Image
FROM quantconnect/lean:latest

LABEL maintainer="neosun"

RUN apt-get update && apt-get install -y --no-install-recommends \
    nginx supervisor curl \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    fastapi==0.115.6 uvicorn[standard]==0.34.0 \
    websockets==14.1 python-multipart==0.0.20 \
    aiofiles==24.1.0 pynvml==11.5.3 jinja2==3.1.5

RUN mkdir -p /app /app/static /app/logs

COPY app/ /app/
COPY nginx.conf /etc/nginx/nginx.conf
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

WORKDIR /app
EXPOSE 80 8000 8001

HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

ENTRYPOINT ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
