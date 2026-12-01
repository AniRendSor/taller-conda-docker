FROM python:3.12-slim
WORKDIR /app
COPY scripts/resumen.py /app/resumen.py
ENTRYPOINT ["python", "/app/resumen.py"]
