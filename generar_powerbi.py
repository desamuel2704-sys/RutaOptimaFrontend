"""
generar_powerbi.py — Script independiente para generar datos Power BI
Ejecuta este script ANTES de abrir Power BI Desktop para tener datos de análisis.

Uso: python generar_powerbi.py
"""

import sys
import os
import sqlite3
import csv
from datetime import datetime, timedelta
import random

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

DB_PATH = os.path.join(BASE_DIR, "ruta_optima.db")
POWERBI_DIR = os.path.join(BASE_DIR, "PowerBI")


def crear_base_datos_con_datos_reales():
    """Crea la BD y la puebla con datos realistas para análisis."""
    os.makedirs(POWERBI_DIR, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Crear tablas
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS rutas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            origen TEXT NOT NULL,
            destino TEXT NOT NULL,
            distancia_km REAL NOT NULL,
            tiempo_min REAL NOT NULL,
            costo REAL NOT NULL,
            fecha_registro TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS vehiculos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            placa TEXT NOT NULL UNIQUE,
            tipo TEXT NOT NULL,
            capacidad_kg REAL NOT NULL,
            activo INTEGER DEFAULT 1
        );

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
        );
    """)

    # Limpiar datos existentes para regenerar
    cursor.execute("DELETE FROM entregas")
    cursor.execute("DELETE FROM vehiculos")
    cursor.execute("DELETE FROM rutas")
    conn.commit()

    # ── Datos de rutas (ciudades colombianas) ──────────────────────────────
    rutas_data = [
        ("Bogotá", "Medellín", 415.0, 420.0, 1037500),
        ("Bogotá", "Cali", 461.0, 480.0, 1152500),
        ("Bogotá", "Bucaramanga", 393.0, 390.0, 982500),
        ("Bogotá", "Barranquilla", 990.0, 960.0, 2475000),
        ("Bogotá", "Villavicencio", 86.0, 120.0, 215000),
        ("Bogotá", "Tunja", 148.0, 165.0, 370000),
        ("Medellín", "Cartagena", 635.0, 660.0, 1587500),
        ("Medellín", "Pereira", 180.0, 195.0, 450000),
        ("Medellín", "Manizales", 205.0, 220.0, 512500),
        ("Cali", "Bucaramanga", 564.0, 590.0, 1410000),
        ("Cali", "Pasto", 263.0, 280.0, 657500),
        ("Cali", "Popayán", 135.0, 145.0, 337500),
        ("Bucaramanga", "Cúcuta", 194.0, 210.0, 485000),
        ("Bucaramanga", "Barrancabermeja", 120.0, 130.0, 300000),
        ("Pereira", "Manizales", 54.0, 70.0, 135000),
        ("Barranquilla", "Cartagena", 110.0, 120.0, 275000),
        ("Barranquilla", "Santa Marta", 95.0, 100.0, 237500),
        ("Bogotá", "Neiva", 300.0, 320.0, 750000),
        ("Cali", "Armenia", 100.0, 115.0, 250000),
        ("Bogotá", "Ibagué", 200.0, 220.0, 500000),
    ]

    base_date = datetime.now() - timedelta(days=90)
    for i, (origen, destino, dist, tiempo, costo) in enumerate(rutas_data):
        fecha = (base_date + timedelta(days=random.randint(0, 85))).strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO rutas (origen, destino, distancia_km, tiempo_min, costo, fecha_registro) VALUES (?,?,?,?,?,?)",
            (origen, destino, dist, tiempo, costo, fecha)
        )

    # ── Datos de vehículos ──────────────────────────────────────────────────
    vehiculos_data = [
        ("ABC-123", "Camión 10T", 10000),
        ("DEF-456", "Furgón 3T", 3000),
        ("GHI-789", "Camioneta 1T", 1000),
        ("JKL-012", "Camión 5T", 5000),
        ("MNO-345", "Furgón 2T", 2000),
    ]

    for placa, tipo, cap in vehiculos_data:
        cursor.execute(
            "INSERT INTO vehiculos (placa, tipo, capacidad_kg) VALUES (?,?,?)",
            (placa, tipo, cap)
        )

    conn.commit()

    # ── Datos de entregas ───────────────────────────────────────────────────
    clientes = [
        "Almacenes Éxito", "Grupo Nutresa", "Postobón S.A.", "Colombina S.A.",
        "Alpina Productos", "Bavaria S.A.", "Meals de Colombia", "Quala S.A.",
        "Tecnoquímicas", "Coltabaco", "Hocol S.A.", "Ecopetrol",
        "Cementos Argos", "Industrias Estra", "Corona S.A."
    ]
    estados = ["Entregado", "En tránsito", "Pendiente", "Entregado", "Entregado"]

    cursor.execute("SELECT id FROM rutas")
    ruta_ids = [r[0] for r in cursor.fetchall()]
    cursor.execute("SELECT id FROM vehiculos")
    veh_ids = [v[0] for v in cursor.fetchall()]

    for _ in range(50):
        ruta_id = random.choice(ruta_ids)
        veh_id = random.choice(veh_ids)
        cliente = random.choice(clientes)
        peso = round(random.uniform(100, 5000), 1)
        estado = random.choice(estados)
        fecha = (base_date + timedelta(days=random.randint(0, 85))).strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO entregas (ruta_id, vehiculo_id, cliente, peso_kg, estado, fecha_entrega) VALUES (?,?,?,?,?,?)",
            (ruta_id, veh_id, cliente, peso, estado, fecha)
        )

    conn.commit()
    conn.close()
    print(f"✅ Base de datos creada: {DB_PATH}")
    print(f"   - {len(rutas_data)} rutas")
    print(f"   - {len(vehiculos_data)} vehículos")
    print(f"   - 50 entregas de demostración")


def exportar_csv_para_powerbi():
    """Exporta todos los datos en CSV para Power BI."""
    os.makedirs(POWERBI_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    tablas = {
        "rutas.csv": "SELECT * FROM rutas",
        "vehiculos.csv": "SELECT * FROM vehiculos",
        "entregas_detalle.csv": """
            SELECT e.id, r.origen, r.destino, r.distancia_km, r.costo as costo_ruta,
                   v.placa, v.tipo as tipo_vehiculo, v.capacidad_kg,
                   e.cliente, e.peso_kg, e.estado, e.fecha_entrega,
                   ROUND(e.peso_kg * 100.0 / v.capacidad_kg, 1) as ocupacion_pct
            FROM entregas e
            JOIN rutas r ON e.ruta_id = r.id
            JOIN vehiculos v ON e.vehiculo_id = v.id
        """,
        "kpis_por_ruta.csv": """
            SELECT r.origen, r.destino, r.distancia_km, r.costo,
                   COUNT(e.id) as total_entregas,
                   ROUND(AVG(e.peso_kg), 1) as peso_promedio_kg,
                   SUM(e.peso_kg) as peso_total_kg,
                   ROUND(r.costo / r.distancia_km, 0) as costo_por_km
            FROM rutas r
            LEFT JOIN entregas e ON e.ruta_id = r.id
            GROUP BY r.id
        """,
    }

    archivos = []
    for nombre, query in tablas.items():
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        cols = [d[0] for d in cursor.description]
        path = os.path.join(POWERBI_DIR, nombre)
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(cols)
            for r in rows:
                writer.writerow(list(r))
        archivos.append(path)
        print(f"✅ Exportado: {path}  ({len(rows)} registros)")

    conn.close()
    return archivos


def generar_instrucciones_powerbi():
    """Genera un archivo de instrucciones para Power BI."""
    contenido = """# 📊 INSTRUCCIONES PARA POWER BI — RUTA ÓPTIMA
