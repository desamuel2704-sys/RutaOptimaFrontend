"""
exportar.py — Módulo de exportación de datos para Power BI
Genera archivos CSV y Excel listos para importar en Power BI Desktop
"""

import sqlite3
import os
import csv
from datetime import datetime

# Importaciones opcionales (se instalan en requirements.txt)
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    EXCEL_DISPONIBLE = True
except ImportError:
    EXCEL_DISPONIBLE = False

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "ruta_optima.db")
EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "PowerBI")


def asegurar_directorio():
    """Crea la carpeta PowerBI si no existe."""
    os.makedirs(EXPORT_DIR, exist_ok=True)


def exportar_csv_rutas():
    """Exporta la tabla de rutas a CSV para Power BI."""
    asegurar_directorio()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM rutas ORDER BY fecha_registro")
    rutas = cursor.fetchall()
    conn.close()

    ruta_csv = os.path.join(EXPORT_DIR, "rutas.csv")
    with open(ruta_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "origen", "destino", "distancia_km",
                         "tiempo_min", "costo", "fecha_registro"])
        for r in rutas:
            writer.writerow([r["id"], r["origen"], r["destino"],
                             r["distancia_km"], r["tiempo_min"],
                             r["costo"], r["fecha_registro"]])
    return ruta_csv


def exportar_csv_entregas():
    """Exporta las entregas a CSV para Power BI."""
    asegurar_directorio()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("""
        SELECT e.id, r.origen, r.destino, r.distancia_km, r.costo,
               v.placa, v.tipo, e.cliente, e.peso_kg, e.estado, e.fecha_entrega
        FROM entregas e
        JOIN rutas r ON e.ruta_id = r.id
        JOIN vehiculos v ON e.vehiculo_id = v.id
    """)
    entregas = cursor.fetchall()
    conn.close()

    ruta_csv = os.path.join(EXPORT_DIR, "entregas.csv")
    with open(ruta_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "origen", "destino", "distancia_km", "costo",
                         "placa", "tipo_vehiculo", "cliente", "peso_kg",
                         "estado", "fecha_entrega"])
        for e in entregas:
            writer.writerow(list(e))
    return ruta_csv


def exportar_excel_completo():
    """
    Genera un archivo Excel con múltiples hojas listo para importar en Power BI.
    Cada hoja representa una tabla del modelo de datos.
    """
    if not EXCEL_DISPONIBLE:
        print("⚠️  openpyxl no está instalado. Exportando solo CSV.")
        return None

    asegurar_directorio()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    wb = openpyxl.Workbook()

    # ── Hoja 1: Rutas ──────────────────────────────────────────────────────
    ws_rutas = wb.active
    ws_rutas.title = "Rutas"
    encabezados_rutas = ["ID", "Origen", "Destino", "Distancia (km)",
                          "Tiempo (min)", "Costo (COP)", "Fecha Registro"]
    _escribir_encabezados(ws_rutas, encabezados_rutas)

    cursor.execute("SELECT * FROM rutas ORDER BY fecha_registro")
    for row in cursor.fetchall():
        ws_rutas.append(list(row))

    _autoajustar_columnas(ws_rutas)

    # ── Hoja 2: Vehículos ──────────────────────────────────────────────────
    ws_veh = wb.create_sheet("Vehiculos")
    encabezados_veh = ["ID", "Placa", "Tipo", "Capacidad (kg)", "Activo"]
    _escribir_encabezados(ws_veh, encabezados_veh)

    cursor.execute("SELECT * FROM vehiculos")
    for row in cursor.fetchall():
        ws_veh.append(list(row))

    _autoajustar_columnas(ws_veh)

    # ── Hoja 3: Entregas ───────────────────────────────────────────────────
    ws_ent = wb.create_sheet("Entregas")
    encabezados_ent = ["ID", "Origen", "Destino", "Distancia (km)", "Costo (COP)",
                        "Placa", "Tipo Vehículo", "Cliente", "Peso (kg)",
                        "Estado", "Fecha Entrega"]
    _escribir_encabezados(ws_ent, encabezados_ent)

    cursor.execute("""
        SELECT e.id, r.origen, r.destino, r.distancia_km, r.costo,
               v.placa, v.tipo, e.cliente, e.peso_kg, e.estado, e.fecha_entrega
        FROM entregas e
        JOIN rutas r ON e.ruta_id = r.id
        JOIN vehiculos v ON e.vehiculo_id = v.id
    """)
    for row in cursor.fetchall():
        ws_ent.append(list(row))

    _autoajustar_columnas(ws_ent)

    # ── Hoja 4: Resumen Analítico ──────────────────────────────────────────
    ws_res = wb.create_sheet("Resumen")
    _crear_hoja_resumen(ws_res, conn)

    conn.close()

    ruta_excel = os.path.join(EXPORT_DIR, "RutaOptima_PowerBI.xlsx")
    wb.save(ruta_excel)
    return ruta_excel


