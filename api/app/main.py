from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
import httpx
import logging
import os
from .config import *
from .state import get_client_state, set_client_state, get_all_clients, get_client_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Maintenance Microservice - Multi-Infrastructure")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock Toggle: Set MOCK_PIPELINE=true in .env to test without hitting GitLab
MOCK_PIPELINE = os.getenv("MOCK_PIPELINE", "false").lower() == "true"

async def trigger_gitlab_pipeline(project_id: str, trigger_token: str, variables: dict):
    """
    Generic helper to trigger a GitLab pipeline via the API.
    Used by both NGINX and K8S trigger functions.
    """
    if MOCK_PIPELINE:
        logger.info(f"MOCK MODE: Triggering pipeline for Project {project_id} with variables: {variables}")
        return {
            "id": f"mock-{variables.get('TYPE', 'infra')}-pipeline",
            "web_url": f"{GITLAB_URL}/mock/pipeline/123",
            "status": "pending"
        }

    url = f"{GITLAB_URL}/api/v4/projects/{project_id}/trigger/pipeline"
    
    # Format standard variables into the 'variables[KEY]' format required by GitLab Trigger API
    data = {
        "token": trigger_token,
        "ref": GITLAB_REF,
        **{f"variables[{k}]": v for k, v in variables.items() if v is not None}
    }
    
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.post(url, data=data, timeout=30)
            resp.raise_for_status()
            result = resp.json()
            logger.info(f"Pipeline triggered successfully: {result.get('id')}")
            return result
        except httpx.HTTPError as e:
            logger.error(f"GitLab API error for project {project_id}: {e}")
            # Raise exception to prevent state update on failure
            raise HTTPException(status_code=502, detail=f"Infrastructure trigger failed: {str(e)}")

async def trigger_nginx_pipeline(client_id: str, action: str, client_data: dict):
    """Trigger pipeline for NGINX-based maintenance (modifies nginx config)"""
    variables = {
        "CLIENT_ID": client_id,
        "ACTION": action,
        "DOMAIN": client_data["domain"],
        "CONFIG_FILE": client_data.get("config_file"),
        "CONFIG_PATH": client_data["config_path"],
        "TYPE": "nginx",
    }
    return await trigger_gitlab_pipeline(EDGE_CONFIG_PROJECT_ID, EDGE_CONFIG_TRIGGER_TOKEN, variables)

async def trigger_k8s_pipeline(client_id: str, action: str, client_data: dict):
    """Trigger pipeline for K8S-based maintenance (modifies Ingress annotations)"""
    variables = {
        "CLIENT_ID": client_id,
        "ACTION": action,
        "DOMAIN": client_data["domain"],
        "CONFIG_FILE": client_data.get("config_file"),
        "CONFIG_PATH": client_data["config_path"],
        "NAMESPACE": client_data.get("namespace", "default"),
        "TYPE": "k8s",
    }
    return await trigger_gitlab_pipeline(K8S_CONFIG_PROJECT_ID, K8S_CONFIG_TRIGGER_TOKEN, variables)

async def trigger_pipeline(client_id: str, action: str, client_data: dict):
    """Router to select the correct trigger logic based on client type"""
    client_type = client_data.get("type", "nginx")
    if client_type == "nginx":
        return await trigger_nginx_pipeline(client_id, action, client_data)
    elif client_type == "k8s":
        return await trigger_k8s_pipeline(client_id, action, client_data)
    else:
        raise ValueError(f"Unknown client type: {client_type}")

@app.get("/health")
async def health():
    return {"status": "ok", "service": "maintenance-api", "mock_mode": MOCK_PIPELINE}

@app.get("/maintenance/status")
async def get_status(x_platform_site: str = Header(..., alias="X-Platform-Site")):
    """Retrieves current maintenance state for a client"""
    client_id = x_platform_site
    client_config = get_client_config(client_id)
    
    if not client_config:
        raise HTTPException(404, f"Client {client_id} not found")
    
    is_enabled = get_client_state(client_id)
    return {
        "client_id": client_id,
        "domain": client_config["domain"],
        "type": client_config["type"],
        "maintenance_enabled": is_enabled,
        "status": "enabled" if is_enabled else "disabled"
    }

@app.post("/maintenance/enable")
async def enable_maintenance(x_platform_site: str = Header(..., alias="X-Platform-Site")):
    """Enables maintenance mode for a specific client"""
    client_id = x_platform_site
    client_config = get_client_config(client_id)
    
    if not client_config:
        raise HTTPException(404, f"Client {client_id} not found")
    
    if get_client_state(client_id):
        return {"status": "already_enabled", "message": f"Maintenance is already active for {client_id}"}
    
    # 1. Trigger the infrastructure change first
    result = await trigger_pipeline(client_id, "enable", client_config)
    
    # 2. Update local state only if the trigger succeeded
    set_client_state(client_id, True)
    
    return {
        "client_id": client_id,
        "domain": client_config["domain"],
        "action": "enable",
        "status": "triggered",
        "pipeline_id": result.get("id"),
        "pipeline_url": result.get("web_url"),
        "message": f"Maintenance enabled and pipeline triggered for {client_id}."
    }

@app.post("/maintenance/disable")
async def disable_maintenance(x_platform_site: str = Header(..., alias="X-Platform-Site")):
    """Disables maintenance mode for a specific client"""
    client_id = x_platform_site
    client_config = get_client_config(client_id)
    
    if not client_config:
        raise HTTPException(404, f"Client {client_id} not found")
    
    if not get_client_state(client_id):
        return {"status": "already_disabled", "message": f"Maintenance is already inactive for {client_id}"}
    
    # 1. Trigger the infrastructure change first
    result = await trigger_pipeline(client_id, "disable", client_config)
    
    # 2. Update local state only if the trigger succeeded
    set_client_state(client_id, False)
    
    return {
        "client_id": client_id,
        "domain": client_config["domain"],
        "action": "disable",
        "status": "triggered",
        "pipeline_id": result.get("id"),
        "pipeline_url": result.get("web_url"),
        "message": f"Maintenance disabling initiated for {client_id}."
    }

@app.get("/maintenance/list")
async def list_all():
    """Returns a list of all configured clients and their current maintenance status"""
    clients = get_all_clients()
    return {
        "total": len(clients),
        "clients": [
            {
                "client_id": cid,
                "name": data["name"],
                "domain": data["domain"],
                "type": data.get("type", "nginx"),
                "maintenance_enabled": get_client_state(cid)
            }
            for cid, data in clients.items()
        ]
    }