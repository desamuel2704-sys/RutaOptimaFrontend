# 🗺️ Ruta Óptima — Sistema de Gestión de Rutas de Entrega

**Materia:** Programación / Periodo 2026-1  
**Proyecto:** MVP Frontend + Backend + Power BI

---

## 📁 Estructura del Proyecto

```
RutaOptima/
├── Backend/
│   ├── database.py       → Conexión y operaciones SQLite
│   ├── logica.py         → Algoritmos y validaciones
│   └── exportar.py       → Exportación para Power BI
├── Frontend/
│   ├── interfaz.py       → GUI con Tkinter
│   └── imagenes/
│       └── logo.png      → Logo de la aplicación (agregar aquí)
├── PowerBI/              → Generado automáticamente
│   ├── rutas.csv
│   ├── vehiculos.csv
│   ├── entregas_detalle.csv
│   ├── kpis_por_ruta.csv
│   └── INSTRUCCIONES_POWERBI.md
├── main.py               → Punto de entrada principal
├── generar_powerbi.py    → Genera datos y archivos para Power BI
├── ruta_optima.db        → Base de datos SQLite (se crea al ejecutar)
└── requirements.txt      → Dependencias
```

---

## ⚙️ Instalación

```bash
pip install -r requirements.txt
```

---

## 🚀 Cómo ejecutar

### 1. Lanzar la aplicación principal
```bash
python main.py
```

### 2. Generar datos y archivos para Power BI
```bash
python generar_powerbi.py
```
Esto crea la carpeta `PowerBI/` con los CSV e instrucciones.

---

## 🖥️ Funcionalidades de la GUI

| Botón | Función |
|-------|---------|
| ✅ Registrar Ruta | Valida campos y guarda en SQLite |
| 🗑️ Limpiar Formulario | Limpia todos los campos |
| ⚡ Calcular automático | Calcula tiempo y costo desde la distancia |
| 📊 Exportar a Power BI | Genera Excel con los datos actuales |
| ⚠️ Borrar todos los datos | Elimina todos los registros (con confirmación) |

---

## 📊 Power BI

1. Ejecuta `python generar_powerbi.py`
2. Abre **Power BI Desktop**
3. Importa los 4 archivos CSV de la carpeta `PowerBI/`
4. Sigue las instrucciones en `INSTRUCCIONES_POWERBI.md`
5. Guarda como `RutaOptima_Dashboard.pbix`

---

## 🖼️ Logo

Coloca tu archivo de logo (`.png` o `.jpg`) en:
```
Frontend/imagenes/logo.png
```
La aplicación lo cargará automáticamente con Pillow.

---

## 📦 Para subir a GitHub

Sube estos archivos/carpetas:
- `Backend/`
- `Frontend/`
- `PowerBI/` (con los CSV generados)
- `main.py`
- `generar_powerbi.py`
- `ruta_optima.db`
- `requirements.txt`
- `README.md`
