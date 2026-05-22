import numpy as np
import tensorflow as tf
from typing import List, Dict

class PricePredictor:
    def __init__(self):
        # En producción, aquí cargarías tu modelo previamente entrenado:
        # self.model = tf.keras.models.load_model('models/price_lstm_model.h5')
        self.model = None

    def prepare_data(self, price_history: List[float], window_size: int = 5):
        """
        Toma una lista de precios históricos y la convierte en una matriz 
        apta para series temporales en TensorFlow.
        """
        if len(price_history) < window_size:
            return None
            
        X = []
        for i in range(len(price_history) - window_size):
            X.append(price_history[i : i + window_size])
            
        return np.array(X, dtype=np.float32)

    def predict_next_price(self, last_prices: List[float]) -> float:
        """
        Usa TensorFlow para predecir el próximo precio basado en los últimos registros.
        """
        if len(last_prices) < 5:
            # Fallback heurístico si no hay suficiente histórico: promedio móvil simple
            return float(np.mean(last_prices)) if last_prices else 0.0

        # Si el modelo no está cargado, simulamos la inferencia de una red neuronal
        # (Aquí es donde conectarás tu capa de inteligencia comercial)
        inputs = np.array([last_prices[-5:]], dtype=np.float32) # Shape: (1, 5)
        
        # Simulación de predicción matemática basada en tendencia
        items_tensor = tf.convert_to_tensor(inputs)
        mean_price = tf.reduce_mean(items_tensor)
        
        # Supongamos que el modelo predice con una ligera variación basada en la última tendencia
        predicted_price = mean_price.numpy() * 1.02 
        
        return float(predicted_price)

# Instancia global para no recargar el modelo en cada petición
predictor = PricePredictor()