==============================================

## Paso 1 — Importar los datos

1. Abre **Power BI Desktop**
2. Clic en **"Inicio" → "Obtener datos" → "Texto/CSV"**
3. Importa estos 4 archivos (uno por uno):
   - `rutas.csv`
   - `vehiculos.csv`
   - `entregas_detalle.csv`
   - `kpis_por_ruta.csv`
4. En cada archivo, clic en **"Cargar"**

---

## Paso 2 — Crear relaciones (Modelo de datos)

En la vista **Modelo** (ícono de diagrama izquierdo):
- `rutas[id]`  ←→  `entregas_detalle[ruta_id]`  (relación 1:N)
- `vehiculos[id]`  ←→  `entregas_detalle[vehiculo_id]`  (relación 1:N)

---

## Paso 3 — Visualizaciones recomendadas

### Página 1: Resumen Ejecutivo
| Elemento | Datos |
|----------|-------|
| Tarjeta KPI | Total rutas registradas |
| Tarjeta KPI | Distancia promedio (km) |
| Tarjeta KPI | Costo total acumulado |
| Tarjeta KPI | Total entregas |

### Página 2: Análisis de Rutas
| Elemento | Eje X | Eje Y |
|----------|-------|-------|
| Gráfico de barras | destino | distancia_km |
| Gráfico de barras | destino | costo |
| Dispersión | distancia_km | costo |

