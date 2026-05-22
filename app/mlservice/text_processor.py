import re

def normalize_product_name(name: str) -> str:
    """
    Limpia el texto, pasa a minúsculas y convierte unidades (kg a g)
    para que 'arroz 0.5kg' y 'arroz 500g' queden idénticos.
    """
    if not name:
        return ""
    
    # 1. Convertir a minúsculas y quitar espacios extra
    text = name.lower().strip()
    
    # 2. Buscar patrones de Kilogramos (ej: 0.5kg, 1.5 kg, 2kg)
    # Expresión regular: busca un número (entero o decimal) seguido de 'kg'
    kg_pattern = r'(\d+(?:\.\d+)?)\s*kg'
    
    def replace_kg(match):
        value = float(match.group(1))
        # Convertir a gramos (0.5 * 1000 = 500)
        grams = int(value * 1000)
        return f"{grams}g"
    
    text = re.sub(kg_pattern, replace_kg, text)
    
    # 3. Limpieza extra: remover caracteres especiales que ensucian el nombre
    text = re.sub(r'[^a-z0-9\s]', '', text)
    
    # Quitar espacios dobles
    text = " ".join(text.split())
    
    return text

def calculate_string_similarity(str1: str, str2: str) -> float:
    """
    Calcula la similitud de Jaccard basada en palabras (intersección sobre unión).
    Devuelve un valor entre 0.0 y 1.0.
    """
    norm1 = normalize_product_name(str1)
    norm2 = normalize_product_name(str2)
    
    set1 = set(norm1.split())
    set2 = set(norm2.split())
    
    if not set1 or not set2:
        return 0.0
        
    intersection = set1.intersection(set2)
    union = set1.union(set2)
    
    return len(intersection) / len(union)