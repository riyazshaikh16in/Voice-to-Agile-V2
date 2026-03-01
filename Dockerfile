# Voice-to-Agile MVP — Dockerfile
# =================================
# Multi-stage build for Streamlit deployment.
#
# Build:  docker build -t voice-to-agile .
# Run:    docker run -p 8501:8501 --env-file .env voice-to-agile
#
# Version: 2.1.0

FROM python:3.11.9-slim AS base

# System dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home appuser
WORKDIR /app

# Install Python dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create data directories
RUN mkdir -p data/knowledge_base data/chroma_db data/eval_reports \
    && chown -R appuser:appuser /app

# Switch to non-root
USER appuser

# Streamlit configuration
ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_BROWSER_GATHER_USAGE_STATS=false

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Expose Streamlit port
EXPOSE 8501

# Entry point: build RAG index then launch UI
CMD ["sh", "-c", "python main.py index && streamlit run ui/app.py"]
