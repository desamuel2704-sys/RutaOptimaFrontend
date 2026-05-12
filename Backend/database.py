"""
database.py — Módulo de base de datos para Ruta Óptima
Maneja la conexión y operaciones con SQLite
"""

import sqlite3
import os

# Ruta de la base de datos en la raíz del proyecto
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ruta_optima.db")


def conectar():
    """Crea y retorna una conexión a la base de datos."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def crear_tablas():
    """Crea las tablas necesarias si no existen."""
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rutas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            origen TEXT NOT NULL,
            destino TEXT NOT NULL,
            distancia_km REAL NOT NULL,
            tiempo_min REAL NOT NULL,
            costo REAL NOT NULL,
            fecha_registro TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vehiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            placa TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL,
            capacidad_kg REAL NOT NULL,
            activo INTEGER DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entregas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ruta_id INTEGER NOT NULL,
            vehiculo_id INTEGER NOT NULL,
            cliente TEXT NOT NULL,
            peso_kg REAL NOT NULL,
            estado TEXT DEFAULT 'Pendiente',
            fecha_entrega TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (ruta_id) REFERENCES rutas(id),
            FOREIGN KEY (vehiculo_id) REFERENCES vehiculos(id)
        )
    """)

    conn.commit()
    conn.close()


def insertar_ruta(origen, destino, distancia_km, tiempo_min, costo):
    """Inserta una nueva ruta en la base de datos."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO rutas (origen, destino, distancia_km, tiempo_min, costo)
        VALUES (?, ?, ?, ?, ?)
    """, (origen, destino, distancia_km, tiempo_min, costo))
    conn.commit()
    conn.close()


def obtener_rutas():
    """Retorna todas las rutas registradas."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rutas ORDER BY fecha_registro DESC")
    rutas = cursor.fetchall()
    conn.close()
    return rutas


def insertar_vehiculo(placa, tipo, capacidad_kg):
    """Inserta un nuevo vehículo."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO vehiculos (placa, tipo, capacidad_kg)
        VALUES (?, ?, ?)
    """, (placa, tipo, capacidad_kg))
    conn.commit()
    conn.close()


def obtener_vehiculos():
    """Retorna todos los vehículos activos."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vehiculos WHERE activo = 1")
    vehiculos = cursor.fetchall()
    conn.close()
    return vehiculos


def insertar_entrega(ruta_id, vehiculo_id, cliente, peso_kg):
    """Registra una nueva entrega."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO entregas (ruta_id, vehiculo_id, cliente, peso_kg)
        VALUES (?, ?, ?, ?)
    """, (ruta_id, vehiculo_id, cliente, peso_kg))
    conn.commit()
    conn.close()


def obtener_entregas():
    """Retorna todas las entregas con información de ruta y vehículo."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT e.id, r.origen, r.destino, r.distancia_km, r.costo,
               v.placa, v.tipo, e.cliente, e.peso_kg, e.estado, e.fecha_entrega
        FROM entregas e
        JOIN rutas r ON e.ruta_id = r.id
        JOIN vehiculos v ON e.vehiculo_id = v.id
        ORDER BY e.fecha_entrega DESC
    """)
    entregas = cursor.fetchall()
    conn.close()
    return entregas


def limpiar_rutas():
    """Elimina todas las rutas (para el botón Limpiar)."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM rutas")
    conn.commit()
    conn.close()


if __name__ == "__main__":
    crear_tablas()
    print("✅ Base de datos inicializada correctamente.")
    print(f"📁 Ubicación: {DB_PATH}")
