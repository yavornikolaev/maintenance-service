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
    3. The pipeline clones an "edge-config" repository, modifies the client's nginx configuration file (e.g., adding/removing a maintenance block), commits/pushes changes, and triggers an Ansible playbook.
    4. Ansible deploys the updated nginx config and restarts the service, effectively putting the site into/out of maintenance mode (likely serving a static maintenance page).
- **Client Management**: Clients are configured with details like domain and nginx config paths. The service supports multiple clients and tracks their states.
- **Integration**: Relies on GitLab for CI/CD automation, Ansible for deployment (aligning with the monorepo's `nginx-configurations` and `oddstech_ansible` components), and nginx for web serving.

### Technology Stack

- **Backend**: FastAPI (Python async web framework) with uvicorn server.
- **HTTP Client**: httpx for asynchronous requests to GitLab API.
- **Dependencies**: Minimal, as listed in api/requirements.txt (FastAPI, uvicorn, httpx).
- **Configuration**: Environment variables for GitLab settings (URL, tokens, project ID, ref). Client configs are likely loaded from a JSON file or similar (e.g., [clients.json](vscode-file://vscode-app/c:/Users/yavor.ivanov_oddstec/AppData/Local/Programs/Microsoft%20VS%20Code/resources/app/out/vs/code/electron-browser/workbench/workbench.html) if present).
- **State Management**: Internal state tracking (enabled/disabled per client), handled in api/app/state.py.
- **Containerization**: Dockerized with a multi-stage Dockerfile for the API. Includes a `docker-compose.yml` for local development/testing.
- **Static Assets**: An `nginx/` folder with `default.conf` for serving maintenance pages, and an `html/` folder (likely for static HTML content during maintenance).