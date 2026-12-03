# ==============================
FROM helsinki.azurecr.io/ubi9/python-312-gdal AS appbase
# ==============================

ENV STATIC_ROOT=/srv/app/static
ENV TZ="Europe/Helsinki"

WORKDIR /app
USER root

COPY requirements.txt .

RUN dnf install -y \
    nmap-ncat \
    gettext \
    postgresql \
    libpq-devel \
    python3-devel \
    && pip install -U pip setuptools wheel \
    && pip install --no-cache-dir -r requirements.txt \
    && mkdir -p /srv/app/static \
    && dnf clean all

ENTRYPOINT ["./docker-entrypoint.sh"]
EXPOSE 8000/tcp

# ==============================
FROM appbase AS development
# ==============================

ENV DEV_SERVER=True

COPY requirements-dev.txt .
RUN pip install --no-cache-dir -r requirements-dev.txt

COPY . .

USER default

# ==============================
FROM appbase AS production
# ==============================
COPY . .

RUN export SECRET_KEY="only-used-for-collectstatic" \
    DATABASE_URL="sqlite:///" \
    TALPA_WEBHOOK_API_KEY="build-only-not-a-secret" && \
    python manage.py collectstatic --noinput && \
    python manage.py compilemessages

USER default
