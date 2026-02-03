# Millennium BCP Open Banking API Integration

## Portal
- Developer: https://developer.millenniumbcp.pt/
- Docs: PSD2 compliant (STET standard)

## Endpoints Esperados
- `/accounts` - Listar contas
- `/accounts/{id}/balances` - Saldos
- `/accounts/{id}/transactions` - Transações

## Credenciais
Guardadas em: `~/clawd/.env.secrets.millennium`

## Uso
```bash
python3 millennium.py accounts
python3 millennium.py balance <account_id>
python3 millennium.py transactions <account_id> [days]
```
