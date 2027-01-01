FROM python:3.14-slim

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AGENDA_REQUIRE_VOLUME=1

COPY web/requirements.txt web/requirements.txt
RUN python -m pip install --no-cache-dir -r web/requirements.txt "waitress>=3.0.2,<4"

COPY agenda_maba.py ./
COPY web/__init__.py web/app.py web/model.py ./web/
COPY web/static/ ./web/static/
COPY web/templates/ ./web/templates/

CMD ["sh", "-c", "exec waitress-serve --host=0.0.0.0 --port=${PORT:-8080} --max-request-body-size=16384 --call web.app:create_app"]
