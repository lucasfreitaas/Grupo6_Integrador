FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt requirements-lock.txt ./
RUN pip install --no-cache-dir -r requirements-lock.txt
COPY app ./app
COPY scripts ./scripts
COPY sql ./sql
RUN useradd -m sistema
USER sistema
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8090"]
