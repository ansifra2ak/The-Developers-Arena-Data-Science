# Deployment
Local Docker Compose: `docker compose up --build`; stop `docker compose down`. Training runs once per invocation before serving, with shared output mounts. Run the benchmark after services are healthy. For cloud, publish trusted images, use read-only versioned artifacts, persistent metrics and an authenticated reverse proxy. Cloud deployment is not included or claimed.
