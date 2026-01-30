"""
MIDAS Queries - Consultas e analytics
"""

from datetime import datetime
from .db import get_connection


def month_summary() -> dict:
    """
    Resumo do mês actual.
    
    Returns:
        dict com despesas, receitas, balanço e breakdown por categoria
    """
    conn = get_connection()
    cur = conn.cursor()
    
    # Total despesas
    cur.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM midas_transactions 
        WHERE date >= date_trunc('month', CURRENT_DATE)
        AND type = 'expense'
    """)
    expenses = float(cur.fetchone()[0])
    
    # Total receitas
    cur.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM midas_transactions 
        WHERE date >= date_trunc('month', CURRENT_DATE)
        AND type = 'income'
    """)
    income = float(cur.fetchone()[0])
    
    # Por categoria
    cur.execute("""
        SELECT c.name, c.icon, COALESCE(SUM(t.amount), 0) as total
        FROM midas_transactions t
        JOIN midas_categories c ON t.category_id = c.id
        WHERE t.date >= date_trunc('month', CURRENT_DATE)
        AND t.type = 'expense'
        GROUP BY c.name, c.icon
        ORDER BY total DESC
        LIMIT 10
    """)
    by_category = [
        {"category": r[0], "icon": r[1], "total": float(r[2])} 
        for r in cur.fetchall()
    ]
    
    # Número de transações
    cur.execute("""
        SELECT COUNT(*)
        FROM midas_transactions 
        WHERE date >= date_trunc('month', CURRENT_DATE)
    """)
    tx_count = cur.fetchone()[0]
    
    conn.close()
    
    return {
        "period": datetime.now().strftime("%B %Y"),
        "expenses": expenses,
        "income": income,
        "balance": income - expenses,
        "transaction_count": tx_count,
        "by_category": by_category
    }


def category_expenses(category_name: str) -> dict:
    """
    Gastos numa categoria específica (mês actual).
    
    Args:
        category_name: Nome da categoria
        
    Returns:
        dict com total e transações
    """
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT COALESCE(SUM(t.amount), 0), COUNT(*)
        FROM midas_transactions t
        JOIN midas_categories c ON t.category_id = c.id
        WHERE c.name ILIKE %s
        AND t.date >= date_trunc('month', CURRENT_DATE)
    """, (f"%{category_name}%",))
    
    row = cur.fetchone()
    total = float(row[0])
    count = row[1]
    conn.close()
    
    return {
        "category": category_name, 
        "total": total, 
        "transactions": count,
        "period": "este mês"
    }


def last_transactions(n: int = 10) -> dict:
    """
    Últimas N transações.
    
    Args:
        n: Número de transações a retornar
        
    Returns:
        dict com lista de transações
    """
    conn = get_connection()
    cur = conn.cursor()
    
    cur.execute("""
        SELECT t.date, t.description, t.amount, t.type, c.name, c.icon
        FROM midas_transactions t
        LEFT JOIN midas_categories c ON t.category_id = c.id
        ORDER BY t.date DESC, t.id DESC
        LIMIT %s
    """, (n,))
    
    transactions = []
    for r in cur.fetchall():
        transactions.append({
            "date": r[0].strftime("%Y-%m-%d") if r[0] else None,
            "description": r[1],
            "amount": float(r[2]),
            "type": r[3],
            "category": r[4],
            "icon": r[5]
        })
    
    conn.close()
    return {"transactions": transactions}


def budget_status(category_id: int = None) -> dict:
    """
    Estado dos budgets activos.
    
    Args:
        category_id: Filtrar por categoria (opcional)
        
    Returns:
        dict com budgets e progresso
    """
    conn = get_connection()
    cur = conn.cursor()
    
    query = """
        SELECT 
            b.id,
            c.name,
            c.icon,
            b.amount as budget,
            COALESCE((
                SELECT SUM(t.amount) 
                FROM midas_transactions t 
                WHERE t.category_id = b.category_id
                AND t.date >= date_trunc('month', CURRENT_DATE)
                AND t.type = 'expense'
            ), 0) as spent,
            b.alert_threshold
        FROM midas_budgets b
        JOIN midas_categories c ON b.category_id = c.id
        WHERE b.is_active = TRUE
    """
    
    if category_id:
        query += " AND b.category_id = %s"
        cur.execute(query, (category_id,))
    else:
        cur.execute(query)
    
    budgets = []
    for r in cur.fetchall():
        budget_amt = float(r[3])
        spent = float(r[4])
        percentage = (spent / budget_amt * 100) if budget_amt > 0 else 0
        threshold = float(r[5]) * 100
        
        budgets.append({
            "id": r[0],
            "category": r[1],
            "icon": r[2],
            "budget": budget_amt,
            "spent": spent,
            "remaining": budget_amt - spent,
            "percentage": round(percentage, 1),
            "over_threshold": percentage >= threshold,
            "over_budget": spent > budget_amt
        })
    
    conn.close()
    return {"budgets": budgets}
