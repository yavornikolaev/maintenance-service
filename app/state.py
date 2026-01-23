import os
import json
from threading import Lock

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE_FILE = os.getenv("STATE_FILE_PATH", os.path.join(BASE_DIR, "config", "clients.json"))

lock = Lock()
def get_client_state(client_id: str):
    """Get current maintenance state for a client"""
    with lock:
        with open(STATE_FILE, 'r') as f:
            data = json.load(f)
            client = data["clients"].get(client_id)
            if not client:
                return None
            return client.get("maintenance_enabled", False)

def set_client_state(client_id: str, enabled: bool):
    """Update maintenance state for a client"""
    with lock:
        with open(STATE_FILE, 'r') as f:
            data = json.load(f)
        
        if client_id in data["clients"]:
            data["clients"][client_id]["maintenance_enabled"] = enabled
            
            with open(STATE_FILE, 'w') as f:
                json.dump(data, f, indent=2)
            
            return True
    return False

def get_client_config(client_id: str):
    """Get full configuration for a client"""
    with open(STATE_FILE, 'r') as f:
        data = json.load(f)
        return data["clients"].get(client_id)

def get_all_clients():
    """Get all clients with their current state"""
    with open(STATE_FILE, 'r') as f:
        return json.load(f)["clients"]