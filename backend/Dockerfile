FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir .

ENV AEGIS_DB_PATH=/data/aegis.db
EXPOSE 8000
CMD ["uvicorn", "aegis.main:app", "--host", "0.0.0.0", "--port", "8000"]

