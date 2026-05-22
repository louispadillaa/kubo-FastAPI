from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List
from app.mlservice.text_processor import normalize_product_name, calculate_string_similarity
from app.mlservice.model_utils import predictor

router = APIRouter()

class MatchRequest(BaseModel):
    name_a: str
    name_b: str

class PredictRequest(BaseModel):
    product_id: str
    price_history: List[float]

@router.post("/match-products")
async def match_products(payload: MatchRequest):
    norm_a = normalize_product_name(payload.name_a)
    norm_b = normalize_product_name(payload.name_b)
    similarity = calculate_string_similarity(payload.name_a, payload.name_b)
    is_same = similarity >= 0.85
    
    return {
        "is_same_product": is_same,
        "similarity_score": round(similarity, 4),
        "normalized_a": norm_a,
        "normalized_b": norm_b
    }

@router.post("/predict-price")
async def predict_price(payload: PredictRequest):
    """
    Usa la capa de TensorFlow para calcular el precio estimado basado en el histórico enviado.
    """
    if not payload.price_history:
        raise HTTPException(status_code=400, detail="El historial de precios no puede estar vacío.")
        
    prediction = predictor.predict_next_price(payload.price_history)
    
    # Calcular tendencia básica
    last_price = payload.price_history[-1]
    trend = "UPWARD" if prediction > last_price else "DOWNWARD" if prediction < last_price else "STABLE"
    
    return {
        "product_id": payload.product_id,
        "current_price": last_price,
        "predicted_price_next_period": round(prediction, 2),
        "trend": trend,
        "confidence_score": 0.89  # Simulación de la métrica de confianza del modelo
    }