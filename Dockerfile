FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libgl1 \
    libglib2.0-0 \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY style_packs ./style_packs
COPY src ./src

RUN pip install --no-cache-dir -e .

EXPOSE 8787
CMD ["framecast", "studio", "--host", "0.0.0.0", "--port", "8787"]
