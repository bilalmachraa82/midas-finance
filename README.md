# 💰 MIDAS - Money Intelligence & Digital Awareness System

> Sistema de gestão financeira pessoal com OCR de recibos, classificação automática e coaching financeiro.

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-336791.svg)](https://postgresql.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 🎯 Funcionalidades

- **📸 OCR de Recibos** - Extrai dados automaticamente de fotos de recibos (Gemini Vision)
- **🏷️ Classificação Automática** - Aprende com as tuas correcções
- **📊 Analytics** - Resumos mensais, por categoria, tendências
- **🧠 Coaching Financeiro** - Alertas, desafios e insights baseados em Harv Eker, Kiyosaki e Robbins
- **🔗 Clawdbot Integration** - Skill para usar via Telegram/WhatsApp

## 🚀 Quick Start

### 1. Requisitos

```bash
# Python 3.9+
python3 --version

# PostgreSQL (Neon recomendado para cloud)
# https://neon.tech
```

### 2. Instalação

```bash
# Clonar repositório
git clone https://github.com/bilalmachraa82/midas-finance.git
cd midas-finance

# Instalar dependências
pip install -r requirements.txt

# Copiar exemplo de configuração
cp .env.example .env
# Editar .env com as tuas credenciais
```

### 3. Setup da Base de Dados

```bash
# Executar schema no Neon/PostgreSQL
psql $MIDAS_DATABASE_URL -f sql/schema.sql
```

### 4. Testar OCR

```bash
# Processar um recibo
python scripts/midas-ocr.py /path/to/receipt.jpg
```

## 📁 Estrutura

```
midas-finance/
├── src/midas/           # Módulo Python principal
│   ├── __init__.py
│   ├── ocr.py          # Processamento de imagens
│   ├── db.py           # Operações de base de dados
│   └── queries.py      # Consultas e analytics
├── scripts/             # Scripts CLI standalone
│   ├── midas-ocr.py    # OCR de recibos
│   ├── midas-save.py   # Guardar transação
│   └── midas-query.py  # Consultas
├── sql/                 # Schema e migrations
│   └── schema.sql
├── clawdbot/           # Skill para Clawdbot
│   └── SKILL.md
└── docs/               # Documentação adicional
```

## 🔧 Configuração

### Variáveis de Ambiente

```bash
# API do Google Gemini (para OCR)
GEMINI_API_KEY=your-gemini-api-key

# Base de dados PostgreSQL
MIDAS_DATABASE_URL=postgresql://user:pass@host/db?sslmode=require
```

### Categorias Pré-definidas

O sistema vem com 23 categorias standard:

| Categoria | Ícone | Tipo |
|-----------|-------|------|
| Alimentação | 🍽️ | expense |
| Supermercado | 🛒 | expense |
| Transportes | 🚗 | expense |
| Salário | 💼 | income |
| ... | ... | ... |

Ver `sql/schema.sql` para lista completa.

## 💡 Uso

### Via CLI

```bash
# Processar recibo
python scripts/midas-ocr.py foto-recibo.jpg

# Guardar transação
python scripts/midas-save.py '{"merchant": "Continente", "total": 45.50, "date": "2026-01-30"}'

# Resumo do mês
python scripts/midas-query.py month_summary

# Últimas 10 transações
python scripts/midas-query.py last 10

# Gastos em alimentação
python scripts/midas-query.py category alimentação
```

### Via Clawdbot

```
# Enviar foto de recibo → MIDAS processa automaticamente

# Comandos de texto:
"Quanto gastei este mês?"
"Mostra as últimas transações"
"Quanto gastei em alimentação?"
```

## 🧠 Filosofia MIDAS

MIDAS não é só um tracker. É um **coach financeiro** baseado em:

- **Harv Eker** - "Secrets of the Millionaire Mind"
- **Robert Kiyosaki** - "Rich Dad Poor Dad"  
- **Tony Robbins** - "Money: Master the Game"

### Personalidade

- **Directo** - Diz a verdade sobre os teus gastos
- **Desafiador** - Questiona compras desnecessárias
- **Celebrador** - Reconhece vitórias de poupança
- **Educador** - Partilha princípios de wealth building

## 📈 Roadmap

- [x] OCR de recibos com Gemini
- [x] Base de dados Neon
- [x] Classificação automática
- [x] Skill Clawdbot básica
- [ ] Integração extratos bancários (Millennium/Revolut)
- [ ] Alertas de budget
- [ ] Relatórios quinzenais automáticos
- [ ] Goals e desafios de poupança
- [ ] Multi-currency support

## 🤝 Contribuir

Pull requests são bem-vindos! Para mudanças grandes, abre primeiro uma issue.

## 📄 Licença

MIT - ver [LICENSE](LICENSE)

---

**Criado por [Bilal Machraa](https://github.com/bilalmachraa82) com [AiParaTi](https://aiparati.pt)**
