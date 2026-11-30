#No esta el script completo para crear la base de datos, solo el de las tablas. 

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from io import BytesIO
import os
import sys
import subprocess
import json
import csv

import mysql.connector
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter

# ============================================================
# SISTEMA DE GESTIÓN ESCOLAR - PRIMARIA NEZAHUALCÓYOTL
# ============================================================

NEGRO_FONDO = "#121212"
NEGRO_PANEL = "#1E1E1E"
TEXTO_BLANCO = "#F3F4F6"
TEXTO_GRIS = "#9CA3AF"
VINO_PRIMARIO = "#800020"
VINO_HOVER = "#A00028"
VINO_OSCURO = "#500014"
BORDE_COLOR = "#2D2D2D"

# CONEXION MYSQL + CARGA MASIVA
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "primaria_ Nezahualcóyotl"
}

def conectar():
    return mysql.connector.connect(**DB_CONFIG)

def carga_masiva_alumnos(lista_alumnos):
    # lista = [(nombre, grupo), ...] -> mete todo de una y actualiza si ya existe
    if not lista_alumnos:
        return
    con = conectar()
    cur = con.cursor()
    cur.executemany("""
        INSERT INTO alumnos (nombre, grupo)
        VALUES (%s, %s)
        ON DUPLICATE KEY UPDATE grupo = VALUES(grupo)
    """, lista_alumnos)
    con.commit()
    cur.close()
    con.close()

def carga_masiva_docentes(lista_docentes):
    if not lista_docentes:
        return
    con = conectar()
    cur = con.cursor()
    cur.executemany("""
        INSERT INTO docentes (usuario, password, grupo)
        VALUES (%s, %s, %s)
        ON DUPLICATE KEY UPDATE password = VALUES(password), grupo = VALUES(grupo)
    """, lista_docentes)
    con.commit()
    cur.close()
    con.close()

