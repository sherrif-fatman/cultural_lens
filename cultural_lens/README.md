Cultural Lens – Management Services Scheduling Platform

A Dockerised Django web application built to support a management services business, featuring a custom-built calendar and appointment scheduling system.

The application is designed as a production-ready system, using PostgreSQL for persistence, Gunicorn for application serving, and Docker for consistent deployment across environments.

✨ Key Features

Custom calendar and appointment scheduling

Create, view, and manage appointments

Prevent scheduling conflicts

Support for time-based availability rules

Business-focused management workflows

Centralised appointment management

Admin-friendly interfaces for operational use

Production-ready Django architecture

Gunicorn application server

PostgreSQL database

Environment-based configuration

Dockerised setup

Consistent local and production environments

Service health checks

Separation of concerns between services

🧱 Tech Stack

Backend: Django (Python)

Database: PostgreSQL

Application Server: Gunicorn

Containerisation: Docker & Docker Compose

Frontend: Django templates, Tailwind CSS

Configuration: Environment variables (.env)

📁 Project Structure (high level)
.
├── config/               # Django project configuration
├── apps/                 # Application modules
├── docker-compose.yml    # Production-style Docker setup
├── docker-compose.override.yml  # Local development overrides
├── Dockerfile
├── requirements.txt
└── manage.py

🚀 Local Development

This project uses a production-style Docker configuration by default (Gunicorn bound to a UNIX socket).

For local development, a docker-compose.override.yml file is used to expose the application on localhost using Django’s development server.

Prerequisites

Docker

Docker Compose

Setup
docker compose up --build


Once running, access the application at:

http://localhost:8000

🔐 Environment Configuration

Environment variables are required to run the application.

A template is provided:

.env.example


Create your own .env file based on this template and populate it with appropriate values.

Note: .env files are intentionally excluded from version control.

🛠 Database & Migrations

Migrations are run automatically when the container starts:

python manage.py migrate


Static files are also collected automatically for production-style setups.

📌 Notes on Deployment

The default configuration is suitable for production use behind a reverse proxy (e.g. Nginx).

Gunicorn is configured to run using a UNIX socket for improved performance and security.

Health checks are defined for both the database and application services.

## Local Development

This project uses a production-style Docker configuration (Gunicorn + UNIX socket).

For local development, `docker-compose.override.yml` exposes the application on
`http://localhost:8000` using Django’s development server.

```bash
docker compose up --build

👤 Author

Matthew Ward

📄 License

Private repository – all rights reserved.