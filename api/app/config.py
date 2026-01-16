import os

# General GitLab Settings
GITLAB_URL = os.getenv("GITLAB_URL", "")
GITLAB_TOKEN = os.getenv("GITLAB_TOKEN", "")
GITLAB_REF = os.getenv("GITLAB_REF", "main")

# Edge Config (nginx) - Mapped to match your .env keys
EDGE_CONFIG_PROJECT_ID = os.getenv("GITLAB_PROJECT_ID", "")
EDGE_CONFIG_TRIGGER_TOKEN = os.getenv("GITLAB_TRIGGER_TOKEN", "")

# K8s Config (ingress) - These already match your .env
K8S_CONFIG_PROJECT_ID = os.getenv("K8S_CONFIG_PROJECT_ID", "")
K8S_CONFIG_TRIGGER_TOKEN = os.getenv("K8S_CONFIG_TRIGGER_TOKEN", "")