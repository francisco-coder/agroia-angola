FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    AGROIA_UI_HOST=0.0.0.0 \
    AGROIA_UI_PORT=7860 \
    AGROIA_LLM_PROVIDER=gemini \
    AGROIA_LLM_MODEL=gemini-2.5-flash

RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

WORKDIR /app

RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir "fastapi>=0.115" "uvicorn>=0.30" "pydantic>=2.0" "numpy>=1.24"

COPY --chown=user:user pyproject.toml README.md LICENSE ./
COPY --chown=user:user agroia ./agroia

EXPOSE 7860

CMD ["python", "-m", "agroia.ui"]
