# MIDAS Setup Guide

## Pré-requisitos

- Python 3.9+
- Conta Neon (gratuita) para PostgreSQL
- API key do Google Gemini

## 1. Obter API Keys

### Google Gemini (OCR)

1. Ir a https://aistudio.google.com/app/apikey
2. Criar nova API key
3. Guardar em `.env` como `GEMINI_API_KEY`

### Neon Database

1. Ir a https://neon.tech
2. Criar conta gratuita
3. Criar projecto "midas-finance"
4. Copiar connection string
5. Guardar em `.env` como `MIDAS_DATABASE_URL`

## 2. Instalação

```bash
# Clonar repositório
git clone https://github.com/bilalmachraa82/midas-finance.git
cd midas-finance

# Criar virtual environment (recomendado)
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt

# Configurar variáveis de ambiente
cp .env.example .env
nano .env  # Editar com as tuas credenciais
```

## 3. Setup da Base de Dados

```bash
# Carregar variáveis de ambiente
source .env

# Executar schema
psql "$MIDAS_DATABASE_URL" -f sql/schema.sql
```

Ou via Neon Console:
1. Ir a Dashboard → SQL Editor
2. Copiar conteúdo de `sql/schema.sql`
3. Executar

## 4. Testar Instalação

```bash
# Testar OCR (precisas de uma foto de recibo)
python scripts/midas-ocr.py ~/Downloads/recibo.jpg

# Testar conexão à BD
python scripts/midas-query.py month_summary
```

## 5. Integração com Clawdbot

### Opção A: Instalar como Skill

```bash
# Copiar skill para Clawdbot
cp -r clawdbot/SKILL.md ~/.clawdbot/skills/midas/
```

### Opção B: Via ClawdHub (quando disponível)

```bash
clawdhub install midas
```

### Configurar variáveis

Adicionar ao ficheiro de secrets do Clawdbot:

```bash
# ~/.clawdbot/.env ou ~/clawd/.env.secrets
GEMINI_API_KEY=...
MIDAS_DATABASE_URL=...
```

## Troubleshooting

### "GEMINI_API_KEY não encontrada"

Verificar que a variável está definida:
```bash
echo $GEMINI_API_KEY
# ou
grep GEMINI ~/.env
```

### "connection refused" para PostgreSQL

1. Verificar que o Neon project está activo
2. Verificar connection string inclui `?sslmode=require`
3. Testar conexão: `psql "$MIDAS_DATABASE_URL" -c "SELECT 1"`

### Erro de categorias

Se as categorias default não foram criadas:
```bash
psql "$MIDAS_DATABASE_URL" -f sql/schema.sql
```

## Próximos Passos

1. Processar alguns recibos para testar
2. Configurar budgets via SQL
3. Criar regras de aprendizagem personalizadas
