FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/

# Arquivos copiados de um contexto Windows podem chegar como executáveis.
RUN find src tests -type f -exec chmod 644 {} + \
    && useradd --create-home app \
    && chown app:app /app \
    && install -d -o app -g app /app/instance

USER app
CMD ["python", "-m", "flask", "--app", "src.app:criar_app", "run", "--host", "0.0.0.0"]
