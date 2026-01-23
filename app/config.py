import os
from dotenv import load_dotenv

# Load the variables from the .env file
load_dotenv()

# General GitLab Settings
GITLAB_URL = os.getenv("GITLAB_URL", "https://gitlab.com")
GITLAB_TOKEN = os.getenv("GITLAB_TOKEN", "")
GITLAB_REF = os.getenv("GITLAB_REF", "develop")

# K8s Config (Project 4) - Matches your .env exactly
K8S_CONFIG_PROJECT_ID = os.getenv("K8S_CONFIG_PROJECT_ID", "")
K8S_CONFIG_TRIGGER_TOKEN = os.getenv("K8S_CONFIG_TRIGGER_TOKEN", "")

# Edge Config (Nginx) - Map these to whatever you name them in .env
EDGE_CONFIG_PROJECT_ID = os.getenv("EDGE_CONFIG_PROJECT_ID", "")
EDGE_CONFIG_TRIGGER_TOKEN = os.getenv("EDGE_CONFIG_TRIGGER_TOKEN", "")

# Mock Mode Toggle
MOCK_PIPELINE = os.getenv("MOCK_PIPELINE", "false").lower() == "true"