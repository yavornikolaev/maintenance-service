#!/usr/bin/env python3
import requests

API = "http://localhost:8000"

def test_client(client_id, client_type):
    print(f"\n{'='*60}")
    print(f"Testing {client_type.upper()} Client: {client_id}")
    print(f"{'='*60}")
    
    headers = {"X-Platform-Site": client_id}
    
    # Enable
    print(f"\n1. Enable maintenance ({client_type})")
    r = requests.post(f"{API}/maintenance/enable", headers=headers)
    result = r.json()
    print(f"   Type: {result.get('type')}")
    print(f"   Pipeline: {result.get('pipeline_url')}")
    
    # Status
    print(f"\n2. Check status")
    r = requests.get(f"{API}/maintenance/status", headers=headers)
    status = r.json()
    print(f"   Enabled: {status['maintenance_enabled']}")
    print(f"   Type: {status['type']}")
    
    # Disable
    print(f"\n3. Disable maintenance")
    r = requests.post(f"{API}/maintenance/disable", headers=headers)
    print(f"   Done")

def main():
    print("="*60)
    print("MULTI-INFRASTRUCTURE MAINTENANCE TEST")
    print("="*60)
    
    # Test NGINX client
    test_client("ELBG", "nginx")
    
    # Test K8S client
    test_client("CLIENT2", "k8s")
    
    # List all
    print(f"\n{'='*60}")
    print("All Clients")
    print(f"{'='*60}")
    r = requests.get(f"{API}/maintenance/list")
    for c in r.json()['clients']:
        status = "ON" if c['maintenance_enabled'] else "OFF"
        print(f"  {c['client_id']:10} ({c['type']:5}) → {status}")
    
    print("\n✅ TEST COMPLETE")

if __name__ == "__main__":
    main()