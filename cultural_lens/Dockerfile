# ---------- builder ----------
    FROM python:3.12-slim AS builder
    RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential curl git nodejs npm \
     && rm -rf /var/lib/apt/lists/*
    
    WORKDIR /app
    
    COPY requirements.txt ./
    RUN pip install --no-cache-dir -r requirements.txt
    
    COPY package*.json ./
    RUN npm install --no-audit --no-fund
    
    COPY . .
    RUN npx tailwindcss -i ./assets/css/input.css -o ./static/css/tailwind.css --minify
    
    # ---------- runtime ----------
    FROM python:3.12-slim
    ENV PYTHONDONTWRITEBYTECODE=1 \
        PYTHONUNBUFFERED=1
    WORKDIR /app
    
    COPY requirements.txt ./
    RUN pip install --no-cache-dir -r requirements.txt
    
    COPY --from=builder /app /app
    
    EXPOSE 8000