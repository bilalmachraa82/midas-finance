#!/usr/bin/env python3
"""
Millennium BCP Open Banking API Integration
"""

import os
import sys
import json
import requests
from pathlib import Path
from datetime import datetime, timedelta

# Load secrets
secrets_file = Path.home() / "clawd" / ".env.secrets.millennium"
if secrets_file.exists():
    for line in secrets_file.read_text().splitlines():
        if '=' in line and not line.startswith('#'):
            key, val = line.split('=', 1)
            os.environ[key.strip()] = val.strip()

# API Configuration - will be updated once we have the actual endpoints
BASE_URL = os.environ.get("MILLENNIUM_API_URL", "https://api.millenniumbcp.pt")
CLIENT_ID = os.environ.get("MILLENNIUM_CLIENT_ID", "")
CLIENT_SECRET = os.environ.get("MILLENNIUM_CLIENT_SECRET", "")
API_KEY = os.environ.get("MILLENNIUM_API_KEY", "")

TOKEN_FILE = Path.home() / "clawd" / "projects" / "midas-finance" / "integrations" / "millennium-bcp" / ".tokens.json"

def get_headers():
    """Get API headers with authentication"""
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    
    if API_KEY:
        headers["X-API-Key"] = API_KEY
    
    # Check for OAuth token
    if TOKEN_FILE.exists():
        tokens = json.loads(TOKEN_FILE.read_text())
        if "access_token" in tokens:
            headers["Authorization"] = f"Bearer {tokens['access_token']}"
    
    return headers

def api_get(endpoint):
    """Make GET request to API"""
    url = f"{BASE_URL}{endpoint}"
    print(f"🔄 GET {url}")
    
    try:
        resp = requests.get(url, headers=get_headers(), timeout=30)
        print(f"   Status: {resp.status_code}")
        
        if resp.status_code == 200:
            return resp.json()
        else:
            print(f"❌ Error: {resp.text[:500]}")
            return None
    except Exception as e:
        print(f"❌ Exception: {e}")
        return None

def list_accounts():
    """List all accounts"""
    data = api_get("/accounts")
    if data:
        print("\n🏦 Contas:")
        accounts = data.get("accounts", data.get("data", [data]))
        for acc in accounts if isinstance(accounts, list) else [accounts]:
            print(f"  - {acc}")
    return data

def get_balance(account_id):
    """Get account balance"""
    data = api_get(f"/accounts/{account_id}/balances")
    if data:
        print("\n💰 Saldo:")
        print(json.dumps(data, indent=2))
    return data

def get_transactions(account_id, days=30):
    """Get account transactions"""
    date_from = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    data = api_get(f"/accounts/{account_id}/transactions?dateFrom={date_from}")
    if data:
        print(f"\n📊 Transações (últimos {days} dias):")
        print(json.dumps(data, indent=2)[:2000])
    return data

def test_connection():
    """Test API connection"""
    print("🔍 Testing Millennium BCP API connection...")
    print(f"   BASE_URL: {BASE_URL}")
    print(f"   CLIENT_ID: {CLIENT_ID[:10]}..." if CLIENT_ID else "   CLIENT_ID: Not set")
    print(f"   API_KEY: {API_KEY[:10]}..." if API_KEY else "   API_KEY: Not set")
    
    # Try to get accounts
    list_accounts()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: millennium.py <command> [args]")
        print("Commands: test, accounts, balance <id>, transactions <id> [days]")
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "test":
        test_connection()
    elif cmd == "accounts":
        list_accounts()
    elif cmd == "balance":
        if len(sys.argv) < 3:
            print("Usage: millennium.py balance <account_id>")
            sys.exit(1)
        get_balance(sys.argv[2])
    elif cmd == "transactions":
        if len(sys.argv) < 3:
            print("Usage: millennium.py transactions <account_id> [days]")
            sys.exit(1)
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 30
        get_transactions(sys.argv[2], days)
    else:
        print(f"Unknown command: {cmd}")
