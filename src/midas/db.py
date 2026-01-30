"""
MIDAS DB - Operações de base de dados
"""

import os
from typing import Optional
from datetime import datetime
import psycopg2

def get_db_url() -> Optional[str]:
    """Obtém URL da base de dados."""
    url = os.environ.get("MIDAS_DATABASE_URL")
    if url:
        return url
    
    secrets_paths = [
        os.path.expanduser("~/clawd/.env.secrets"),
        os.path.expanduser("~/.env"),
        ".env"
    ]
    
    for path in secrets_paths:
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    if line.startswith("MIDAS_DATABASE_URL="):
                        return line.split("=", 1)[1].strip()
    
    return None


def get_connection():
    """Obtém conexão à base de dados."""
    db_url = get_db_url()
    if not db_url:
        raise ValueError("MIDAS_DATABASE_URL não encontrada")
    return psycopg2.connect(db_url)


def get_category_id(cur, category_name: str) -> int:
    """
    Obtém ID da categoria, cria se não existir.
    
    Args:
        cur: Cursor da base de dados
        category_name: Nome da categoria
        
    Returns:
        ID da categoria
    """
    cur.execute(
        "SELECT id FROM midas_categories WHERE name ILIKE %s", 
        (f"%{category_name}%",)
    )
    row = cur.fetchone()
    if row:
        return row[0]
    
    # Criar categoria nova
    cur.execute("""
        INSERT INTO midas_categories (name, type, icon) 
        VALUES (%s, 'expense', '📦') 
        RETURNING id
    """, (category_name,))
    return cur.fetchone()[0]


def save_transaction(data: dict) -> dict:
    """
    Guarda transação na base de dados.
    
    Args:
        data: Dicionário com dados da transação
        
    Returns:
        dict com resultado ou erro
    """
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        # Obter categoria
        category_name = data.get("category_suggestion", "Outros")
        category_id = get_category_id(cur, category_name)
        
        # Inserir transação
        cur.execute("""
            INSERT INTO midas_transactions 
            (date, description, amount, category_id, type, source, merchant, receipt_image_path)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            data.get("date", datetime.now().strftime("%Y-%m-%d")),
            data.get("merchant", "Desconhecido"),
            data.get("total", 0),
            category_id,
            "expense",
            data.get("source", "manual"),
            data.get("merchant"),
            data.get("image_path")
        ))
        
        tx_id = cur.fetchone()[0]
        conn.commit()
        
        # Obter totais do mês
        cur.execute("""
            SELECT COALESCE(SUM(amount), 0) 
            FROM midas_transactions 
            WHERE date >= date_trunc('month', CURRENT_DATE)
            AND type = 'expense'
        """)
        month_total = float(cur.fetchone()[0])
        
        conn.close()
        
        return {
            "success": True,
            "transaction_id": tx_id,
            "category": category_name,
            "month_total": month_total
        }
        
    except Exception as e:
        return {"error": str(e)}


def check_learning_rules(cur, merchant: str) -> Optional[int]:
    """
    Verifica se existe regra de aprendizagem para o comerciante.
    
    Args:
        cur: Cursor da base de dados
        merchant: Nome do comerciante
        
    Returns:
        ID da categoria ou None
    """
    cur.execute("""
        SELECT category_id, confidence 
        FROM midas_learning_rules 
        WHERE %s ILIKE merchant_pattern
        ORDER BY confidence DESC, times_used DESC
        LIMIT 1
    """, (merchant,))
    
    row = cur.fetchone()
    if row and row[1] >= 0.8:  # Só usar se confidence >= 80%
        # Actualizar uso
        cur.execute("""
            UPDATE midas_learning_rules 
            SET times_used = times_used + 1, last_used = NOW()
            WHERE category_id = %s AND merchant_pattern ILIKE %s
        """, (row[0], f"%{merchant}%"))
        return row[0]
    
    return None


def add_learning_rule(merchant: str, category_id: int) -> bool:
    """
    Adiciona regra de aprendizagem.
    
    Args:
        merchant: Nome do comerciante
        category_id: ID da categoria
        
    Returns:
        True se sucesso
    """
    try:
        conn = get_connection()
        cur = conn.cursor()
        
        pattern = f"%{merchant.lower()}%"
        cur.execute("""
            INSERT INTO midas_learning_rules (merchant_pattern, category_id)
            VALUES (%s, %s)
            ON CONFLICT DO NOTHING
        """, (pattern, category_id))
        
        conn.commit()
        conn.close()
        return True
        
    except Exception:
        return False
