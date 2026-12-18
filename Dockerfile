FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt
COPY scamshield ./scamshield
COPY web ./web
RUN mkdir -p data models && python -m scamshield.train
EXPOSE 8000
CMD ["uvicorn", "scamshield.api:app", "--host", "0.0.0.0", "--port", "8000"]
