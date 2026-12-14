FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app.py config.py ./
COPY routes/ routes/
COPY services/ services/
COPY templates/ templates/
COPY static/ static/

RUN useradd --create-home --uid 1000 appuser \
    && mkdir -p shared_photos \
    && chown appuser:appuser shared_photos
USER appuser

EXPOSE 5000

CMD ["python", "app.py"]
