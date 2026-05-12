"""
interfaz.py — Interfaz gráfica de Ruta Óptima con Tkinter
Pantalla principal para registrar y gestionar rutas de entrega
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Agregar el directorio raíz al path para importar Backend
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from Backend.database import crear_tablas, insertar_ruta, obtener_rutas, limpiar_rutas
from Backend.logica import validar_campos, calcular_tiempo, calcular_costo, generar_datos_demo
from Backend.exportar import exportar_excel_completo, exportar_csv_rutas

# ─── Colores y fuentes ──────────────────────────────────────────────────────
COLOR_FONDO = "#0A1628"
COLOR_PANEL = "#132040"
COLOR_ACENTO = "#00D4FF"
COLOR_BOTON = "#1A5276"
COLOR_BOTON_HOVER = "#2E86C1"
COLOR_PELIGRO = "#C0392B"
COLOR_TEXTO = "#FFFFFF"
COLOR_TEXTO2 = "#A8C4D8"
COLOR_ENTRADA = "#1C2E45"
FUENTE_TITULO = ("Segoe UI", 18, "bold")
FUENTE_LABEL = ("Segoe UI", 10, "bold")
FUENTE_NORMAL = ("Segoe UI", 10)
FUENTE_PEQUEÑA = ("Segoe UI", 9)


class AppRutaOptima:
    def __init__(self, root):
        self.root = root
        self.root.title("🗺️  Ruta Óptima — Sistema de Gestión de Rutas")
        self.root.configure(bg=COLOR_FONDO)
        self.root.geometry("900x680")
        self.root.resizable(True, True)

        # Inicializar base de datos
        crear_tablas()
        self._cargar_datos_demo_si_vacio()

        self._construir_ui()
        self._actualizar_tabla()

    # ─── Logo con Pillow ─────────────────────────────────────────────────────
    def _cargar_logo(self, frame):
        """Carga el logo usando Pillow si existe, o dibuja un logo SVG simple."""
        logo_paths = [
            os.path.join(os.path.dirname(__file__), "imagenes", "logo.png"),
            os.path.join(os.path.dirname(__file__), "imagenes", "logo.jpg"),
        ]

        logo_cargado = False
        for path in logo_paths:
            if os.path.exists(path):
                try:
                    from PIL import Image, ImageTk
                    img = Image.open(path)
                    img = img.resize((60, 60), Image.LANCZOS)
                    self.logo_img = ImageTk.PhotoImage(img)
                    tk.Label(
                        frame,
                        image=self.logo_img,
                        bg=COLOR_FONDO
                    ).pack(side="left", padx=(20, 10))
                    logo_cargado = True
                    break
                except Exception:
                    pass

        if not logo_cargado:
            # Logo de texto como fallback
            tk.Label(
                frame,
                text="🗺",
                font=("Segoe UI Emoji", 36),
                bg=COLOR_FONDO,
                fg=COLOR_ACENTO
            ).pack(side="left", padx=(20, 10))

    # ─── Construcción de UI ──────────────────────────────────────────────────
    def _construir_ui(self):
        # ── Encabezado ──────────────────────────────────────────────────────
        frame_header = tk.Frame(self.root, bg=COLOR_FONDO, pady=10)
        frame_header.pack(fill="x")

        self._cargar_logo(frame_header)

        frame_titulos = tk.Frame(frame_header, bg=COLOR_FONDO)
        frame_titulos.pack(side="left")

        tk.Label(
            frame_titulos,
            text="RUTA ÓPTIMA",
            font=FUENTE_TITULO,
            bg=COLOR_FONDO,
            fg=COLOR_ACENTO
        ).pack(anchor="w")

        tk.Label(
            frame_titulos,
            text="Sistema de Gestión de Rutas de Entrega",
            font=FUENTE_PEQUEÑA,
            bg=COLOR_FONDO,
            fg=COLOR_TEXTO2
        ).pack(anchor="w")

        # Línea separadora
        tk.Frame(self.root, bg=COLOR_ACENTO, height=2).pack(fill="x", padx=20)

        # ── Panel principal (formulario + tabla) ────────────────────────────
        frame_main = tk.Frame(self.root, bg=COLOR_FONDO)
        frame_main.pack(fill="both", expand=True, padx=20, pady=10)

        # ── Formulario de registro ───────────────────────────────────────────
        frame_form = tk.LabelFrame(
            frame_main,
            text=" 📝 Registrar Nueva Ruta ",
            bg=COLOR_PANEL,
            fg=COLOR_ACENTO,
            font=FUENTE_LABEL,
            bd=1,
            relief="solid"
        )
        frame_form.pack(side="left", fill="y", padx=(0, 10), ipadx=10, ipady=10)

        campos = [
            ("Origen:", "entry_origen"),
            ("Destino:", "entry_destino"),
            ("Distancia (km):", "entry_distancia"),
            ("Tiempo (min):", "entry_tiempo"),
            ("Costo (COP):", "entry_costo"),
        ]

        for label_text, attr_name in campos:
            tk.Label(
                frame_form, text=label_text,
                bg=COLOR_PANEL, fg=COLOR_TEXTO2,
                font=FUENTE_LABEL
            ).pack(anchor="w", padx=10, pady=(8, 0))

            entry = tk.Entry(
                frame_form,
                font=FUENTE_NORMAL,
                bg=COLOR_ENTRADA,
                fg=COLOR_TEXTO,
                insertbackground=COLOR_ACENTO,
                relief="flat",
                width=28
            )
            entry.pack(padx=10, pady=(2, 0), ipady=5)
            setattr(self, attr_name, entry)

        # Botón de auto-calcular tiempo y costo
        tk.Button(
            frame_form,
            text="⚡ Calcular automático",
            command=self._calcular_auto,
            bg="#1A3A4A",
            fg=COLOR_ACENTO,
            font=FUENTE_PEQUEÑA,
            relief="flat",
            cursor="hand2"
        ).pack(pady=(8, 0), fill="x", padx=10)

        # Separador
        tk.Frame(frame_form, bg=COLOR_ACENTO, height=1).pack(fill="x", padx=10, pady=10)

        # ── Botones principales ──────────────────────────────────────────────
        btn_registrar = tk.Button(
            frame_form,
            text="✅  REGISTRAR RUTA",
            command=self._registrar_ruta,
            bg=COLOR_BOTON,
            fg=COLOR_TEXTO,
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            cursor="hand2",
            pady=8,
            activebackground=COLOR_BOTON_HOVER,
            activeforeground=COLOR_TEXTO
        )
        btn_registrar.pack(fill="x", padx=10, pady=(0, 5))

        btn_limpiar = tk.Button(
            frame_form,
            text="🗑️  LIMPIAR FORMULARIO",
            command=self._limpiar_formulario,
            bg="#2D3A4A",
            fg=COLOR_TEXTO2,
            font=FUENTE_LABEL,
            relief="flat",
            cursor="hand2",
            pady=6
        )
        btn_limpiar.pack(fill="x", padx=10, pady=(0, 5))

        btn_exportar = tk.Button(
            frame_form,
            text="📊  EXPORTAR A POWER BI",
            command=self._exportar_powerbi,
            bg="#145A32",
            fg="#ABEBC6",
            font=FUENTE_LABEL,
            relief="flat",
            cursor="hand2",
            pady=6
        )
        btn_exportar.pack(fill="x", padx=10, pady=(0, 5))

        btn_limpiar_bd = tk.Button(
            frame_form,
            text="⚠️  Borrar todos los datos",
            command=self._limpiar_base_datos,
            bg="#3D0C0C",
            fg="#E74C3C",
            font=FUENTE_PEQUEÑA,
            relief="flat",
            cursor="hand2"
        )
        btn_limpiar_bd.pack(fill="x", padx=10, pady=(0, 5))

        # ── Tabla de rutas ───────────────────────────────────────────────────
        frame_tabla = tk.Frame(frame_main, bg=COLOR_FONDO)
        frame_tabla.pack(side="left", fill="both", expand=True)

        tk.Label(
            frame_tabla,
            text="📋 Rutas Registradas",
            font=("Segoe UI", 12, "bold"),
            bg=COLOR_FONDO,
            fg=COLOR_ACENTO
        ).pack(anchor="w", pady=(0, 5))

        # Estilo de la tabla
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background=COLOR_PANEL,
            foreground=COLOR_TEXTO,
            fieldbackground=COLOR_PANEL,
            rowheight=26,
            font=FUENTE_PEQUEÑA
        )
        style.configure(
            "Treeview.Heading",
            background=COLOR_BOTON,
            foreground=COLOR_ACENTO,
            font=("Segoe UI", 9, "bold")
        )
        style.map("Treeview", background=[("selected", COLOR_BOTON_HOVER)])

        columnas = ("ID", "Origen", "Destino", "Distancia (km)", "Tiempo (min)", "Costo (COP)", "Fecha")
        self.tabla = ttk.Treeview(
            frame_tabla,
            columns=columnas,
            show="headings",
            height=20
        )

        anchos = [40, 120, 120, 110, 100, 120, 140]
        for col, ancho in zip(columnas, anchos):
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=ancho, anchor="center")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tabla.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")

        # ── Barra de estado ──────────────────────────────────────────────────
        self.var_estado = tk.StringVar(value="✅ Sistema listo.")
        tk.Label(
            self.root,
            textvariable=self.var_estado,
            bg=COLOR_PANEL,
            fg=COLOR_TEXTO2,
            font=FUENTE_PEQUEÑA,
            anchor="w",
            padx=10
        ).pack(fill="x", side="bottom")

    # ─── Lógica de botones ───────────────────────────────────────────────────
    def _registrar_ruta(self):
        """Valida y guarda una nueva ruta en SQLite."""
        try:
            origen = self.entry_origen.get()
            destino = self.entry_destino.get()
            distancia = self.entry_distancia.get()
            tiempo = self.entry_tiempo.get()
            costo = self.entry_costo.get()

            valido, mensaje = validar_campos(origen, destino, distancia, tiempo, costo)
            if not valido:
                messagebox.showerror("❌ Error de validación", mensaje)
                return

            insertar_ruta(origen, destino, float(distancia), float(tiempo), float(costo))
            self._actualizar_tabla()
            self._limpiar_formulario()
            messagebox.showinfo("✅ Éxito", f"Ruta {origen} → {destino} registrada correctamente.")
            self.var_estado.set(f"✅ Ruta '{origen} → {destino}' guardada.")

        except Exception as e:
            messagebox.showerror("❌ Error inesperado", f"Ocurrió un error al registrar:\n{str(e)}")

    def _limpiar_formulario(self):
        """Limpia todos los campos del formulario."""
        for attr in ["entry_origen", "entry_destino", "entry_distancia",
                     "entry_tiempo", "entry_costo"]:
            getattr(self, attr).delete(0, tk.END)
        self.var_estado.set("🗑️ Formulario limpiado.")

    def _calcular_auto(self):
        """Calcula tiempo y costo automáticamente desde la distancia."""
        try:
            dist = float(self.entry_distancia.get())
            tiempo = calcular_tiempo(dist)
            costo = calcular_costo(dist)
            self.entry_tiempo.delete(0, tk.END)
            self.entry_tiempo.insert(0, str(tiempo))
            self.entry_costo.delete(0, tk.END)
            self.entry_costo.insert(0, str(costo))
            self.var_estado.set(f"⚡ Tiempo y costo calculados para {dist} km.")
        except ValueError:
            messagebox.showwarning("⚠️ Atención", "Ingresa primero una distancia válida (número).")

    def _actualizar_tabla(self):
        """Recarga la tabla con los datos actuales de la BD."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        rutas = obtener_rutas()
        for r in rutas:
            self.tabla.insert("", "end", values=(
                r["id"], r["origen"], r["destino"],
                f"{r['distancia_km']:.1f}",
                f"{r['tiempo_min']:.0f}",
                f"${r['costo']:,.0f}",
                r["fecha_registro"]
            ))

    def _limpiar_base_datos(self):
        """Elimina todos los registros tras confirmación."""
        confirmar = messagebox.askyesno(
            "⚠️ Confirmar",
            "¿Estás seguro de que deseas borrar TODAS las rutas?\nEsta acción no se puede deshacer."
        )
        if confirmar:
            try:
                limpiar_rutas()
                self._actualizar_tabla()
                messagebox.showinfo("✅ Listo", "Todos los registros han sido eliminados.")
                self.var_estado.set("🗑️ Base de datos limpiada.")
            except Exception as e:
                messagebox.showerror("❌ Error", str(e))

    def _exportar_powerbi(self):
        """Exporta los datos a Excel para Power BI."""
        try:
            ruta = exportar_excel_completo()
            if ruta:
                messagebox.showinfo(
                    "📊 Exportación exitosa",
                    f"Archivo Excel generado en:\n{ruta}\n\n"
                    "Abre Power BI Desktop y usa:\n"
                    "Inicio → Obtener datos → Excel"
                )
            else:
                # Exportar CSV como fallback
                from Backend.exportar import exportar_csv_rutas
                ruta = exportar_csv_rutas()
                messagebox.showinfo(
                    "📊 Exportación CSV",
                    f"Archivo CSV generado en:\n{ruta}\n\n"
                    "Instala openpyxl para exportar en Excel:\n"
                    "pip install openpyxl"
                )
            self.var_estado.set("📊 Datos exportados para Power BI.")
        except Exception as e:
            messagebox.showerror("❌ Error al exportar", str(e))

    def _cargar_datos_demo_si_vacio(self):
        """Carga datos de demostración si la BD está vacía."""
        try:
            rutas = obtener_rutas()
            if not rutas:
                from Backend.logica import generar_datos_demo
                for dato in generar_datos_demo():
                    insertar_ruta(*dato)
        except Exception:
            pass


def iniciar():
    """Punto de entrada para lanzar la interfaz."""
    root = tk.Tk()
    app = AppRutaOptima(root)
    root.mainloop()


if __name__ == "__main__":
    iniciar()
