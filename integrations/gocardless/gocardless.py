#!/usr/bin/env python3
"""
GoCardless Bank Account Data API wrapper
Usage: python gocardless.py <command> [args]
Commands:
  banks <country>       - List available banks (e.g., PT for Portugal)
  link <institution_id> - Create authorization link
  accounts              - List connected accounts
  balance <account_id>  - Get account balance
  transactions <account_id> [days] - Get transactions
"""

import os
import sys
import json
import requests
from datetime import datetime, timedelta
from pathlib import Path

# Load secrets
secrets_file = Path.home() / "clawd" / ".env.secrets.gocardless"
if secrets_file.exists():
    for line in secrets_file.read_text().splitlines():
        if '=' in line and not line.startswith('#'):
            key, val = line.split('=', 1)
            os.environ[key.strip()] = val.strip()

BASE_URL = "https://bankaccountdata.gocardless.com/api/v2"
TOKEN_FILE = Path.home() / "clawd" / "integrations" / "gocardless" / ".tokens.json"

def get_tokens():
    """Get or refresh access token"""
    secret_id = os.environ.get("GOCARDLESS_SECRET_ID")
    secret_key = os.environ.get("GOCARDLESS_SECRET_KEY")
    
    if not secret_id or not secret_key:
        print("❌ Missing GOCARDLESS_SECRET_ID or GOCARDLESS_SECRET_KEY")
        print("   Run: cat >> ~/clawd/.env.secrets.gocardless")
        sys.exit(1)
    
    # Check for cached tokens
    if TOKEN_FILE.exists():
        tokens = json.loads(TOKEN_FILE.read_text())
        expires = datetime.fromisoformat(tokens.get("access_expires_at", "2000-01-01"))
        if expires > datetime.now() + timedelta(minutes=5):
            return tokens["access"]
        
        # Try refresh
        if "refresh" in tokens:
            resp = requests.post(f"{BASE_URL}/token/refresh/", json={"refresh": tokens["refresh"]})
            if resp.status_code == 200:
                data = resp.json()
                tokens["access"] = data["access"]
                tokens["access_expires_at"] = (datetime.now() + timedelta(seconds=data["access_expires"])).isoformat()
                TOKEN_FILE.write_text(json.dumps(tokens))
                return tokens["access"]
    
    # Get new tokens
    resp = requests.post(f"{BASE_URL}/token/new/", json={"secret_id": secret_id, "secret_key": secret_key})
    if resp.status_code != 200:
        print(f"❌ Token error: {resp.text}")
        sys.exit(1)
    
    data = resp.json()
    tokens = {
        "access": data["access"],
        "refresh": data["refresh"],
        "access_expires_at": (datetime.now() + timedelta(seconds=data.get("access_expires", 86400))).isoformat()
    }
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(json.dumps(tokens))
    return tokens["access"]

def api_get(endpoint):
    token = get_tokens()
    resp = requests.get(f"{BASE_URL}{endpoint}", headers={"Authorization": f"Bearer {token}"})
    return resp.json()

def api_post(endpoint, data):
    token = get_tokens()
    resp = requests.post(f"{BASE_URL}{endpoint}", json=data, headers={"Authorization": f"Bearer {token}"})
    return resp.json()

def list_banks(country="PT"):
    """List available banks for a country"""
    banks = api_get(f"/institutions/?country={country}")
    print(f"\n🏦 Bancos disponíveis em {country}:\n")
    for bank in banks:
        print(f"  {bank['name']}")
        print(f"    ID: {bank['id']}")
        print(f"    Histórico: {bank.get('transaction_total_days', 'N/A')} dias")
        print()
    return banks

def create_link(institution_id, redirect="https://localhost:8080/callback"):
    """Create authorization link for a bank"""
    data = {
        "institution_id": institution_id,
        "redirect": redirect,
        "reference": f"bilal_{datetime.now().strftime('%Y%m%d%H%M%S')}",
        "user_language": "PT"
    }
    result = api_post("/requisitions/", data)
    if "link" in result:
        print(f"\n✅ Link criado!")
        print(f"🔗 Abre este link para autorizar: {result['link']}")
        print(f"📝 Requisition ID: {result['id']}")
        
        # Save requisition
        reqs_file = Path.home() / "clawd" / "integrations" / "gocardless" / "requisitions.json"
        reqs = json.loads(reqs_file.read_text()) if reqs_file.exists() else []
        reqs.append({"id": result["id"], "institution": institution_id, "created": datetime.now().isoformat()})
        reqs_file.write_text(json.dumps(reqs, indent=2))
    else:
        print(f"❌ Erro: {result}")
    return result

def list_accounts():
    """List all connected accounts"""
    reqs_file = Path.home() / "clawd" / "integrations" / "gocardless" / "requisitions.json"
    if not reqs_file.exists():
        print("❌ Nenhuma requisição encontrada. Cria um link primeiro.")
        return []
    
    reqs = json.loads(reqs_file.read_text())
    all_accounts = []
    
    for req in reqs:
        data = api_get(f"/requisitions/{req['id']}/")
        if data.get("accounts"):
            print(f"\n🏦 {req['institution']}:")
            for acc_id in data["accounts"]:
                acc = api_get(f"/accounts/{acc_id}/")
                print(f"  Account: {acc_id}")
                all_accounts.append(acc_id)
    
    return all_accounts

def get_balance(account_id):
    """Get account balance"""
    data = api_get(f"/accounts/{account_id}/balances/")
    print(f"\n💰 Saldo:")
    for bal in data.get("balances", []):
        print(f"  {bal['balanceAmount']['amount']} {bal['balanceAmount']['currency']} ({bal['balanceType']})")
    return data

def get_transactions(account_id, days=30):
    """Get account transactions"""
    date_from = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    data = api_get(f"/accounts/{account_id}/transactions/?date_from={date_from}")
    
    print(f"\n📊 Transações (últimos {days} dias):\n")
    for tx in data.get("transactions", {}).get("booked", [])[:20]:
        amount = tx["transactionAmount"]
        date = tx.get("bookingDate", "N/A")
        desc = tx.get("remittanceInformationUnstructured", tx.get("creditorName", "N/A"))
        print(f"  {date} | {amount['amount']:>10} {amount['currency']} | {desc[:50]}")
    
    return data

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(0)
    
    cmd = sys.argv[1]
    
    if cmd == "banks":
        country = sys.argv[2] if len(sys.argv) > 2 else "PT"
        list_banks(country)
    elif cmd == "link":
        if len(sys.argv) < 3:
            print("Usage: gocardless.py link <institution_id>")
            sys.exit(1)
        create_link(sys.argv[2])
    elif cmd == "accounts":
        list_accounts()
    elif cmd == "balance":
        if len(sys.argv) < 3:
            print("Usage: gocardless.py balance <account_id>")
            sys.exit(1)
        get_balance(sys.argv[2])
    elif cmd == "transactions":
        if len(sys.argv) < 3:
            print("Usage: gocardless.py transactions <account_id> [days]")
            sys.exit(1)
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 30
        get_transactions(sys.argv[2], days)
    else:
        print(f"Unknown command: {cmd}")
        print(__doc__)
