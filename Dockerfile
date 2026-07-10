FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080
ENV WISSAI_PROJECT_ROOT=/app

WORKDIR /app

RUN useradd --create-home --uid 10001 wissai

COPY pyproject.toml README.md requirements.txt ./
COPY src ./src
COPY backend ./backend
COPY app ./app
COPY scripts ./scripts
COPY docs ./docs
COPY Data/sample ./Data/sample

RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir .

USER wissai

EXPOSE 8080

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8080"]
