import json
from pymongo import MongoClient

# 1. Configurar la conexión a MongoDB
MONGO_URI = "mongodb://localhost:27017/"
client = MongoClient(MONGO_URI)
db = client["evaluaciontest"]

def importar_archivo_json(ruta_archivo, nombre_coleccion):
    try:
       
        with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
            datos = json.load(archivo)
        
      
        coleccion = db[nombre_coleccion]
      
        if isinstance(datos, list):
            resultado = coleccion.insert_many(datos)
            print(f"¡Éxito! Se importaron {len(resultado.inserted_ids)} documentos en la colección '{nombre_coleccion}'.")
        else:
           
            resultado = coleccion.insert_one(datos)
            print(f"¡Éxito! Se importó 1 documento en la colección '{nombre_coleccion}'.")
            
    except FileNotFoundError:
        print(f"Error: No se encontró el archivo '{ruta_archivo}'. Verifica que el nombre esté bien escrito.")
    except json.JSONDecodeError:
        print(f"Error: El archivo '{ruta_archivo}' tiene un error de sintaxis JSON (comas faltantes, llaves mal cerradas, etc.).")
    except Exception as e:
        print(f"Ocurrió un error inesperado al importar '{ruta_archivo}': {e}")


if __name__ == "__main__":
    print("Iniciando migración de datos a MongoDB...")
    
  
    importar_archivo_json("invitados.json", "invitados")
    

    importar_archivo_json("eventos.json", "eventos")
    
    print("\nProceso finalizado. Ya puedes abrir tu menú de Python para consultar los datos.")