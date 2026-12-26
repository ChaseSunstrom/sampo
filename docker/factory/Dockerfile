# Sampo Factory in one container (T-10519): the hub on port 8080, its state on the /data volume.
# Build from the repo root:  docker build -f docker/factory/Dockerfile -t sampo-factory .
# Run:  docker run -v sampo-factory-data:/data sampo-factory
# The hub binds 127.0.0.1 inside the container only: entrypoint.sh pins it, so a published port (-p 8080:8080) reaches
# nothing. serve itself would bind elsewhere for a "trusted_proxy" in /data/config.json, once docs/factory-security.md
# records a review of this very code (T-12196); the listener is plain HTTP, so TLS would be that proxy's.
# The state folder is owned by uid 10001 (user sampo) and private to it: a bind-mounted host folder must be owned by that
# uid too, since the hub refuses one that other accounts can write to.
# The page (plugin/web/factory) is copied beside the library: web.py serves it from there (T-11199).
# Stdlib only.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SAMPO_FACTORY_DATA=/data

WORKDIR /opt/sampo
COPY plugin/bin /opt/sampo/plugin/bin
COPY plugin/lib /opt/sampo/plugin/lib
COPY plugin/cards/_lib/panelkit.py /opt/sampo/plugin/cards/_lib/panelkit.py
COPY plugin/web/factory /opt/sampo/plugin/web/factory
COPY docs/factory-security.md /opt/sampo/docs/factory-security.md
COPY docker/factory/entrypoint.sh /opt/sampo/entrypoint.sh

# no bytecode in the image, in any letter case: what runs is the source the review covers
RUN find /opt/sampo/plugin/lib -iname '__pycache__' -prune -exec rm -rf {} + \
 && find /opt/sampo/plugin/lib \( -iname '*.pyc' -o -iname '*.pyo' \) -delete \
 && useradd --system --uid 10001 --home-dir /data --shell /usr/sbin/nologin sampo \
 && mkdir -p /data \
 && chown sampo:sampo /data \
 && chmod 700 /data

USER sampo

EXPOSE 8080
VOLUME ["/data"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python3 -c "import urllib.request as u,sys; o=u.build_opener(u.ProxyHandler({})); sys.exit(0 if o.open('http://127.0.0.1:8080/api/v1/health', timeout=4).status == 200 else 1)"

ENTRYPOINT ["sh", "/opt/sampo/entrypoint.sh"]
