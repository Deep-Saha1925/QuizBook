FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app

# Tesseract is a program, not a Python package, so the image needs it installed
RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

# CPU-only PyTorch first (the default download is much larger)
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu

# Install the other packages, skipping the pinned torch line so pip doesn't replace the CPU build
COPY requirements.txt .
RUN grep -v -i '^torch==' requirements.txt > /tmp/requirements.txt \
    && pip install --no-cache-dir -r /tmp/requirements.txt

COPY . .

EXPOSE 8000
# Apply database migrations, then start the API
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]