"""
logica.py — Módulo de lógica de negocio para Ruta Óptima
Contiene los algoritmos de optimización de rutas
"""

import math


def calcular_distancia(lat1, lon1, lat2, lon2):
    """
    Calcula la distancia en km entre dos coordenadas usando la fórmula de Haversine.
    """
    R = 6371  # Radio de la Tierra en km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)


def calcular_tiempo(distancia_km, velocidad_promedio=60):
    """
    Estima el tiempo de viaje en minutos dado la distancia y velocidad promedio.
    Velocidad por defecto: 60 km/h
    """
    tiempo_horas = distancia_km / velocidad_promedio
    return round(tiempo_horas * 60, 1)


def calcular_costo(distancia_km, costo_por_km=2500):
    """
    Calcula el costo de la ruta en pesos colombianos.
    Costo por defecto: $2.500 COP/km
    """
    return round(distancia_km * costo_por_km, 0)


def validar_campos(origen, destino, distancia, tiempo, costo):
    """
    Valida que los campos del formulario sean correctos.
    Retorna (True, None) si todo está bien, o (False, mensaje_error) si hay error.
    """
    if not origen.strip():
        return False, "El campo 'Origen' no puede estar vacío."
    if not destino.strip():
        return False, "El campo 'Destino' no puede estar vacío."
    if origen.strip().lower() == destino.strip().lower():
        return False, "El origen y el destino no pueden ser iguales."

    try:
        dist = float(distancia)
        if dist <= 0:
            return False, "La distancia debe ser un número mayor a 0."
    except ValueError:
        return False, "La distancia debe ser un número válido (ej: 45.5)."

    try:
        t = float(tiempo)
        if t <= 0:
            return False, "El tiempo debe ser un número mayor a 0."
    except ValueError:
        return False, "El tiempo debe ser un número válido (ej: 60)."

    try:
        c = float(costo)
        if c < 0:
            return False, "El costo no puede ser negativo."
    except ValueError:
        return False, "El costo debe ser un número válido (ej: 150000)."

    return True, None


def ruta_mas_corta(rutas):
    """
    Dada una lista de rutas, retorna la de menor distancia.
    Cada ruta debe ser un objeto con campos indexables (Row de SQLite).
    """
    if not rutas:
        return None
    return min(rutas, key=lambda r: r["distancia_km"])


def ruta_mas_economica(rutas):
    """Retorna la ruta de menor costo."""
    if not rutas:
        return None
    return min(rutas, key=lambda r: r["costo"])


def generar_datos_demo():
    """
    Genera datos de demostración para poblar la base de datos inicialmente.
    Retorna una lista de tuplas (origen, destino, distancia, tiempo, costo).
    """
    datos = [
        ("Bogotá", "Medellín", 415.0, 420.0, 1037500),
        ("Bogotá", "Cali", 461.0, 480.0, 1152500),
        ("Medellín", "Cartagena", 635.0, 660.0, 1587500),
        ("Cali", "Bucaramanga", 564.0, 590.0, 1410000),
        ("Bogotá", "Bucaramanga", 393.0, 390.0, 982500),
        ("Medellín", "Pereira", 180.0, 195.0, 450000),
        ("Cali", "Pasto", 263.0, 280.0, 657500),
        ("Bogotá", "Villavicencio", 86.0, 120.0, 215000),
        ("Bucaramanga", "Cúcuta", 194.0, 210.0, 485000),
        ("Pereira", "Manizales", 54.0, 70.0, 135000),
    ]
    return datos


if __name__ == "__main__":
    # Prueba rápida de las funciones
    dist = calcular_distancia(4.711, -74.0721, 6.2442, -75.5812)
    print(f"Bogotá → Medellín: {dist} km")
    print(f"Tiempo estimado: {calcular_tiempo(dist)} min")
    print(f"Costo estimado: ${calcular_costo(dist):,.0f} COP")
