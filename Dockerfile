# Minimal container image. No pip install needed — standard library only.
FROM python:3.12-slim

WORKDIR /app
COPY . .

ENV PORT=8080
EXPOSE 8080

# Basic container healthcheck hitting the service's own endpoint.
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://localhost:8080/api/health').status==200 else 1)"

CMD ["python", "-m", "app.server"]
