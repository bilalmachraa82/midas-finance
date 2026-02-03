# GoCardless Bank Account Data Integration

## Setup (5 minutos)

### 1. Criar conta GRÁTIS
1. Vai a: https://bankaccountdata.gocardless.com/signup
2. Regista com email
3. Confirma email

### 2. Obter API Keys
1. Login em: https://bankaccountdata.gocardless.com/user-secrets/
2. Clica "Create new secret"
3. Copia: `secret_id` e `secret_key`

### 3. Guardar credenciais
Corre este comando (substitui pelos teus valores):
```bash
cat >> ~/clawd/.env.secrets.gocardless << 'SECRETS'
GOCARDLESS_SECRET_ID=your_secret_id_here
GOCARDLESS_SECRET_KEY=your_secret_key_here
SECRETS
```

### 4. Ligar bancos
Depois de configurar, o Jarvis pode:
- Listar bancos portugueses disponíveis
- Gerar link de autorização para cada banco
- Aceder a saldos e transações

## Bancos suportados em Portugal
- Millennium BCP ✅
- Revolut ✅
- Santander, CGD, BPI, Novo Banco, etc.

## Limites (Plano Grátis)
- 50 conexões de conta
- 90 dias de histórico
- Acesso válido por 90 dias (renovável)
