from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.scrapingservice.router import router as scraping_router
from app.mlservice.router import router as ml_router

app = FastAPI(
    title="Kubo-FastAPI",
    description="AI and Web Scraping layer for the Kubo ecosystem",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4321", "http://localhost:8080"], # Puerto por defecto de Astro
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "ok", "message": "FastAPI en ejecución para Kubo",
        "service": "Kubo-Python-Backend",
        "modules": ["Scraping (Playwright)", "Machine Learning (TensorFlow)"]
        }

app.include_router(scraping_router, prefix="/api/v1/scraping", tags=["Scraping"])
app.include_router(ml_router, prefix="/api/v1/ml", tags=["Machine Learning"])