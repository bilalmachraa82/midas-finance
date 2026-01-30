"""
MIDAS OCR - Processamento de recibos com Gemini Vision
"""

import os
import json
from typing import Optional
import google.generativeai as genai

def get_api_key() -> Optional[str]:
    """Obtém API key do Gemini."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        return api_key
    
    # Tentar ler do ficheiro
    secrets_paths = [
        os.path.expanduser("~/clawd/.env.secrets"),
        os.path.expanduser("~/.env"),
        ".env"
    ]
    
    for path in secrets_paths:
        if os.path.exists(path):
            with open(path) as f:
                for line in f:
                    if line.startswith("GEMINI_API_KEY="):
                        return line.split("=", 1)[1].strip()
    
    return None


def process_receipt(image_path: str) -> dict:
    """
    Processa imagem de recibo e extrai dados estruturados.
    
    Args:
        image_path: Caminho para a imagem do recibo
        
    Returns:
        dict com dados extraídos ou erro
    """
    api_key = get_api_key()
    if not api_key:
        return {"error": "GEMINI_API_KEY não encontrada"}
    
    if not os.path.exists(image_path):
        return {"error": f"Ficheiro não encontrado: {image_path}"}
    
    genai.configure(api_key=api_key)
    
    prompt = """Analisa este recibo/fatura e extrai os dados em JSON:

{
  "merchant": "nome do comerciante/loja",
  "date": "YYYY-MM-DD",
  "time": "HH:MM ou null",
  "total": número em EUR,
  "items": [{"name": "...", "qty": 1, "price": 0.00}] ou [],
  "payment_method": "cartão/dinheiro/mbway/multibanco/outro",
  "nif": "NIF do comerciante ou null",
  "category_suggestion": "categoria provável",
  "confidence": 0.0 a 1.0
}

Se não conseguires ler algum campo, usa null.
Responde APENAS com o JSON, sem markdown."""

    try:
        # Upload da imagem
        uploaded_file = genai.upload_file(image_path)
        
        # Processar com Gemini
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content([prompt, uploaded_file])
        
        # Parse JSON
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        
        data = json.loads(text)
        data["source"] = "receipt_ocr"
        data["image_path"] = image_path
        
        return data
        
    except json.JSONDecodeError as e:
        return {"error": f"Erro a fazer parse do JSON: {e}", "raw": response.text}
    except Exception as e:
        return {"error": str(e)}
