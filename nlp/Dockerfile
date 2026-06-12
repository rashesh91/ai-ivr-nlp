FROM python:3.11-slim
WORKDIR /app
COPY nlp/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY nlp/app/ app/
COPY dashboard/ /dashboard
ENV STATIC_DIR=/dashboard
EXPOSE 8080
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
