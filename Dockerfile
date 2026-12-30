FROM python:3.11-slim AS model-files
WORKDIR /context
COPY . .
RUN python scripts/restore_release.py

FROM python:3.11-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2
COPY requirements-serve.txt ./
RUN pip install --no-cache-dir -r requirements-serve.txt
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
COPY app/ app/
COPY src/ src/
COPY --from=model-files /context/models/ ./models/
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
