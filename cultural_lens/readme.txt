## Local Development

This project uses a production-style Docker configuration (Gunicorn + UNIX socket).

For local development, `docker-compose.override.yml` exposes the application on
`http://localhost:8000` using Django’s development server.

```bash
docker compose up --build