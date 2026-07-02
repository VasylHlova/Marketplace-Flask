# Marketplace Flask App (tech1)

This is a Flask project template featuring async SQLite, JWT auth, Alembic, and a clean layered architecture. The application is integrated with various services including Redis, Celery, Elasticsearch, MinIO, and a complete monitoring stack (Grafana, Prometheus, Loki).

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

## Configuration

Before running the application, you need to set up your environment variables. Create a `.env` file in the root directory of the project.

Here is how your `.env` file should look:

```env
# Flask configuration
SECRET_KEY=db2bfc7fd7eb834ae7836320739c0eb6a73a787a6223b4cfaf0adcb801e267a6

# MinIO (Object Storage) credentials
MINIO_ROOT_USER=admin
MINIO_ROOT_PASSWORD=password

# Grafana Admin credentials
GF_SECURITY_ADMIN_USER=admin
GF_SECURITY_ADMIN_PASSWORD=password 

# Service Connections
REDIS_HOST=redis
ELASTIC_SEARCH_URL=http://elastic_seach:9200
MINIO_URL=http://minio:9000
```

*Note: Make sure to change passwords and secret keys in a production environment.*

## Running the Application

The entire application stack is containerized and can be started using Docker Compose.

1. Ensure your `.env` file is in place.
2. Build and start the services in detached mode:

```bash
docker compose up -d
```

3. If you want to view the logs, you can run:

```bash
docker compose logs -f
```

4. To stop the application:

```bash
docker compose down
```

## Available Services

Once the application is up and running, you can access the following services:

- **Flask API**: [http://localhost:8000](http://localhost:8000)
- **MinIO Console**: [http://localhost:9001](http://localhost:9001) (API is on `9000`)
- **Elasticsearch**: [http://localhost:9200](http://localhost:9200)
- **Grafana**: [http://localhost:3000](http://localhost:3000)
- **Prometheus**: [http://localhost:9090](http://localhost:9090)

## Development

The Flask service in `compose.yaml` is configured with `develop.watch`, which means changes to the `app` directory will be automatically synced to the container, and modifying `pyproject.toml` or `uv.lock` will trigger a rebuild of the container.
