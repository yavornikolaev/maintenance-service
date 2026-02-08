# Maintenance Service

The Maintenance API service provides endpoints to enable/disable maintenance mode for different platforms. When maintenance is enabled, GitLab CI pipelines are triggered to update the nginx/ingress configurations using Kustomize, redirecting traffic to the appropriate maintenance pages hosted by the Maintenance service.

## Pipeline Schema

The maintenance service consists of an API component and static HTML pages for different clients use dynamic header X-platform-Site $ for each client. The full pipeline works as follows:

```
Maintenance API Service
        ↓
    GitLab CI
        ↓
Nginx/Ingress Configuration
    (via Kustomize)
        ↓
Maintenance Service
(Static HTML for clients)
```

### Key Features and Workflow

- **API Endpoints**:
    - `GET /maintenance/health`: Basic health check.
    - `GET /maintenance/status`: Retrieves the current maintenance status for a client.
    - `POST /maintenance/enable`: Enables maintenance mode for a client.
    - `POST /maintenance/disable`: Disables maintenance mode for a client.
    - `GET /maintenance/list`: Lists all clients and their maintenance statuses.
- **Maintenance Flow**:
    1. The API updates its internal state for the client.
    2. It triggers a GitLab CI/CD pipeline via the GitLab API, passing variables like client ID, action (enable/disable), domain, and nginx config details.
    3. The pipeline clones an "nginx-configuration" repository, modifies the client's nginx configuration file (e.g., adding/removing a maintenance block), commits/pushes changes, and triggers an Ansible playbook.
    4. Ansible deploys the updated nginx config and restarts the service, effectively putting the site into/out of maintenance mode (likely serving a static maintenance page).
- **Client Management**: Clients are configured with details like domain and nginx config paths. The service supports multiple clients and tracks their states.
- **Integration**: Relies on GitLab for CI/CD automation, Ansible for deployment (aligning with the monorepo's `nginx-configurations` and `ansible` components), and nginx for web serving.

## Updated Project Structure

```
maintenance-service/develop branch
├── docker-compose.yml
├── .env
├── test.py
│
└── api/
    ├── Dockerfile
    ├── requirements.txt
    ├── config/
    │   └── clients.json          
    └── app/
        ├── __init__.py
        ├── main.py
        ├── config.py
        └── state.py
```

### Technology Stack

- **Backend**: FastAPI (Python async web framework) with uvicorn server.
- **HTTP Client**: httpx for asynchronous requests to GitLab API.
- **Dependencies**: Minimal, as listed in api/requirements.txt (FastAPI, uvicorn, httpx...).
- **Configuration**: Environment variables for GitLab settings (URL, tokens, project ID, ref). Client configs are likely loaded from a JSON file or similar (e.g., [clients.json] if present).
- **State Management**: Internal state tracking (enabled/disabled per client), handled in api/app/state.py.
- **Containerization**: Dockerized with a multi-stage Dockerfile for the API. Includes a `docker-compose.yml` for local development/testing.
- **Static Assets**: An `html/` which is maintenanace-service branch in same project folder with `default.conf` for serving maintenance pages, and an `html/` folder (likely for static HTML content during maintenance).

## Build and Run

```bash
# Build containers
docker-compose build

# Start services
docker-compose up -d

# Check logs
docker-compose logs -f api

# Check health
curl http://localhost:8000/api/maintenance/health
```

## Access Swagger UI

```bash
# Open in browser
open http://localhost:8000/api/maintenance/docs
```

## 🧪 Test Commands

```bash
# Health check
curl http://localhost:8000/api/maintenance/health

# List all clients
curl http://localhost:8000/api/maintenance/list

# Enable maintenance
curl -X POST http://localhost:8000/api/maintenance/enable \
  -H "X-Platform-Site: ELBG"

# Check status
curl http://localhost:8000/api/maintenance/status \
  -H "X-Platform-Site: ELBG"

# Disable maintenance
curl -X POST http://localhost:8000/api/maintenance/disable \
  -H "X-Platform-Site: ELBG"
```

Example output for enable:
```
INFO:app.main:MOCK MODE: Triggering pipeline for Project 32 with variables: {'CLIENT_ID': 'ELBG', 'ACTION': 'enable', 'DOMAIN': 'elbg.example.com', 'CONFIG_FILE': 'elbg.conf', 'CONFIG_PATH': 'nginx/elbg.conf', 'TYPE': 'nginx'}
INFO:     172.21.0.1:44928 - "POST /maintenance/enable HTTP/1.1" 200 OK
```

Example output for status:
```json
{"client_id":"ELBG","domain":"elbg.example.com","type":"nginx","maintenance_enabled":false,"status":"disabled"}
```
