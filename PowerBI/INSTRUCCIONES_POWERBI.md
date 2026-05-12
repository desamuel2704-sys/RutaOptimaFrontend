# 📊 INSTRUCCIONES PARA POWER BI — RUTA ÓPTIMA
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
Generado automáticamente por Ruta Óptima | 2026-05-12 01:50
