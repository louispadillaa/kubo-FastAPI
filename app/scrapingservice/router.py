from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.scrapingservice.scraper import scrape_all_stores

router = APIRouter()

@router.get("/search")
async def global_search(q: str):
    """
    Busca un producto en tiempo real en Éxito, Olímpica, Alkosto y Mercado Libre concurrentemente
    """
    if not q or len(q) < 3:
        raise HTTPException(status_code=400, detail="La búsqueda debe tener al menos 3 caracteres.")
        
    resultados_crudos = await scrape_all_stores(q)
    
    resultados_formateados = []
    for item in resultados_crudos:
        resultados_formateados.append({
            "nameRaw": item.get("product", "Sin nombre"),
            "store": item.get("store", "Desconocido"),
            "price": item.get("price", 0.0),
            "url": item.get("url", ""),
            "imageUrl": item.get("image", "")  # Mapeado a imageUrl
        })
        
    return resultados_formateados