### Página 3: Análisis de Entregas
| Elemento | Datos |
|----------|-------|
| Gráfico circular | estado (% Entregado / En tránsito / Pendiente) |
| Tabla | cliente, origen, destino, peso_kg, estado |
| Mapa | origen, destino (si tienes coordenadas) |

### Página 4: KPIs por Ruta
| Elemento | Datos |
|----------|-------|
| Mapa de árbol | origen+destino por total_entregas |
| Barras apiladas | origen por peso_total_kg |

---

## Paso 4 — Medidas DAX recomendadas

Agrega estas medidas en la tabla `kpis_por_ruta`:

```dax
Costo Promedio = AVERAGE(kpis_por_ruta[costo])

Total Entregas = SUM(kpis_por_ruta[total_entregas])

Ruta Más Económica = 
    CALCULATE(
        MIN(rutas[costo]),
        ALLSELECTED(rutas)
    )

% Entregas Completadas = 
    DIVIDE(
        COUNTROWS(FILTER(entregas_detalle, entregas_detalle[estado] = "Entregado")),
        COUNTROWS(entregas_detalle)
    ) * 100
```

---

## Paso 5 — Guardar y publicar

1. Guarda el archivo como `RutaOptima_Dashboard.pbix`
2. Súbelo junto con los CSV a GitHub
3. Si tienes cuenta Power BI Pro: **Publicar → Mi área de trabajo**

---
Generado automáticamente por Ruta Óptima | {fecha}
""".format(fecha=datetime.now().strftime("%Y-%m-%d %H:%M"))

    path = os.path.join(POWERBI_DIR, "INSTRUCCIONES_POWERBI.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(contenido)
    print(f"✅ Instrucciones: {path}")
    return path


if __name__ == "__main__":
    print("=" * 55)
    print("  📊 GENERADOR DE DATOS PARA POWER BI — RUTA ÓPTIMA")
    print("=" * 55)

    print("\n[1/3] Creando base de datos con datos de demostración...")
    crear_base_datos_con_datos_reales()

    print("\n[2/3] Exportando archivos CSV para Power BI...")
    archivos = exportar_csv_para_powerbi()

    print("\n[3/3] Generando instrucciones de Power BI...")
    instrucciones = generar_instrucciones_powerbi()

    print("\n" + "=" * 55)
    print("✅ ¡Todo listo! Archivos generados en la carpeta PowerBI/")
    print("\n📁 Estructura creada:")
    print("   PowerBI/")
    print("   ├── rutas.csv")
    print("   ├── vehiculos.csv")
    print("   ├── entregas_detalle.csv")
    print("   ├── kpis_por_ruta.csv")
    print("   └── INSTRUCCIONES_POWERBI.md")
    print("\n🚀 Siguiente paso:")
    print("   Abre Power BI Desktop e importa los archivos CSV")
    print("   siguiendo las instrucciones en INSTRUCCIONES_POWERBI.md")
