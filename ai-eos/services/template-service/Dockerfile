FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY services/template-service/pyproject.toml ./pyproject.toml
COPY services/template-service/src ./src

RUN pip install --no-cache-dir -e .

EXPOSE 8000

# The codebase imports via the `src.` package prefix, so /app must be on the
# Python path and the ASGI module referenced as src.api.main:app.
ENV PYTHONPATH=/app

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
