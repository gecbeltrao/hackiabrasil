FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt requirements-dev.txt ./
RUN pip install -r requirements-dev.txt

COPY . .

EXPOSE 8000
# --host :: aceita IPv4 e IPv6 (celular no hotspot só IPv6 também alcança)
CMD ["uvicorn", "main:app", "--host", "::", "--port", "8000"]
