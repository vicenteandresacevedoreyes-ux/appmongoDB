
import re
from pymongo import MongoClient


MONGO_URI = "mongodb://localhost:27017/"
client = MongoClient(MONGO_URI)
db = client["evaluaciontest"] 

# Cambiamos los nombres para evitar conflictos con los bucles
eventos_col = db["eventos"]
invitados_col = db["invitados"]

def mostrar_menu():
    print("\n" + "="*50)
    print("MENÚ DE OPCIONES")
    print("="*50)
    print("1. Listado de eventos (código, nombre, fecha, lugar y categoría)")
    print("2. Listado de invitados (aplicando filtros con regex)")
    print("3. Validación de acceso a eventos con búsqueda cruzada")
    print("4. Top 3 eventos con mayor número de invitados confirmados")
    print("5. Salir")
    print("="*50)

def listar_eventos():
    print("\n--- LISTADO DE EVENTOS ---")
  
    resultado_eventos = eventos_col.find({}, {"codigo": 1, "nombre": 1, "fecha": 1, "lugar": 1, "categoria": 1, "_id": 0})
    
    cant = 0
    for evt in resultado_eventos:
        print(f"Código: {evt.get('codigo')} | Nombre: {evt.get('nombre')} | Fecha: {evt.get('fecha')} | Lugar: {evt.get('lugar')} | Categoría: {evt.get('categoria')}")
        cant += 1
        
    if cant == 0:
        print("No hay eventos registrados en la base de datos o la colección está vacía.")

def listar_invitados_regex():
    print("\n--- BUSCAR INVITADOS POR FILTRO REGE-X ---")
    termino = input("Ingrese el nombre (o parte de él) para buscar: ")
    
    query_regex = re.compile(termino, re.IGNORECASE)
    resultados = invitados_col.find({"nombre": query_regex})
    
    print("\nResultados encontrados:")
    cant = 0
    for inv in resultados:
        print(f"RUT: {inv['rut']} | Nombre: {inv['nombre']} | Empresa: {inv['empresa']} | Estado: {inv['estado']}")
        cant += 1
    if cant == 0:
        print("No se encontraron invitados con ese criterio (o la colección está vacía).")

def validacion_acceso():
    print("\n--- VALIDACIÓN DE ACCESO (BÚSQUEDA CRUZADA) ---")
    rut_buscar = input("Ingrese el RUT del invitado (ej: 11.019.752-6): ").strip()
    cod_evento = input("Ingrese el Código del Evento (ej: EVT-2025-001): ").strip()
    
    invitado = invitados_col.find_one({"rut": rut_buscar})
    if not invitado:
        print("Acceso Denegado: El RUT no está registrado en el sistema de invitados.")
        return
        
    if invitado.get("estado") == "bloqueado":
        print(f"Acceso Denegado: El usuario {invitado['nombre']} se encuentra BLOQUEADO globalmente.")
        return

    evento = eventos_col.find_one({"codigo": cod_evento})
    if not evento:
        print("Error: El código del evento no existe.")
        return
        
    invitado_en_evento = next((i for i in evento.get("invitados", []) if i["rut"] == rut_buscar), None)
    
    if not invitado_en_evento:
        print(f"Acceso Denegado: {invitado['nombre']} NO está invitado a este evento.")
    else:
        estado_en_evento = invitado_en_evento.get("estado")
        if estado_en_evento == "confirmado":
            print(f"ACCESO CONCEDIDO a {invitado['nombre']} para el evento '{evento['nombre']}'.")
        else:
            print(f"Acceso Denegado: El estado de la invitación para {invitado['nombre']} es '{estado_en_evento}'.")

def top_3_eventos():
    print("\n--- TOP 3 EVENTOS CON MÁS INVITADOS CONFIRMADOS ---")
    
    pipeline = [
        {"$unwind": "$invitados"},
        {"$match": {"invitados.estado": "confirmado"}},
        {"$group": {
            "_id": "$codigo",
            "nombre_evento": {"$first": "$nombre"},
            "total_confirmados": {"$sum": 1}
        }},
        {"$sort": {"total_confirmados": -1}},
        {"$limit": 3}
    ]
    
    resultados = list(eventos_col.aggregate(pipeline))
    
    if not resultados:
        print("No se encontraron eventos con invitados en estado 'confirmado'.")
        return
        
    for puesto, res in enumerate(resultados, 1):
        print(f"{puesto}°. Código: {res['_id']} | Evento: {res['nombre_evento']} | Confirmados: {res['total_confirmados']}")

def ejecucion_principal():
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción (1-5): ").strip()
        
        if opcion == "1":
            listar_eventos()
        elif opcion == "2":
            listar_invitados_regex()
        elif opcion == "3":
            validacion_acceso()
        elif opcion == "4":
            top_3_eventos()
        elif opcion == "5":
            print("\n¡Saliendo del sistema! Hasta luego.")
            break
        else:
            print("\n Opción no válida. Por favor, intente de nuevo.")

if __name__ == "__main__":
    ejecucion_principal()