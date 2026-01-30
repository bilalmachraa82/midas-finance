"""
MIDAS - Money Intelligence & Digital Awareness System

Sistema de gestão financeira pessoal com OCR de recibos,
classificação automática e coaching financeiro.
"""

__version__ = "0.1.0"
__author__ = "Bilal Machraa"

from .ocr import process_receipt
from .db import save_transaction, get_category_id
from .queries import month_summary, category_expenses, last_transactions

__all__ = [
    "process_receipt",
    "save_transaction", 
    "get_category_id",
    "month_summary",
    "category_expenses",
    "last_transactions"
]
