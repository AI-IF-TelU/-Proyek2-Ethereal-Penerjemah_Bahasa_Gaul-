FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/tmp/huggingface \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    PORT=7860

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-space.txt /app/requirements-space.txt
RUN pip install --no-cache-dir -r /app/requirements-space.txt && \
    pip install --no-cache-dir \
      --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu \
      llama-cpp-python || true

COPY src /app/src
COPY prompts /app/prompts
COPY data/lexicon /app/data/lexicon
COPY reports/eval_predictions.csv /app/reports/eval_predictions.csv
COPY reports/hybrid_ablation_metrics.json /app/reports/hybrid_ablation_metrics.json
COPY start.sh /app/start.sh

RUN sed -i 's/\r$//' /app/start.sh && \
    chmod +x /app/start.sh && \
    useradd -m -u 1000 user && \
    chown -R user:user /app

USER user

EXPOSE 7860

CMD ["/app/start.sh"]
