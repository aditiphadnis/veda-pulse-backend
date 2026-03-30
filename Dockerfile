FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONPATH=/app
# Cloud Run expects the container to listen on 8080
EXPOSE 8080
CMD ["python", "main.py"]