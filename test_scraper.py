import asyncio
import sys
import os

# Añadimos la ruta actual al path para que reconozca el módulo 'app'
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.scrapingservice.scraper import scrape_all_stores

async def main():
    producto_a_buscar = "Arroz Diana"
    archivo_salida = "productos_scrapeados.txt"
    
    print(f"🚀 Iniciando prueba de scraping concurrente para: '{producto_a_buscar}'...")
    print("⏳ Esto tomará solo unos segundos gracias a la ejecución en paralelo...\n")
    
    # Ejecutar el orquestador asíncrono que creamos en app/scraping/scraper.py
    resultados = await scrape_all_stores(producto_a_buscar)
    
    print(f"✨ Scraping finalizado. Se encontraron {len(resultados)} productos únicos.")
    print(f"💾 Guardando resultados en '{archivo_salida}'...")
    
    # Guardar la información en un archivo TXT plano
    try:
        with open(archivo_salida, "w", encoding="utf-8") as f:
            f.write(f"==================================================\n")
            f.write(f" REPORTE DE SCRAPING - TÉRMINO: {producto_a_buscar.upper()}\n")
            f.write(f" TOTAL DE PRODUCTOS ENCONTRADOS: {len(resultados)}\n")
            f.write(f"==================================================\n\n")
            
            conteo_tiendas = {}
            
            for index, item in enumerate(resultados, 1):
                tienda = item["store"]
                conteo_tiendas[tienda] = conteo_tiendas.get(tienda, 0) + 1
                
                # Escribir detalle de cada producto en el archivo
                f.write(f"{index}. [{item['store']}]\n")
                f.write(f"   Producto: {item['product']}\n")
                f.write(f"   Precio:   ${item['price']:,.2f}\n")
                f.write(f"   Enlace:   {item['url']}\n")
                f.write(f"--------------------------------------------------\n")
            
            # Añadir un resumen por tienda al final del archivo
            f.write(f"\n==================================================\n")
            f.write(f" RESUMEN DE COBERTURA POR TIENDA\n")
            f.write(f"==================================================\n")
            for tienda, total in conteo_tiendas.items():
                f.write(f"📌 {tienda}: {total} productos obtenidos.\n")
                
        print("✅ ¡Archivo guardado con éxito! Revisa la raíz de tu proyecto.")
        
    except Exception as e:
        print(f"❌ Error al escribir el archivo de texto: {e}")

if __name__ == "__main__":
    # Asegurar la correcta ejecución del bucle asíncrono
    asyncio.run(main())