def carga_masiva_reportes(lista_reportes):
    if not lista_reportes:
        return
    con = conectar()
    cur = con.cursor()
    cur.executemany("""
        INSERT INTO reportes (alumno, grado, docente, fecha, tipo, riesgo, descripcion, accion)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, lista_reportes)
    con.commit()
    cur.close()
    con.close()

def cargar_datos_iniciales_masivo():
    # Al abrir, mete TODOS tus alumnos y docentes de una y los actualiza
    try:
        alumnos_inicial = [(nombre, "1° A") for nombre in ALUMNOS]
        carga_masiva_alumnos(alumnos_inicial)
        docentes_inicial = [(u, d["password"], d["grupo"] if d["grupo"] else "") for u, d in CREDENCIALES.items()]
        carga_masiva_docentes(docentes_inicial)
    except Exception as e:
        print("No se pudo hacer carga inicial:", e)

def importar_csv_masivo():
    # Carga masiva desde CSV / Excel con columnas: nombre,grupo
    archivo = filedialog.askopenfilename(filetypes=[("CSV / Excel", "*.csv *.xlsx")])
    if not archivo:
        return
    datos = []
    try:
        if archivo.endswith(".csv"):
            with open(archivo, encoding="utf-8-sig") as f:
                lector = csv.DictReader(f)
                for fila in lector:
                    fila_low = {str(k).lower().strip(): v for k, v in fila.items() if k}
                    nombre = str(fila_low.get("nombre", "")).strip()
                    grupo = str(fila_low.get("grupo", "1° A")).strip()
                    if nombre:
                        datos.append((nombre, grupo))
        else:
            import pandas as pd
            df = pd.read_excel(archivo)
            df.columns = [str(c).lower().strip() for c in df.columns]
            for _, fila in df.iterrows():
                nombre = str(fila.get("nombre", "")).strip()
                grupo = str(fila.get("grupo", "1° A")).strip()
                if nombre and nombre != "nan":
                    datos.append((nombre, grupo))
    except Exception as e:
        messagebox.showerror("Error", f"No se pudo leer el archivo:\n{e}")
        return

    if not datos:
        messagebox.showwarning("Vacío", "No se encontraron alumnos. Revisa que tenga columnas: nombre,grupo")
        return

    try:
        for i in range(0, len(datos), 1000):
            lote = datos[i:i+1000]
            carga_masiva_alumnos(lote)
            for nombre, grupo in lote:
                if nombre not in ALUMNOS:
                    ALUMNOS.append(nombre)
                for g in GRADOS:
                    ESTADOS[g][nombre] = "Asistio"
                    INCIDENCIAS[g][nombre] = None
        messagebox.showinfo("Carga masiva lista", f"Se cargaron / actualizaron {len(datos)} alumnos de golpe en MySQL.")
        mostrar_gestion_directivo()
    except Exception as e:
        messagebox.showerror("Error MySQL", f"No se pudo cargar:\n{e}")

# ============================================================
# FIN CARGA MASIVA
# ============================================================

CREDENCIALES = {
    "docente1": {"password": "clave123", "grupo": "1° A"},
    "docente2": {"password": "clave456", "grupo": "2° A"},
    "docente3": {"password": "clave789", "grupo": "3° A"},
    "docente4": {"password": "passABC", "grupo": "4° A"},
    "docente5": {"password": "passDEF", "grupo": "5° A"},
    "docente6": {"password": "passGHI", "grupo": "6° A"},
    "director": {"password": "admin2026", "grupo": None},
}

usuario_activo = {"user": None, "grupo": None, "rol": None}

ALUMNOS = [
    "Ana Lopez Martinez", "Luis Garcia Torres",
    "Maria Perez Hernandez", "Jose Torres Ruiz",
    "Carlos Ruiz Sanchez", "Sofia Ramirez Lopez",
    "Diego Flores Gomez", "Valeria Mendoza Ortiz",
    "Miguel Angel Cruz", "Fernanda Jimenez Vega",
    "Jorge Castillo Reyes", "Camila Morales Diaz",
    "Emiliano Vargas Leon", "Regina Soto Campos",
    "Santiago Aguilar Luna", "Ximena Herrera Rios",
    "Gael Medina Rojas", "Renata Dominguez Paz",
    "Matias Ortega Bravo", "Victoria Alvarez Solis",
    "Leonardo Ponce Silva", "Isabella Chavez Nunez",
    "Sebastian Figueroa Mora", "Julieta Navarro Pena",
    "Emilio Guerrero Fuentes", "Mia Velazquez Cordero",
    "Iker Salinas Delgado", "Zoe Contreras Espinoza",
    "Daniel Espinosa Lara", "Luciana Benitez Tapia"
]

GRADOS = ["1° A", "2° A", "3° A", "4° A", "5° A", "6° A"]
TIPOS_INCIDENCIA = ["Inasistencia", "Retardo", "No entrega tareas", "Conducta", "Otro"]

ESTADOS = {g: {a: "Asistio" for a in ALUMNOS} for g in GRADOS}
INCIDENCIAS = {g: {a: None for a in ALUMNOS} for g in GRADOS}
REPORTES = []
JUSTIFICANTES = []

# ============================================================
# HISTORIAL PERMANENTE DE CARTAS COMPROMISO
# ============================================================

ARCHIVO_HISTORIAL_CARTAS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "historial_cartas.json"
)

def cargar_historial_cartas():
    """Carga las cartas guardadas anteriormente."""
    if os.path.exists(ARCHIVO_HISTORIAL_CARTAS):
        try:
            with open(ARCHIVO_HISTORIAL_CARTAS, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
                return datos if isinstance(datos, list) else []
        except (json.JSONDecodeError, OSError):
            return []
    return []

CARTAS_COMPROMISO = cargar_historial_cartas()

def guardar_historial_cartas():
    """Guarda el historial de cartas en un archivo JSON."""
    with open(ARCHIVO_HISTORIAL_CARTAS, "w", encoding="utf-8") as archivo:
        json.dump(
            CARTAS_COMPROMISO,
            archivo,
            ensure_ascii=False,
            indent=4
        )

# Carga masiva inicial al arrancar
cargar_datos_iniciales_masivo()

# ---------------------- VENTANA PRINCIPAL ----------------------

ventana = tk.Tk()
ventana.title("Sistema de Gestión Escolar - Primaria Nezahualcóyotl")
ventana.geometry("1024x680")
ventana.minsize(800, 500)

try:
    ventana.state("zoomed")
except tk.TclError:
    pass

ventana.configure(bg=NEGRO_FONDO)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "TCombobox",
    fieldbackground=NEGRO_PANEL,
    background=VINO_PRIMARIO,
    foreground=TEXTO_BLANCO
)

style.map(
    "TCombobox",
    fieldbackground=[("readonly", NEGRO_PANEL)],
    foreground=[("readonly", TEXTO_BLANCO)]
)

style.configure(
    "Treeview",
    background=NEGRO_PANEL,
    foreground=TEXTO_BLANCO,
    fieldbackground=NEGRO_PANEL,
    rowheight=25
)

style.configure(
    "Treeview.Heading",
    background=VINO_OSCURO,
    foreground=TEXTO_BLANCO
)

style.map("Treeview", background=[("selected", VINO_PRIMARIO)])

header = tk.Frame(ventana, bg=VINO_OSCURO, height=70)
header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="PRIMARIA NEZAHUALCÓYOTL",
    bg=VINO_OSCURO,
    fg=TEXTO_BLANCO,
    font=("Segoe UI", 15, "bold")
).pack(side="left", padx=25)

contenido = tk.Frame(ventana, bg=NEGRO_FONDO)
contenido.pack(fill="both", expand=True)

def cerrar_sesion():
    usuario_activo.update({"user": None, "grupo": None, "rol": None})
    mostrar_login()

btn_salir = tk.Button(
    header,
    text="Cerrar sesión",
    command=cerrar_sesion,
    bg=VINO_OSCURO,
    fg=TEXTO_BLANCO,
    activebackground=VINO_PRIMARIO,
    activeforeground=TEXTO_BLANCO,
    font=("Segoe UI", 10, "bold"),
    bd=0,
    cursor="hand2"
)

tk.Frame(ventana, bg=VINO_PRIMARIO, height=3).pack(fill="x")

# ---------------------- UTILIDADES ----------------------

def limpiar_contenido():
    for widget in contenido.winfo_children():
        widget.destroy()

def titulo(texto, subtitulo=""):
    tk.Label(
        contenido,
        text=texto,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 20, "bold")
    ).pack(anchor="w", padx=25, pady=(15, 2))

    if subtitulo:
        tk.Label(
            contenido,
            text=subtitulo,
            bg=NEGRO_FONDO,
            fg=TEXTO_GRIS,
            font=("Segoe UI", 10)
        ).pack(anchor="w", padx=27, pady=(0, 10))

def boton(parent, texto, comando, principal=False):
    return tk.Button(
        parent,
        text=texto,
        command=comando,
        bg=VINO_PRIMARIO if principal else NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        activebackground=VINO_HOVER if principal else BORDE_COLOR,
        activeforeground=TEXTO_BLANCO,
        font=("Segoe UI", 9, "bold"),
        bd=0,
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=7
    )

def campo(parent, texto, variable, fila, opciones=None, readonly=False):
    tk.Label(
        parent,
        text=texto + ":",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=fila, column=0, sticky="w", padx=5, pady=5)

    if opciones is not None:
        widget = ttk.Combobox(
            parent,
            textvariable=variable,
            values=opciones,
            state="readonly" if readonly else "normal"
        )
    else:
        widget = tk.Entry(
            parent,
            textvariable=variable,
            bg=NEGRO_FONDO,
            fg=TEXTO_BLANCO,
            insertbackground=TEXTO_BLANCO,
            relief="flat"
        )

    widget.grid(row=fila, column=1, sticky="ew", padx=10, pady=5, ipady=4)
    return widget

def resumen_grado(grado):
    estados = ESTADOS[grado]
    presentes = sum(v == "Asistio" for v in estados.values())
    faltas = sum(v == "Falto" for v in estados.values())
    retardos = sum(v == "Retardo" for v in estados.values())
    marcadas = sum(bool(v) for v in INCIDENCIAS[grado].values())

    reportadas = sum(
        1 for r in REPORTES
        if r.get("Grado") == grado and r.get("Tipo") != "Retardo"
    )

    return presentes, faltas, retardos, marcadas + reportadas

def tarjeta(parent, etiqueta, numero, detalle=""):
    caja = tk.Frame(
        parent,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=12,
        pady=9
    )
    caja.pack(side="left", expand=True, fill="both", padx=4)

    tk.Label(
        caja,
        text=etiqueta,
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS,
        font=("Segoe UI", 9, "bold")
    ).pack(anchor="w")

    tk.Label(
        caja,
        text=str(numero),
        bg=NEGRO_PANEL,
        fg="#E57373",
        font=("Segoe UI", 21, "bold")
    ).pack(anchor="w")

    tk.Label(
        caja,
        text=detalle,
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS,
        font=("Segoe UI", 8)
    ).pack(anchor="w")

# ---------------------- LOGIN ----------------------

def mostrar_login():
    limpiar_contenido()
    btn_salir.pack_forget()

    caja = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=35,
        pady=30
    )
    caja.place(relx=0.5, rely=0.5, anchor="center", width=400)

    tk.Label(
        caja,
        text="INICIAR SESIÓN",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 18, "bold")
    ).pack(pady=(0, 20))

    tk.Label(
        caja,
        text="Usuario",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS
    ).pack(anchor="w")

    usuario = tk.Entry(
        caja,
        font=("Segoe UI", 11),
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO,
        relief="flat"
    )
    usuario.pack(fill="x", pady=6, ipady=7)

    tk.Label(
        caja,
        text="Contraseña",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS
    ).pack(anchor="w")

    contrasena = tk.Entry(
        caja,
        font=("Segoe UI", 11),
        show="*",
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO,
        relief="flat"
    )
    contrasena.pack(fill="x", pady=6, ipady=7)

    tk.Label(
        caja,
        text="Usuarios: docente1 a docente6 o director.",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS,
        font=("Segoe UI", 8)
    ).pack(anchor="w", pady=8)

    def entrar():
        user = usuario.get().strip()
        pwd = contrasena.get()

        if user in CREDENCIALES and CREDENCIALES[user]["password"] == pwd:
            usuario_activo["user"] = user
            usuario_activo["grupo"] = CREDENCIALES[user]["grupo"]
            usuario_activo["rol"] = "Director" if user == "director" else "Docente"

            btn_salir.pack(side="right", padx=25)

            if usuario_activo["rol"] == "Director":
                mostrar_directivo()
            else:
                mostrar_menu_docente()
        else:
            messagebox.showerror(
                "Acceso denegado",
                "Usuario o contraseña incorrectos."
            )

    boton(caja, "ENTRAR", entrar, True).pack(fill="x", pady=(12, 0))
    contrasena.bind("<Return>", lambda e: entrar())
    usuario.focus_set()

# ---------------------- MENÚ DOCENTE ----------------------

def mostrar_menu_docente():
    limpiar_contenido()

    titulo(
        f"Bienvenido, Docente ({usuario_activo['user'].upper()} - "
        f"Grupo asignado: {usuario_activo['grupo']})",
        "Selecciona el módulo que deseas utilizar."
    )

    opciones = [
        (
            "CONTROL DE ASISTENCIA",
            "Registra presentes, faltas, retardos e incidencias.",
            mostrar_asistencia
        ),
        (
            "REPORTES Y ALERTAS",
            "Registra incidencias detalladas para Dirección.",
            mostrar_reportes
        ),
        (
            "RESUMEN GENERAL",
            "Consulta el resumen general de la escuela.",
            mostrar_resumen_docente
        )
    ]

    for nombre, descripcion, comando in opciones:
        caja = tk.Frame(
            contenido,
            bg=NEGRO_PANEL,
            highlightbackground=BORDE_COLOR,
            highlightthickness=1,
            padx=20,
            pady=15
        )
        caja.pack(fill="x", padx=25, pady=7)

        tk.Label(
            caja,
            text=nombre,
            bg=NEGRO_PANEL,
            fg=TEXTO_BLANCO,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        tk.Label(
            caja,
            text=descripcion,
            bg=NEGRO_PANEL,
            fg=TEXTO_GRIS,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=4)

        boton(caja, "ABRIR MÓDULO", comando, True).pack(anchor="e")

# ---------------------- ASISTENCIA ----------------------

def mostrar_asistencia():
    limpiar_contenido()
    grupo = usuario_activo["grupo"]

    titulo(
        f"Control de asistencia - Grupo {grupo}",
        "Marca el estado de cada alumno y registra las incidencias."
    )

    busqueda = tk.StringVar()

    barra_busqueda = tk.Frame(contenido, bg=NEGRO_FONDO)
    barra_busqueda.pack(fill="x", padx=25, pady=5)

    tk.Label(
        barra_busqueda,
        text="Buscar alumno:",
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO
    ).pack(side="left", padx=(0, 8))

    tk.Entry(
        barra_busqueda,
        textvariable=busqueda,
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO,
        relief="flat",
        width=30
    ).pack(side="left", ipady=5)

    resumen = tk.Frame(contenido, bg=NEGRO_FONDO)
    resumen.pack(fill="x", padx=18, pady=7)

    cont = tk.Frame(contenido, bg=NEGRO_PANEL)
    cont.pack(fill="both", expand=True, padx=25, pady=5)

    lienzo = tk.Canvas(cont, bg=NEGRO_PANEL, highlightthickness=0)
    scroll = ttk.Scrollbar(cont, orient="vertical", command=lienzo.yview)
    lista = tk.Frame(lienzo, bg=NEGRO_PANEL)

    win = lienzo.create_window((0, 0), window=lista, anchor="nw")

    lista.bind(
        "<Configure>",
        lambda e: lienzo.configure(scrollregion=lienzo.bbox("all"))
    )
    lienzo.bind(
        "<Configure>",
        lambda e: lienzo.itemconfigure(win, width=e.width)
    )

    lienzo.configure(yscrollcommand=scroll.set)
    lienzo.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    def actualizar_resumen():
        for w in resumen.winfo_children():
            w.destroy()

        p, f, r, i = resumen_grado(grupo)

        tarjeta(resumen, "ASISTIERON", p, "Presentes")
        tarjeta(resumen, "FALTARON", f, "Inasistencias")
        tarjeta(resumen, "RETARDOS", r, "Llegadas tarde")
        tarjeta(resumen, "INCIDENCIAS", i, "Alumnos reportados")

    def cargar(filtro=""):
        for w in lista.winfo_children():
            w.destroy()

        encabezado = tk.Frame(lista, bg=VINO_OSCURO)
        encabezado.pack(fill="x")

        for texto, ancho in [
            ("ALUMNO", 28),
            ("ESTADO", 30),
            ("INCIDENCIA", 12),
            ("TIPO DE INCIDENCIA", 23)
        ]:
            tk.Label(
                encabezado,
                text=texto,
                width=ancho,
                anchor="w",
                bg=VINO_OSCURO,
                fg=TEXTO_BLANCO,
                font=("Segoe UI", 9, "bold")
            ).pack(side="left", padx=5, pady=8)

        for indice, alumno in enumerate(ALUMNOS):
            if filtro and filtro.lower() not in alumno.lower():
                continue

            color = "#161616" if indice % 2 else NEGRO_PANEL
            fila = tk.Frame(lista, bg=color)
            fila.pack(fill="x")

            tk.Label(
                fila,
                text=f"{indice + 1:02d}. {alumno}",
                width=28,
                anchor="w",
                bg=color,
                fg=TEXTO_BLANCO,
                font=("Segoe UI", 9)
            ).pack(side="left", padx=5, pady=6)

            estado = tk.StringVar(
                value=ESTADOS[grupo].get(alumno, "Asistio")
            )

            def cambiar_estado(n=alumno, v=estado):
                ESTADOS[grupo][n] = v.get()
                actualizar_resumen()

            for texto, valor in [
                ("Asistió", "Asistio"),
                ("Faltó", "Falto"),
                ("Retardo", "Retardo")
            ]:
                tk.Radiobutton(
                    fila,
                    text=texto,
                    variable=estado,
                    value=valor,
                    command=cambiar_estado,
                    bg=color,
                    fg=TEXTO_BLANCO,
                    selectcolor=VINO_PRIMARIO,
                    activebackground=color,
                    activeforeground=TEXTO_BLANCO,
                    font=("Segoe UI", 8)
                ).pack(side="left", padx=2)

            actual = INCIDENCIAS[grupo].get(alumno)
            marcada = tk.BooleanVar(value=bool(actual))
            tipo = tk.StringVar(value=actual or TIPOS_INCIDENCIA[0])

            combo = ttk.Combobox(
                fila,
                textvariable=tipo,
                values=TIPOS_INCIDENCIA,
                state="readonly" if actual else "disabled",
                width=17
            )

            def cambiar_inc(n=alumno, chk=marcada, var=tipo, cb=combo):
                cb.configure(state="readonly" if chk.get() else "disabled")
                INCIDENCIAS[grupo][n] = var.get() if chk.get() else None
                actualizar_resumen()

            tk.Checkbutton(
                fila,
                text="Sí",
                variable=marcada,
                command=cambiar_inc,
                bg=color,
                fg=TEXTO_BLANCO,
                selectcolor=VINO_PRIMARIO,
                activebackground=color,
                activeforeground=TEXTO_BLANCO
            ).pack(side="left", padx=5)

            def cambiar_tipo(event=None, n=alumno, var=tipo):
                INCIDENCIAS[grupo][n] = var.get()
                actualizar_resumen()

            combo.bind("<<ComboboxSelected>>", cambiar_tipo)
            combo.pack(side="left", padx=5)

    busqueda.trace_add("write", lambda *_: cargar(busqueda.get()))
    cargar()

    acciones = tk.Frame(contenido, bg=NEGRO_FONDO)
    acciones.pack(anchor="e", padx=25, pady=7)

    boton(acciones, "ANTERIOR", mostrar_menu_docente).pack()

# ---------------------- REPORTES ----------------------

def mostrar_reportes():
    limpiar_contenido()
    titulo("Reportes y alertas", "Registra la incidencia y su nivel de riesgo.")

    caja = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=20,
        pady=12
    )
    caja.pack(fill="both", expand=True, padx=25, pady=8)
    caja.columnconfigure(1, weight=1)

    alumno = tk.StringVar()
    grupo = tk.StringVar(value=usuario_activo["grupo"] or GRADOS[0])
    docente = tk.StringVar(value=usuario_activo["user"])
    fecha = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
    tipo = tk.StringVar(value=TIPOS_INCIDENCIA[0])
    riesgo = tk.StringVar(value="Medio")

    campo(caja, "Alumno", alumno, 0, ALUMNOS)
    campo(caja, "Grado y grupo", grupo, 1, GRADOS, usuario_activo["rol"] == "Docente")
    campo(caja, "Docente", docente, 2, None, usuario_activo["rol"] == "Docente")
    campo(caja, "Fecha", fecha, 3)
    campo(caja, "Incidencia ocurrida", tipo, 4, TIPOS_INCIDENCIA, True)
    campo(caja, "Nivel de riesgo", riesgo, 5, ["Bajo", "Medio", "Alto"], True)

    tk.Label(
        caja,
        text="Descripción:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=6, column=0, sticky="nw", padx=5, pady=5)

    descripcion = tk.Text(
        caja,
        height=3,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO,
        relief="flat"
    )
    descripcion.grid(row=6, column=1, sticky="ew", padx=10, pady=5)

    tk.Label(
        caja,
        text="Acción propuesta:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=7, column=0, sticky="nw", padx=5, pady=5)

    accion = tk.Text(
        caja,
        height=2,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO,
        relief="flat"
    )
    accion.grid(row=7, column=1, sticky="ew", padx=10, pady=5)

    apercibimiento = tk.BooleanVar()
    plan = tk.BooleanVar()

    tk.Checkbutton(
        caja,
        text="Generar apercibimiento",
        variable=apercibimiento,
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        selectcolor=VINO_PRIMARIO
    ).grid(row=8, column=1, sticky="w", padx=10)

    tk.Checkbutton(
        caja,
        text="Generar plan de recuperación",
        variable=plan,
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        selectcolor=VINO_PRIMARIO
    ).grid(row=9, column=1, sticky="w", padx=10)

    def generar():
        if not alumno.get().strip() or not docente.get().strip():
            messagebox.showwarning(
                "Falta información",
                "Completa el alumno y el docente."
            )
            return

        rep = {
            "Alumno": alumno.get().strip(),
            "Grado": grupo.get(),
            "Docente": docente.get().strip(),
            "Fecha": fecha.get(),
            "Tipo": tipo.get(),
            "Riesgo": riesgo.get(),
            "Descripción": descripcion.get("1.0", "end").strip(),
            "Acción": accion.get("1.0", "end").strip(),
            "Apercibimiento": apercibimiento.get(),
            "Plan de recuperación": plan.get()
        }

        REPORTES.append(rep)
        # Guardar en MySQL
        try:
            carga_masiva_reportes([(rep["Alumno"], rep["Grado"], rep["Docente"], rep["Fecha"], rep["Tipo"], rep["Riesgo"], rep["Descripción"], rep["Acción"])])
        except Exception as e:
            print("No se guardo en MySQL:", e)

        if rep["Grado"] in ESTADOS and rep["Alumno"] in ESTADOS[rep["Grado"]]:
            if rep["Tipo"] == "Inasistencia":
                ESTADOS[rep["Grado"]][rep["Alumno"]] = "Falto"
            elif rep["Tipo"] == "Retardo":
                ESTADOS[rep["Grado"]][rep["Alumno"]] = "Retardo"
            else:
                INCIDENCIAS[rep["Grado"]][rep["Alumno"]] = rep["Tipo"]

        messagebox.showinfo(
            "Reporte generado",
            f"Reporte registrado.\nTotal en esta sesión: {len(REPORTES)}"
        )

    acciones = tk.Frame(caja, bg=NEGRO_PANEL)
    acciones.grid(row=10, column=0, columnspan=2, pady=10)

    boton(acciones, "GENERAR REPORTE", generar, True).pack(side="left", padx=5)
    boton(acciones, "ANTERIOR", mostrar_menu_docente).pack(side="left", padx=5)

# ---------------------- JUSTIFICANTES ----------------------

def mostrar_justificante():
    if usuario_activo["rol"] != "Director":
        messagebox.showwarning(
            "Acceso restringido",
            "Solo el director puede generar justificantes."
        )
        return

    limpiar_contenido()
    titulo(
        "Generar justificante (Dirección)",
        "Completa los datos de la inasistencia."
    )

    caja = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=20,
        pady=12
    )
    caja.pack(fill="both", expand=True, padx=25, pady=8)
    caja.columnconfigure(1, weight=1)

    variables = {
        "Alumno": tk.StringVar(),
        "Grado y grupo": tk.StringVar(value=GRADOS[0]),
        "Emitido por": tk.StringVar(value=usuario_activo["user"]),
        "Fecha de falta": tk.StringVar(value=datetime.now().strftime("%d/%m/%Y")),
        "Días de ausencia": tk.StringVar(value="1"),
        "Motivo": tk.StringVar(value="Enfermedad"),
        "Tutor": tk.StringVar(),
        "Teléfono": tk.StringVar()
    }

    for i, (nombre, var) in enumerate(variables.items()):
        opciones = None

        if nombre == "Alumno":
            opciones = ALUMNOS
        elif nombre == "Grado y grupo":
            opciones = GRADOS
        elif nombre == "Motivo":
            opciones = [
                "Enfermedad",
                "Cita médica",
                "Asunto familiar",
                "Trámite",
                "Otro"
            ]

        if nombre == "Emitido por":
            campo(caja, nombre, var, i)
            caja.grid_slaves(row=i, column=1)[0].configure(state="readonly")
        elif opciones:
            campo(caja, nombre, var, i, opciones, nombre != "Alumno")
        else:
            campo(caja, nombre, var, i)

    tk.Label(
        caja,
        text="Descripción:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=8, column=0, sticky="nw", padx=5, pady=5)

    descripcion = tk.Text(
        caja,
        height=3,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        relief="flat"
    )
    descripcion.grid(row=8, column=1, sticky="ew", padx=10, pady=5)

    def generar():
        if not variables["Alumno"].get().strip() or not variables["Tutor"].get().strip():
            messagebox.showwarning(
                "Falta información",
                "Completa el alumno y el tutor."
            )
            return

        datos = {k: v.get().strip() for k, v in variables.items()}
        datos["Descripción"] = descripcion.get("1.0", "end").strip()

        JUSTIFICANTES.append(datos)

        messagebox.showinfo(
            "Justificante registrado",
            "El justificante quedó registrado en esta sesión."
        )

    acciones = tk.Frame(caja, bg=NEGRO_PANEL)
    acciones.grid(row=9, column=0, columnspan=2, pady=10)

    boton(acciones, "GENERAR JUSTIFICANTE", generar, True).pack(side="left", padx=5)
    boton(acciones, "ANTERIOR", mostrar_directivo).pack(side="left", padx=5)

# ---------------------- CARTA COMPROMISO PDF ----------------------

def dibujar_texto_ajustado(
    lienzo,
    texto,
    x,
    y,
    ancho_maximo,
    fuente="Helvetica",
    tamano_maximo=9,
    tamano_minimo=6.5
):
    """Reduce automáticamente la letra para que el texto quepa en su espacio."""
    from reportlab.pdfbase.pdfmetrics import stringWidth

    texto = str(texto or "").strip()
    tamano = tamano_maximo

    while tamano > tamano_minimo and stringWidth(texto, fuente, tamano) > ancho_maximo:
        tamano -= 0.25

    lienzo.setFont(fuente, max(tamano, tamano_minimo))
    lienzo.drawString(x, y, texto)

def generar_pdf_carta(datos):
    """Escribe fecha, alumno y grado sobre la plantilla PDF original."""
    base = os.path.dirname(os.path.abspath(__file__))
    plantilla = os.path.join(base, "cartacompromiso.pdf")

    if not os.path.exists(plantilla):
        plantilla = filedialog.askopenfilename(
            title="Selecciona la plantilla cartacompromiso.pdf",
            filetypes=[("Archivo PDF", "*.pdf")]
        )

        if not plantilla:
            return None

    lector = PdfReader(plantilla)

    if not lector.pages:
        raise ValueError("La plantilla PDF no contiene páginas.")

    pagina = lector.pages[0]
    ancho = float(pagina.mediabox.width)
    alto = float(pagina.mediabox.height)

    memoria = BytesIO()
    lienzo = canvas.Canvas(memoria, pagesize=(ancho, alto))
    lienzo.setFillColorRGB(0, 0, 0)

    dibujar_texto_ajustado(
        lienzo,
        datos.get("Fecha", ""),
        398,
        alto - 82,
        ancho_maximo=125,
        tamano_maximo=9,
        tamano_minimo=7
    )

    dibujar_texto_ajustado(
        lienzo,
        datos.get("Alumno", ""),
        170,
        alto - 163,
        ancho_maximo=max(120, ancho - 205),
        tamano_maximo=9,
        tamano_minimo=6.5
    )

    dibujar_texto_ajustado(
        lienzo,
        datos.get("Grado", ""),
        143,
        alto - 189,
        ancho_maximo=220,
        tamano_maximo=9,
        tamano_minimo=7
    )

    lienzo.save()
    memoria.seek(0)

    capa = PdfReader(memoria)
    pagina.merge_page(capa.pages[0])

    escritor = PdfWriter()
    escritor.add_page(pagina)

    for p in lector.pages[1:]:
        escritor.add_page(p)

    ruta = filedialog.asksaveasfilename(
        title="Guardar carta compromiso",
        defaultextension=".pdf",
        initialfile="Carta_Compromiso.pdf",
        filetypes=[("Archivo PDF", "*.pdf")]
    )

    if not ruta:
        return None

    with open(ruta, "wb") as archivo:
        escritor.write(archivo)

    return ruta

def abrir_archivo_pdf(ruta):
    """Abre un PDF con el programa predeterminado del equipo."""
    if not ruta or not os.path.exists(ruta):
        messagebox.showwarning(
            "Archivo no encontrado",
            "No se encontró el archivo PDF en la ubicación guardada."
        )
        return

    try:
        if sys.platform.startswith("win"):
            os.startfile(ruta)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", ruta])
        else:
            subprocess.Popen(["xdg-open", ruta])
    except Exception as error:
        messagebox.showerror(
            "No se pudo abrir",
            f"No fue posible abrir el PDF.\n\nDetalle: {error}"
        )

def mostrar_historial_cartas():
    """Muestra todas las cartas compromiso guardadas anteriormente."""
    if usuario_activo["rol"] != "Director":
        messagebox.showwarning(
            "Acceso restringido",
            "Solo el director puede consultar las cartas compromiso."
        )
        return

    limpiar_contenido()

    titulo(
        "Historial de cartas compromiso",
        "Consulta y abre los archivos PDF generados anteriormente."
    )

    panel = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=12,
        pady=12
    )
    panel.pack(fill="both", expand=True, padx=25, pady=10)

    columnas = ("Alumno", "Grado", "Tutor", "Fecha", "Motivo")

    tabla = ttk.Treeview(
        panel,
        columns=columnas,
        show="headings",
        selectmode="browse"
    )

    tabla.heading("Alumno", text="Alumno")
    tabla.heading("Grado", text="Grado y grupo")
    tabla.heading("Tutor", text="Padre / Madre / Tutor")
    tabla.heading("Fecha", text="Fecha")
    tabla.heading("Motivo", text="Motivo")

    tabla.column("Alumno", width=190, minwidth=120)
    tabla.column("Grado", width=100, minwidth=80, anchor="center")
    tabla.column("Tutor", width=190, minwidth=120)
    tabla.column("Fecha", width=100, minwidth=80, anchor="center")
    tabla.column("Motivo", width=180, minwidth=120)

    scroll_y = ttk.Scrollbar(
        panel,
        orient="vertical",
        command=tabla.yview
    )

    scroll_x = ttk.Scrollbar(
        panel,
        orient="horizontal",
        command=tabla.xview
    )

    tabla.configure(
        yscrollcommand=scroll_y.set,
        xscrollcommand=scroll_x.set
    )

    tabla.pack(side="top", fill="both", expand=True)
    scroll_y.pack(side="right", fill="y")
    scroll_x.pack(side="bottom", fill="x")

    def cargar_tabla():
        tabla.delete(*tabla.get_children())

        for indice, carta in enumerate(CARTAS_COMPROMISO):
            tabla.insert(
                "",
                "end",
                iid=str(indice),
                values=(
                    carta.get("Alumno", ""),
                    carta.get("Grado", ""),
                    carta.get("Tutor", ""),
                    carta.get("Fecha", ""),
                    carta.get("Motivo", "")
                )
            )

        contador.config(
            text=f"Total de cartas registradas: {len(CARTAS_COMPROMISO)}"
        )

    def abrir_seleccionada(event=None):
        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Selecciona una carta",
                "Primero selecciona una carta del historial."
            )
            return

        indice = int(seleccion[0])
        carta = CARTAS_COMPROMISO[indice]
        ruta = carta.get("PDF", "")

        abrir_archivo_pdf(ruta)

    def ver_detalles():
        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Selecciona una carta",
                "Primero selecciona una carta del historial."
            )
            return

        indice = int(seleccion[0])
        carta = CARTAS_COMPROMISO[indice]

        detalles = (
            f"Alumno: {carta.get('Alumno', '')}\n"
            f"Grado: {carta.get('Grado', '')}\n"
            f"Tutor: {carta.get('Tutor', '')}\n"
            f"Fecha: {carta.get('Fecha', '')}\n"
            f"Motivo: {carta.get('Motivo', '')}\n"
            f"Compromiso: {carta.get('Compromiso', '')}\n"
            f"Observaciones: {carta.get('Observaciones', '')}\n"
            f"Director: {carta.get('Director', '')}\n\n"
            f"Archivo PDF: {carta.get('PDF', '')}"
        )

        messagebox.showinfo("Detalles de la carta", detalles)

    tabla.bind("<Double-1>", abrir_seleccionada)

    contador = tk.Label(
        contenido,
        text="",
        bg=NEGRO_FONDO,
        fg=TEXTO_GRIS,
        font=("Segoe UI", 9)
    )
    contador.pack(anchor="w", padx=28, pady=(0, 5))

    cargar_tabla()

    acciones = tk.Frame(contenido, bg=NEGRO_FONDO)
    acciones.pack(fill="x", padx=25, pady=8)

    boton(
        acciones,
        "ABRIR CARTA PDF",
        abrir_seleccionada,
        True
    ).pack(side="left", padx=4)

    boton(
        acciones,
        "VER DETALLES",
        ver_detalles
    ).pack(side="left", padx=4)

    boton(
        acciones,
        "ACTUALIZAR HISTORIAL",
        cargar_tabla
    ).pack(side="left", padx=4)

    boton(
        acciones,
        "ANTERIOR",
        mostrar_carta_compromiso
    ).pack(side="right", padx=4)

def mostrar_carta_compromiso():
    if usuario_activo["rol"] != "Director":
        messagebox.showwarning(
            "Acceso restringido",
            "Solo el director puede generar cartas compromiso."
        )
        mostrar_menu_docente()
        return

    limpiar_contenido()

    titulo(
        "Generar carta compromiso (Dirección)",
        "Completa los datos. El sistema colocará fecha, alumno y grupo en la plantilla PDF."
    )

    caja = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=20,
        pady=12
    )
    caja.pack(fill="both", expand=True, padx=25, pady=8)
    caja.columnconfigure(1, weight=1)

    alumno_var = tk.StringVar()
    grado_var = tk.StringVar(value=GRADOS[0])
    tutor_var = tk.StringVar()
    fecha_var = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
    motivo_var = tk.StringVar(value="Conducta")
    compromisos_var = tk.StringVar(
        value="Asistencia puntual y seguimiento diario en casa"
    )

    campo(caja, "Alumno", alumno_var, 0, ALUMNOS)
    campo(caja, "Grado y grupo", grado_var, 1, GRADOS, True)
    campo(caja, "Padre / Madre / Tutor", tutor_var, 2)
    campo(caja, "Fecha", fecha_var, 3)

    campo(
        caja,
        "Motivo principal",
        motivo_var,
        4,
        [
            "Conducta",
            "Inasistencia reiterada",
            "Bajo rendimiento / Tareas",
            "Convivencia escolar",
            "Otro"
        ],
        True
    )

    campo(caja, "Compromiso acordado", compromisos_var, 5)

    tk.Label(
        caja,
        text="Observaciones / Acuerdos:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=6, column=0, sticky="nw", padx=5, pady=5)

    observaciones = tk.Text(
        caja,
        height=4,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO,
        relief="flat"
    )
    observaciones.grid(row=6, column=1, sticky="ew", padx=10, pady=5)

    def limpiar_carta():
        alumno_var.set("")
        grado_var.set(GRADOS[0])
        tutor_var.set("")
        fecha_var.set(datetime.now().strftime("%d/%m/%Y"))
        motivo_var.set("Conducta")
        compromisos_var.set(
            "Asistencia puntual y seguimiento diario en casa"
        )
        observaciones.delete("1.0", "end")

    def guardar_carta():
        if not alumno_var.get().strip():
            messagebox.showwarning(
                "Falta información",
                "Selecciona o escribe el nombre del alumno."
            )
            return

        if not tutor_var.get().strip():
            messagebox.showwarning(
                "Falta información",
                "Escribe el nombre del padre, madre o tutor."
            )
            return

        if not fecha_var.get().strip():
            messagebox.showwarning(
                "Falta información",
                "Escribe la fecha."
            )
            return

        datos = {
            "Alumno": alumno_var.get().strip(),
            "Grado": grado_var.get().strip(),
            "Tutor": tutor_var.get().strip(),
            "Fecha": fecha_var.get().strip(),
            "Motivo": motivo_var.get().strip(),
            "Compromiso": compromisos_var.get().strip(),
            "Observaciones": observaciones.get("1.0", "end").strip(),
            "Director": usuario_activo["user"]
        }

        try:
            ruta = generar_pdf_carta(datos)

            if not ruta:
                return

            datos["PDF"] = ruta

            CARTAS_COMPROMISO.append(datos)
            guardar_historial_cartas()

            messagebox.showinfo(
                "Carta generada correctamente",
                "El PDF se creó y guardó correctamente.\n\n"
                f"Alumno: {datos['Alumno']}\n"
                f"Grado: {datos['Grado']}\n"
                f"Fecha: {datos['Fecha']}\n\n"
                f"Ubicación:\n{ruta}"
            )

            abrir_archivo_pdf(ruta)

        except Exception as error:
            messagebox.showerror(
                "Error al generar PDF",
                f"No se pudo generar la carta.\n\nDetalle: {error}"
            )

    acciones = tk.Frame(caja, bg=NEGRO_PANEL)
    acciones.grid(row=7, column=0, columnspan=2, pady=12)

    boton(
        acciones,
        "GENERAR CARTA COMPROMISO PDF",
        guardar_carta,
        True
    ).pack(side="left", padx=5)

    boton(
        acciones,
        "LIMPIAR",
        limpiar_carta
    ).pack(side="left", padx=5)

    boton(
        acciones,
        "VER CARTAS ANTERIORES",
        mostrar_historial_cartas
    ).pack(side="left", padx=5)

    boton(
        acciones,
        "ANTERIOR",
        mostrar_directivo
    ).pack(side="left", padx=5)

# ---------------------- DASHBOARD DIRECTOR ----------------------

def mostrar_dashboard_director():
    limpiar_contenido()

    titulo(
        "Dashboard Directivo",
        "Comparativa de incidencias, faltas y retardos."
    )

    controles = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        padx=12,
        pady=8
    )
    controles.pack(fill="x", padx=25, pady=5)

    tk.Label(
        controles,
        text="Seleccionar grupo:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO
    ).pack(side="left", padx=5)

    seleccion = tk.StringVar(value="Todos los grupos")

    combo = ttk.Combobox(
        controles,
        textvariable=seleccion,
        values=["Todos los grupos"] + GRADOS,
        state="readonly",
        width=20
    )
    combo.pack(side="left", padx=5)

    boton(controles, "VOLVER", mostrar_directivo, True).pack(side="right")

    zona = tk.Frame(contenido, bg=NEGRO_FONDO)
    zona.pack(fill="x", padx=20, pady=8)

    grafica = tk.Canvas(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        height=300
    )
    grafica.pack(fill="both", expand=True, padx=25, pady=8)

    def refrescar(event=None):
        for w in zona.winfo_children():
            w.destroy()

        grafica.delete("all")

        grupos = (
            GRADOS
            if seleccion.get() == "Todos los grupos"
            else [seleccion.get()]
        )

        datos = [
            (
                g,
                resumen_grado(g)[3],
                resumen_grado(g)[1],
                resumen_grado(g)[2]
            )
            for g in grupos
        ]

        inc = sum(x[1] for x in datos)
        fal = sum(x[2] for x in datos)
        ret = sum(x[3] for x in datos)

        tarjeta(zona, "INCIDENCIAS", inc, "Total")
        tarjeta(zona, "FALTAS", fal, "Total")
        tarjeta(zona, "RETARDOS", ret, "Total")

        grafica.update_idletasks()

        ancho = max(grafica.winfo_width(), 400)
        alto = max(grafica.winfo_height(), 250)

        maximo = max([max(d[1:]) for d in datos] + [5])
        base = alto - 45
        area = alto - 90
        margen = 55

        grafica.create_text(
            ancho / 2,
            18,
            text="Incidencias, faltas y retardos por grupo",
            fill=TEXTO_BLANCO,
            font=("Segoe UI", 11, "bold")
        )

        for n in range(5):
            y = base - area * n / 4

            grafica.create_line(
                margen,
                y,
                ancho - 20,
                y,
                fill="#333333",
                dash=(3, 3)
            )

            grafica.create_text(
                margen - 12,
                y,
                text=str(round(maximo * n / 4)),
                fill=TEXTO_GRIS,
                anchor="e"
            )

        paso = (ancho - margen - 25) / max(1, len(datos))
        bw = min(24, paso / 5)

        for i, (g, a, b, c) in enumerate(datos):
            centro = margen + paso * (i + .5)

            for j, (valor, color) in enumerate([
                (a, "#E57373"),
                (b, "#FBBF24"),
                (c, "#38BDF8")
            ]):
                x1 = centro + (j - 1) * (bw + 3) - bw / 2
                y1 = base - valor / maximo * area

                grafica.create_rectangle(
                    x1,
                    y1,
                    x1 + bw,
                    base,
                    fill=color,
                    outline=""
                )

                grafica.create_text(
                    x1 + bw / 2,
                    y1 - 8,
                    text=str(valor),
                    fill=TEXTO_BLANCO,
                    font=("Segoe UI", 8)
                )

            grafica.create_text(
                centro,
                base + 17,
                text=g,
                fill=TEXTO_BLANCO
            )

    combo.bind("<<ComboboxSelected>>", refrescar)
    grafica.bind("<Configure>", refrescar)
    ventana.after(100, refrescar)

# ---------------------- GESTIÓN DE DOCENTES Y ALUMNOS ----------------------

def mostrar_gestion_directivo():
    if usuario_activo["rol"] != "Director":
        messagebox.showwarning(
            "Acceso restringido",
            "Solo Dirección puede gestionar docentes y alumnos."
        )
        return

    limpiar_contenido()

    titulo(
        "Gestión de Personal y Alumnos",
        "Agrega o elimina docentes y alumnos."
    )

    notebook = ttk.Notebook(contenido)
    notebook.pack(fill="both", expand=True, padx=20, pady=10)

    tab_doc = tk.Frame(notebook, bg=NEGRO_FONDO)
    tab_alu = tk.Frame(notebook, bg=NEGRO_FONDO)

    notebook.add(tab_doc, text="Docentes y credenciales")
    notebook.add(tab_alu, text="Alumnos")

    # DOCENTES
    izq = tk.Frame(tab_doc, bg=NEGRO_PANEL, padx=15, pady=15)
    izq.pack(side="left", fill="y", padx=8, pady=8)

    tk.Label(
        izq,
        text="Añadir / Editar docente",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=5)

    tk.Label(
        izq,
        text="Usuario ID:",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS
    ).pack(anchor="w")

    id_doc = tk.Entry(
        izq,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO
    )
    id_doc.pack(fill="x", pady=4)

    tk.Label(
        izq,
        text="Contraseña:",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS
    ).pack(anchor="w")

    pwd_doc = tk.Entry(
        izq,
        show="*",
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO
    )
    pwd_doc.pack(fill="x", pady=4)

    tk.Label(
        izq,
        text="Grupo asignado:",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS
    ).pack(anchor="w")

    grupo_doc = ttk.Combobox(
        izq,
        values=GRADOS,
        state="readonly"
    )
    grupo_doc.set(GRADOS[0])
    grupo_doc.pack(fill="x", pady=4)

    der = tk.Frame(tab_doc, bg=NEGRO_PANEL, padx=12, pady=12)
    der.pack(side="right", fill="both", expand=True, padx=8, pady=8)

    tk.Label(
        der,
        text="Docentes registrados",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 12, "bold")
    ).pack(anchor="w")

    tree_doc = ttk.Treeview(
        der,
        columns=("Usuario", "Grupo"),
        show="headings"
    )

    tree_doc.heading("Usuario", text="Usuario")
    tree_doc.heading("Grupo", text="Grupo asignado")
    tree_doc.pack(fill="both", expand=True, pady=8)

    def actualizar_docentes():
        tree_doc.delete(*tree_doc.get_children())

        for u, d in CREDENCIALES.items():
            if u != "director":
                tree_doc.insert(
                    "",
                    "end",
                    values=(u, d["grupo"])
                )

    def guardar_docente():
        u = id_doc.get().strip()
        p = pwd_doc.get().strip()
        g = grupo_doc.get()

        if not u or not p:
            messagebox.showwarning(
                "Datos incompletos",
                "Escribe usuario y contraseña."
            )
            return

        if u == "director":
            messagebox.showwarning(
                "Usuario reservado",
                "Ese usuario está reservado para Dirección."
            )
            return

        CREDENCIALES[u] = {"password": p, "grupo": g}
        # Actualizar en MySQL
        try:
            carga_masiva_docentes([(u, p, g)])
        except Exception as e:
            print("Error MySQL docente:", e)

        actualizar_docentes()
        id_doc.delete(0, "end")
        pwd_doc.delete(0, "end")

        messagebox.showinfo(
            "Guardado",
            f"Docente {u} registrado correctamente."
        )

    def eliminar_docente():
        sel = tree_doc.selection()

        if not sel:
            messagebox.showwarning(
                "Seleccionar",
                "Selecciona un docente."
            )
            return

        u = tree_doc.item(sel[0], "values")[0]

        if messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar al docente {u}?"
        ):
            CREDENCIALES.pop(u, None)
            actualizar_docentes()

    boton(
        izq,
        "GUARDAR / CREAR DOCENTE",
        guardar_docente,
        True
    ).pack(pady=10)

    boton(
        der,
        "ELIMINAR DOCENTE SELECCIONADO",
        eliminar_docente
    ).pack(anchor="w")

    actualizar_docentes()

    # ALUMNOS
    izq_a = tk.Frame(tab_alu, bg=NEGRO_PANEL, padx=15, pady=15)
    izq_a.pack(side="left", fill="y", padx=8, pady=8)

    tk.Label(
        izq_a,
        text="Añadir alumno",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=5)

    tk.Label(
        izq_a,
        text="Nombre completo:",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS
    ).pack(anchor="w")

    nombre_a = tk.Entry(
        izq_a,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO
    )
    nombre_a.pack(fill="x", pady=4)

    tk.Label(
        izq_a,
        text="Grado y grupo:",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS
    ).pack(anchor="w")

    grupo_a = ttk.Combobox(
        izq_a,
        values=GRADOS,
        state="readonly"
    )
    grupo_a.set(GRADOS[0])
    grupo_a.pack(fill="x", pady=4)

    der_a = tk.Frame(tab_alu, bg=NEGRO_PANEL, padx=12, pady=12)
    der_a.pack(side="right", fill="both", expand=True, padx=8, pady=8)

    tk.Label(
        der_a,
        text="Alumnos registrados",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 12, "bold")
    ).pack(anchor="w")

    tree_a = ttk.Treeview(
        der_a,
        columns=("Nombre",),
        show="headings"
    )

    tree_a.heading("Nombre", text="Nombre del alumno")
    tree_a.pack(fill="both", expand=True, pady=8)

    def actualizar_alumnos():
        tree_a.delete(*tree_a.get_children())

        for a in ALUMNOS:
            tree_a.insert("", "end", values=(a,))

    def guardar_alumno():
        n = nombre_a.get().strip()

        if not n:
            messagebox.showwarning(
                "Nombre vacío",
                "Escribe el nombre completo."
            )
            return

        if n not in ALUMNOS:
            ALUMNOS.append(n)

            for g in GRADOS:
                ESTADOS[g][n] = "Asistio"
                INCIDENCIAS[g][n] = None

        # Guardar / actualizar en MySQL
        try:
            carga_masiva_alumnos([(n, grupo_a.get())])
        except Exception as e:
            print("Error MySQL alumno:", e)

        actualizar_alumnos()
        nombre_a.delete(0, "end")

        messagebox.showinfo(
            "Guardado",
            f"Alumno registrado en {grupo_a.get()}."
        )

    def eliminar_alumno():
        sel = tree_a.selection()

        if not sel:
            messagebox.showwarning(
                "Seleccionar",
                "Selecciona un alumno."
            )
            return

        n = tree_a.item(sel[0], "values")[0]

        if messagebox.askyesno("Confirmar", f"¿Eliminar a {n}?"):
            ALUMNOS.remove(n)

            for g in GRADOS:
                ESTADOS[g].pop(n, None)
                INCIDENCIAS[g].pop(n, None)

            actualizar_alumnos()

    boton(
        izq_a,
        "REGISTRAR ALUMNO",
        guardar_alumno,
        True
    ).pack(pady=10)

    # BOTON CARGA MASIVA
    boton(
        izq_a,
        "CARGA MASIVA CSV / EXCEL",
        importar_csv_masivo,
        True
    ).pack(pady=5)

    tk.Label(
        izq_a,
        text="CSV debe tener columnas:\nnombre,grupo\nEjemplo:\nJuan Perez,1° A",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS,
        font=("Segoe UI", 8)
    ).pack(anchor="w", pady=5)

    boton(
        der_a,
        "ELIMINAR ALUMNO SELECCIONADO",
        eliminar_alumno
    ).pack(anchor="w")

    actualizar_alumnos()

    boton(
        contenido,
        "VOLVER AL RESUMEN",
        mostrar_directivo,
        True
    ).pack(anchor="e", padx=25, pady=8)

# ---------------------- RESUMEN GENERAL ----------------------

def mostrar_resumen_docente():
    limpiar_contenido()

    titulo(
        "Resumen general",
        "Consulta el estado de asistencia de los grupos."
    )

    for g in GRADOS:
        p, f, r, i = resumen_grado(g)

        caja = tk.Frame(
            contenido,
            bg=NEGRO_PANEL,
            padx=12,
            pady=8
        )
        caja.pack(fill="x", padx=25, pady=3)

        tk.Label(
            caja,
            text=f"GRUPO {g}   |   Presentes: {p}   |   Faltas: {f}   |   "
                 f"Retardos: {r}   |   Incidencias: {i}",
            bg=NEGRO_PANEL,
            fg=TEXTO_BLANCO,
            font=("Segoe UI", 10)
        ).pack(anchor="w")

    boton(
        contenido,
        "ANTERIOR",
        mostrar_menu_docente,
        True
    ).pack(anchor="e", padx=25, pady=10)

def mostrar_directivo():
    limpiar_contenido()

    titulo(
        "Resumen general de la escuela",
        "Consulta el estado de asistencia y las alertas de la institución."
    )

    zona = tk.Frame(contenido, bg=NEGRO_FONDO)
    zona.pack(fill="x", padx=12, pady=5)

    for g in GRADOS:
        p, f, r, i = resumen_grado(g)

        caja = tk.Frame(
            zona,
            bg=NEGRO_PANEL,
            highlightbackground=BORDE_COLOR,
            highlightthickness=1,
            padx=8,
            pady=8
        )
        caja.pack(side="left", expand=True, fill="both", padx=3)

        tk.Label(
            caja,
            text=f"GRUPO {g}",
            bg=NEGRO_PANEL,
            fg=VINO_PRIMARIO,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        tk.Label(
            caja,
            text=f"Presentes: {p}",
            bg=NEGRO_PANEL,
            fg=TEXTO_BLANCO,
            font=("Segoe UI", 8)
        ).pack(anchor="w")

        tk.Label(
            caja,
            text=f"Faltas: {f} | Retardos: {r}",
            bg=NEGRO_PANEL,
            fg=TEXTO_GRIS,
            font=("Segoe UI", 8)
        ).pack(anchor="w")

        tk.Label(
            caja,
            text=f"Incidencias: {i}",
            bg=NEGRO_PANEL,
            fg=TEXTO_GRIS,
            font=("Segoe UI", 8)
        ).pack(anchor="w")

    panel = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=15,
        pady=10
    )
    panel.pack(fill="both", expand=True, padx=25, pady=8)

    tk.Label(
        panel,
        text="Centro de notificaciones y alertas",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 11, "bold")
    ).pack(anchor="w", pady=5)

    lienzo = tk.Canvas(
        panel,
        bg=NEGRO_PANEL,
        highlightthickness=0
    )

    scroll = ttk.Scrollbar(
        panel,
        orient="vertical",
        command=lienzo.yview
    )

    lista = tk.Frame(lienzo, bg=NEGRO_PANEL)

    win = lienzo.create_window(
        (0, 0),
        window=lista,
        anchor="nw"
    )

    lista.bind(
        "<Configure>",
        lambda e: lienzo.configure(scrollregion=lienzo.bbox("all"))
    )

    lienzo.bind(
        "<Configure>",
        lambda e: lienzo.itemconfigure(win, width=e.width)
    )

    lienzo.configure(yscrollcommand=scroll.set)
    lienzo.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    if not REPORTES:
        tk.Label(
            lista,
            text="No hay reportes registrados en esta sesión.",
            bg=NEGRO_PANEL,
            fg=TEXTO_GRIS
        ).pack(anchor="w", padx=8, pady=5)

    else:
        for rep in REPORTES:
            color = (
                "#5A1818"
                if rep["Riesgo"] == "Alto"
                else "#5A4A18"
            )

            txt = (
                f"[RIESGO {rep['Riesgo'].upper()}] "
                f"Alumno: {rep['Alumno']} ({rep['Grado']}) "
                f"- Incidencia: {rep['Tipo']}\n"
                f"Docente: {rep['Docente']} | Fecha: {rep['Fecha']}\n"
                f"Descripción: {rep['Descripción'] or 'Sin descripción'}"
            )

            tk.Label(
                lista,
                text=txt,
                bg=color,
                fg=TEXTO_BLANCO,
                justify="left",
                anchor="w",
                padx=8,
                pady=6
            ).pack(fill="x", padx=4, pady=3)

    inferior = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        padx=10,
        pady=8
    )
    inferior.pack(fill="x", padx=25, pady=(0, 10))

    tk.Label(
        inferior,
        text=f"Alumnos: {len(ALUMNOS)} | "
             f"Justificantes: {len(JUSTIFICANTES)} | "
             f"Cartas compromiso: {len(CARTAS_COMPROMISO)} | "
             f"Reportes: {len(REPORTES)}",
        bg=NEGRO_PANEL,
        fg=TEXTO_GRIS,
        font=("Segoe UI", 9)
    ).pack(side="left")

    acciones = tk.Frame(inferior, bg=NEGRO_PANEL)
    acciones.pack(side="right")

    if usuario_activo["rol"] == "Director":
        boton(
            acciones,
            "JUSTIFICANTES",
            mostrar_justificante
        ).pack(side="left", padx=2)

        boton(
            acciones,
            "CARTAS COMPROMISO",
            mostrar_carta_compromiso
        ).pack(side="left", padx=2)

        boton(
            acciones,
            "DASHBOARD",
            mostrar_dashboard_director,
            True
        ).pack(side="left", padx=2)

        boton(
            acciones,
            "GESTIÓN DE PERSONAL Y ALUMNOS",
            mostrar_gestion_directivo,
            True
        ).pack(side="left", padx=2)

    else:
        boton(
            acciones,
            "ANTERIOR",
            mostrar_menu_docente
        ).pack(side="left", padx=2)

    boton(
        acciones,
        "ACTUALIZAR",
        mostrar_directivo
    ).pack(side="left", padx=2)

# ---------------------- INICIO ----------------------

mostrar_login()
ventana.mainloop()
#CREATE TABLE justificante(
#id INT PRIMARY KEY NOT NULL,
#nombre_alumno VARCHAR (45),
#grupo int,
#fecha VARCHAR (20),
#motivo VARCHAR (75),
#);

#CREATE TABLE director(
#id INT PRIMARY KEY NOT NULL,
#carta_compromiso VARCHAR (45),
#listas int,
#agregar_alumno VARCHAR (40),
#agregar_docente VARCHAR (75),
#tutores VARCHAR (40),
#);

#-- Tabla 1: alumno
#CREATE TABLE IF NOT EXISTS alumno (
    #id_alumno INT UNSIGNED NOT NULL AUTO_INCREMENT,
    #nombre_completo VARCHAR(150) NOT NULL UNIQUE,
    #grado_grupo ENUM('1° A', '2° A', '3° A', '4° A', '5° A', '6° A') NOT NULL,
    #estado_asistencia ENUM('Asistio', 'Falto', 'Retardo') NOT NULL DEFAULT 'Asistio',
    #incidencia TINYINT(1) NOT NULL DEFAULT 0,
    #fecha_registro DATE NOT NULL DEFAULT (CURRENT_DATE),
    #PRIMARY KEY (id_alumno)
#) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

#-- Tabla 2: compromiso
#CREATE TABLE IF NOT EXISTS compromiso (
 #   id_compromiso INT UNSIGNED NOT NULL AUTO_INCREMENT,
  #  id_alumno INT UNSIGNED NOT NULL,
   # grado_grupo VARCHAR(10) NOT NULL,
    #fecha VARCHAR(20) NOT NULL,
    #estatus ENUM('Pendiente', 'En seguimiento', 'Cumplido', 'Incumplido') NOT NULL DEFAULT 'Pendiente',
    #compromiso_acordado TEXT NOT NULL,
    #PRIMARY KEY (id_compromiso),
    #KEY idx_compromiso_alumno (id_alumno),
    #KEY idx_compromiso_estatus (estatus),
    #CONSTRAINT fk_compromiso_alumno
     #   FOREIGN KEY (id_alumno) REFERENCES alumno(id_alumno)
      #  ON UPDATE CASCADE
       # ON DELETE CASCADE
#) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
#COLLATE=utf8mb4_unicode_ci

#CREATE TABLE INICIO (
     #contraseña varchar (20),
     #usuario varchar (20);)

#CREATE TABLE DOCENTE 
    #contraseña varchar (20),
    #usuario varchar (20);)

#CREATE TABLE INICIO (
     #contraseña varchar (20),
     #usuario varchar (20);)

#CREATE TABLE DOCENTE 
    #contraseña varchar (20),
    #usuario varchar (20);)    