def _escribir_encabezados(ws, encabezados):
    """Escribe encabezados con formato verde oscuro."""
    ws.append(encabezados)
    fill = PatternFill("solid", fgColor="1F4E79")
    font = Font(bold=True, color="FFFFFF", size=11)
    for cell in ws[1]:
        cell.fill = fill
        cell.font = font
        cell.alignment = Alignment(horizontal="center")


def _autoajustar_columnas(ws):
    """Ajusta el ancho de columnas automáticamente."""
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            try:
                if cell.value:
                    max_len = max(max_len, len(str(cell.value)))
            except Exception:
                pass
        ws.column_dimensions[col_letter].width = min(max_len + 4, 40)


def _crear_hoja_resumen(ws, conn):
    """Crea una hoja de resumen con KPIs analíticos."""
    cursor = conn.cursor()

    ws.title = "Resumen"
    ws["A1"] = "📊 RESUMEN ANALÍTICO — RUTA ÓPTIMA"
    ws["A1"].font = Font(bold=True, size=14, color="1F4E79")
    ws.merge_cells("A1:D1")

    ws["A3"] = "Indicador"
    ws["B3"] = "Valor"
    ws["A3"].font = Font(bold=True)
    ws["B3"].font = Font(bold=True)

    cursor.execute("SELECT COUNT(*) FROM rutas")
    total_rutas = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(distancia_km) FROM rutas")
    prom_dist = cursor.fetchone()[0] or 0

    cursor.execute("SELECT MIN(distancia_km), MAX(distancia_km) FROM rutas")
    row = cursor.fetchone()
    min_dist, max_dist = (row[0] or 0), (row[1] or 0)

    cursor.execute("SELECT AVG(costo) FROM rutas")
    prom_costo = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(costo) FROM rutas")
    total_costo = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM entregas")
    total_entregas = cursor.fetchone()[0]

    datos = [
        ("Total de rutas registradas", total_rutas),
        ("Distancia promedio (km)", f"{prom_dist:.1f}"),
        ("Distancia mínima (km)", f"{min_dist:.1f}"),
        ("Distancia máxima (km)", f"{max_dist:.1f}"),
        ("Costo promedio por ruta (COP)", f"${prom_costo:,.0f}"),
        ("Costo total acumulado (COP)", f"${total_costo:,.0f}"),
        ("Total de entregas registradas", total_entregas),
        ("Fecha de exportación", datetime.now().strftime("%Y-%m-%d %H:%M")),
    ]

    for i, (indicador, valor) in enumerate(datos, start=4):
        ws[f"A{i}"] = indicador
        ws[f"B{i}"] = valor

    ws.column_dimensions["A"].width = 38
    ws.column_dimensions["B"].width = 22


if __name__ == "__main__":
    print("📤 Exportando datos para Power BI...")
    csv1 = exportar_csv_rutas()
    csv2 = exportar_csv_entregas()
    excel = exportar_excel_completo()
    print(f"✅ CSV Rutas:     {csv1}")
    print(f"✅ CSV Entregas:  {csv2}")
    if excel:
        print(f"✅ Excel:         {excel}")
    print("\n💡 Abre Power BI Desktop e importa estos archivos desde:")
    print(f"   Inicio → Obtener datos → Excel / Texto CSV")
