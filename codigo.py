#Raymundo subio el codigo editado para la coneccion con mysql 
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date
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
    "database": "primaria_nezahualcoyotl"
}


def conectar():
    return mysql.connector.connect(**DB_CONFIG)


def asegurar_tablas_db():
    con = conectar()
    cur = con.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS grados (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre VARCHAR(20) NOT NULL UNIQUE
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INT AUTO_INCREMENT PRIMARY KEY,
            usuario VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(100) NOT NULL,
            rol ENUM('Docente', 'Director') NOT NULL,
            grado_id INT NULL,
            CONSTRAINT fk_usuarios_grado
                FOREIGN KEY (grado_id) REFERENCES grados(id)
                ON DELETE SET NULL
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS alumnos (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nombre_completo VARCHAR(120) NOT NULL UNIQUE
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS asistencia_diaria (
            id INT AUTO_INCREMENT PRIMARY KEY,
            fecha DATE NOT NULL,
            grado_id INT NOT NULL,
            alumno_id INT NOT NULL,
            estado ENUM('Asistio', 'Falto', 'Retardo') NOT NULL DEFAULT 'Asistio',
            tipo_incidencia VARCHAR(60) NULL,
            UNIQUE KEY uq_asistencia (fecha, grado_id, alumno_id),
            CONSTRAINT fk_asist_grado FOREIGN KEY (grado_id) REFERENCES grados(id) ON DELETE CASCADE,
            CONSTRAINT fk_asist_alumno FOREIGN KEY (alumno_id) REFERENCES alumnos(id) ON DELETE CASCADE
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reportes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            alumno_nombre VARCHAR(120) NOT NULL,
            grado VARCHAR(20) NOT NULL,
            docente VARCHAR(80) NOT NULL,
            fecha VARCHAR(20) NOT NULL,
            tipo_incidencia VARCHAR(60) NOT NULL,
            nivel_riesgo ENUM('Bajo', 'Medio', 'Alto') NOT NULL DEFAULT 'Medio',
            descripcion TEXT,
            accion_propuesta TEXT,
            apercibimiento BOOLEAN NOT NULL DEFAULT FALSE,
            plan_recuperacion BOOLEAN NOT NULL DEFAULT FALSE,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS justificantes (
            id INT AUTO_INCREMENT PRIMARY KEY,
            alumno_nombre VARCHAR(120) NOT NULL,
            grado VARCHAR(20) NOT NULL,
            emitido_por VARCHAR(80) NOT NULL,
            fecha_falta VARCHAR(20) NOT NULL,
            dias_ausencia INT NOT NULL DEFAULT 1,
            motivo VARCHAR(80) NOT NULL,
            tutor VARCHAR(120) NOT NULL,
            telefono VARCHAR(30),
            descripcion TEXT,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS cartas_compromiso (
            id INT AUTO_INCREMENT PRIMARY KEY,
            alumno_nombre VARCHAR(120) NOT NULL,
            grado VARCHAR(20) NOT NULL,
            tutor VARCHAR(120) NOT NULL,
            fecha VARCHAR(20) NOT NULL,
            motivo VARCHAR(100) NOT NULL,
            compromiso VARCHAR(255) NOT NULL,
            observaciones TEXT,
            director VARCHAR(80) NOT NULL,
            creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    con.commit()
    cur.close()
    con.close()


def carga_masiva_alumnos(lista_alumnos):
    # lista = [(nombre, grupo), ...] -> mete todo de una y actualiza si ya existe
    if not lista_alumnos:
        return
    con = conectar()
    cur = con.cursor()
    nombres = [(item[0],) for item in lista_alumnos if item and item[0]]
    cur.executemany("""
        INSERT IGNORE INTO alumnos (nombre_completo)
        VALUES (%s)
    """, nombres)
    con.commit()
    cur.close()
    con.close()


def eliminar_alumno_db(nombre):
    con = conectar()
    cur = con.cursor()
    cur.execute("DELETE FROM alumnos WHERE nombre_completo = %s", (nombre,))
    con.commit()
    cur.close()
    con.close()


def carga_masiva_docentes(lista_docentes):
    if not lista_docentes:
        return
    con = conectar()
    cur = con.cursor()
    for usuario, password, grupo in lista_docentes:
        grado_id = None
        if grupo:
            cur.execute("SELECT id FROM grados WHERE nombre = %s", (grupo,))
            row = cur.fetchone()
            if row:
                grado_id = row[0]
        rol = "Director" if usuario == "director" else "Docente"
        cur.execute("""
            INSERT INTO usuarios (usuario, password, rol, grado_id)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                password = VALUES(password),
                rol = VALUES(rol),
                grado_id = VALUES(grado_id)
        """, (usuario, password, rol, grado_id))
    con.commit()
    cur.close()
    con.close()


def eliminar_docente_db(usuario):
    con = conectar()
    cur = con.cursor()
    cur.execute("DELETE FROM usuarios WHERE usuario = %s AND rol = 'Docente'", (usuario,))
    con.commit()
    cur.close()
    con.close()


def carga_masiva_reportes(lista_reportes):
    if not lista_reportes:
        return
    con = conectar()
    cur = con.cursor()
    filas = []
    for item in lista_reportes:
        if len(item) == 8:
            alumno, grado, docente, fecha, tipo, riesgo, descripcion, accion = item
            apercibimiento, plan_rec = False, False
        else:
            alumno, grado, docente, fecha, tipo, riesgo, descripcion, accion, apercibimiento, plan_rec = item
        filas.append((
            alumno, grado, docente, fecha, tipo, riesgo,
            descripcion, accion, bool(apercibimiento), bool(plan_rec)
        ))
    cur.executemany("""
        INSERT INTO reportes (
            alumno_nombre, grado, docente, fecha, tipo_incidencia,
            nivel_riesgo, descripcion, accion_propuesta,
            apercibimiento, plan_recuperacion
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, filas)
    con.commit()
    cur.close()
    con.close()


def guardar_asistencia_db(grado, alumno, estado, tipo_incidencia):
    con = conectar()
    cur = con.cursor()
    hoy = date.today().isoformat()
    cur.execute("SELECT id FROM grados WHERE nombre = %s", (grado,))
    g_row = cur.fetchone()
    cur.execute("SELECT id FROM alumnos WHERE nombre_completo = %s", (alumno,))
    a_row = cur.fetchone()
    if g_row and a_row:
        cur.execute("""
            INSERT INTO asistencia_diaria (fecha, grado_id, alumno_id, estado, tipo_incidencia)
            VALUES (%s, %s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE
                estado = VALUES(estado),
                tipo_incidencia = VALUES(tipo_incidencia)
        """, (hoy, g_row[0], a_row[0], estado, tipo_incidencia))
        con.commit()
    cur.close()
    con.close()


def insertar_justificante_db(datos):
    con = conectar()
    cur = con.cursor()
    cur.execute("""
        INSERT INTO justificantes (
            alumno_nombre, grado, emitido_por, fecha_falta,
            dias_ausencia, motivo, tutor, telefono, descripcion
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        datos["Alumno"],
        datos["Grado y grupo"],
        datos["Emitido por"],
        datos["Fecha de falta"],
        int(datos["Días de ausencia"] or 1),
        datos["Motivo"],
        datos["Tutor"],
        datos["Teléfono"],
        datos.get("Descripción", "")
    ))
    con.commit()
    cur.close()
    con.close()


def insertar_carta_db(datos):
    con = conectar()
    cur = con.cursor()
    cur.execute("""
        INSERT INTO cartas_compromiso (
            alumno_nombre, grado, tutor, fecha,
            motivo, compromiso, observaciones, director
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        datos["Alumno"],
        datos["Grado"],
        datos["Tutor"],
        datos["Fecha"],
        datos["Motivo"],
        datos["Compromiso"],
        datos.get("Observaciones", ""),
        datos.get("Director", "")
    ))
    con.commit()
    cur.close()
    con.close()


def cargar_datos_iniciales_masivo():
    # Al abrir, mete TODOS tus alumnos y docentes de una y los actualiza,
    # y sincroniza los datos existentes desde MySQL si está disponible.
    try:
        asegurar_tablas_db()

        con = conectar()
        cur = con.cursor()
        cur.executemany(
            "INSERT IGNORE INTO grados (nombre) VALUES (%s)",
            [(g,) for g in GRADOS]
        )
        con.commit()
        cur.close()
        con.close()

        alumnos_inicial = [(nombre, "1° A") for nombre in ALUMNOS]
        carga_masiva_alumnos(alumnos_inicial)

        docentes_inicial = [
            (u, d["password"], d["grupo"] if d["grupo"] else "")
            for u, d in CREDENCIALES.items()
        ]
        carga_masiva_docentes(docentes_inicial)

        con = conectar()
        cur = con.cursor(dictionary=True)

        cur.execute("SELECT nombre_completo FROM alumnos ORDER BY id ASC")
        alumnos_db = [r["nombre_completo"] for r in cur.fetchall() if r["nombre_completo"]]
        if alumnos_db:
            ALUMNOS.clear()
            ALUMNOS.extend(alumnos_db)

        cur.execute("""
            SELECT u.usuario, u.password, u.rol, g.nombre AS grupo
            FROM usuarios u
            LEFT JOIN grados g ON u.grado_id = g.id
        """)
        for r in cur.fetchall():
            CREDENCIALES[r["usuario"]] = {
                "password": r["password"],
                "grupo": r["grupo"]
            }

        for g in GRADOS:
            ESTADOS[g] = {a: "Asistio" for a in ALUMNOS}
            INCIDENCIAS[g] = {a: None for a in ALUMNOS}

        hoy = date.today().isoformat()
        cur.execute("""
            SELECT g.nombre AS grado, a.nombre_completo AS alumno,
                   ad.estado, ad.tipo_incidencia
            FROM asistencia_diaria ad
            JOIN grados g ON ad.grado_id = g.id
            JOIN alumnos a ON ad.alumno_id = a.id
            WHERE ad.fecha = %s
        """, (hoy,))
        for r in cur.fetchall():
            g, a = r["grado"], r["alumno"]
            if g in ESTADOS and a in ESTADOS[g]:
                ESTADOS[g][a] = r["estado"]
                INCIDENCIAS[g][a] = r["tipo_incidencia"]

        cur.execute("SELECT * FROM reportes ORDER BY id ASC")
        REPORTES.clear()
        for r in cur.fetchall():
            REPORTES.append({
                "Alumno": r["alumno_nombre"],
                "Grado": r["grado"],
                "Docente": r["docente"],
                "Fecha": r["fecha"],
                "Tipo": r["tipo_incidencia"],
                "Riesgo": r["nivel_riesgo"],
                "Descripción": r["descripcion"] or "",
                "Acción": r["accion_propuesta"] or "",
                "Apercibimiento": bool(r["apercibimiento"]),
                "Plan de recuperación": bool(r["plan_recuperacion"])
            })

        cur.execute("SELECT * FROM justificantes ORDER BY id ASC")
        JUSTIFICANTES.clear()
        for j in cur.fetchall():
            JUSTIFICANTES.append({
                "Alumno": j["alumno_nombre"],
                "Grado y grupo": j["grado"],
                "Emitido por": j["emitido_por"],
                "Fecha de falta": j["fecha_falta"],
                "Días de ausencia": str(j["dias_ausencia"]),
                "Motivo": j["motivo"],
                "Tutor": j["tutor"],
                "Teléfono": j["telefono"] or "",
                "Descripción": j["descripcion"] or ""
            })

        cur.close()
        con.close()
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
        activebackground=VINO_HOVER if principal else VINO_PRIMARIO,
        activeforeground=TEXTO_BLANCO,
        font=("Segoe UI", 9, "bold"),
        bd=0,
        padx=12,
        pady=7,
        cursor="hand2"
    )


# ---------------------- LOGIN ----------------------


def mostrar_login():
    limpiar_contenido()

    titulo("Iniciar sesión")

    frame = tk.Frame(contenido, bg=NEGRO_PANEL, padx=25, pady=20)
    frame.pack(pady=50)

    tk.Label(
        frame,
        text="Usuario:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10)
    ).grid(row=0, column=0, sticky="w", pady=5)

    tk.Label(
        frame,
        text="Contraseña:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10)
    ).grid(row=1, column=0, sticky="w", pady=5)

    entry_usuario = tk.Entry(
        frame,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10),
        bd=0,
        insertbackground=TEXTO_BLANCO
    )
    entry_usuario.grid(row=0, column=1, pady=5)

    entry_password = tk.Entry(
        frame,
        bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10),
        bd=0,
        show="*",
        insertbackground=TEXTO_BLANCO
    )
    entry_password.grid(row=1, column=1, pady=5)

    def intentar_login():
        usuario = entry_usuario.get().strip()
        password = entry_password.get().strip()

        if not usuario or not password:
            messagebox.showwarning("Campos vacíos", "Ingrese usuario y contraseña.")
            return

        con = conectar()
        cur = con.cursor()
        cur.execute(
            "SELECT rol, grado_id FROM usuarios WHERE usuario = %s AND password = %s",
            (usuario, password)
        )
        row = cur.fetchone()
        cur.close()
        con.close()

        if row:
            rol, grado_id = row
            grupo = None
            if grado_id:
                grupo = obtener_grado_por_id(grado_id)
            usuario_activo.update({"user": usuario, "grupo": grupo, "rol": rol})
            if rol == "Director":
                mostrar_dashboard_director()
            else:
                mostrar_menu_docente()
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos.")

    tk.Button(
        frame,
        text="Iniciar sesión",
        command=intentar_login,
        bg=VINO_PRIMARIO,
        fg=TEXTO_BLANCO,
        activebackground=VINO_HOVER,
        activeforeground=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold"),
        bd=0,
        padx=12,
        pady=7,
        cursor="hand2"
    ).grid(row=2, columnspan=2, pady=10)

    # Atajo: admin / 2026
    entry_usuario.insert(0, "admin")
    entry_password.insert(0, "2026")

    entry_usuario.focus()


# ---------------------- MENU DOCENTE ----------------------


def mostrar_menu_docente():
    limpiar_contenido()

    titulo("Menú docente")

    tk.Label(
        contenido,
        text="Bienvenido al sistema de gestión escolar.",
        bg=NEGRO_FONDO,
        fg=TEXTO_GRIS,
        font=("Segoe UI", 10)
    ).pack(anchor="w", padx=25, pady=(0, 15))

    frame = tk.Frame(contenido, bg=NEGRO_PANEL, padx=25, pady=20)
    frame.pack(fill="x", padx=25)

    boton(
        frame,
        "Asistencia",
        mostrar_asistencia_docente,
        True
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame,
        "Reportes",
        mostrar_reportes_docente
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame,
        "Justificantes",
        mostrar_justificante_docente
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame,
        "Cartas compromiso",
        mostrar_carta_compromiso_docente
    ).pack(side="left", fill="x", expand=True, padx=5)

    frame2 = tk.Frame(contenido, bg=NEGRO_PANEL, padx=25, pady=20)
    frame2.pack(fill="x", padx=25, pady=(10, 0))

    boton(
        frame2,
        "Resumen",
        mostrar_resumen_docente,
        True
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame2,
        "Cerrar sesión",
        cerrar_sesion
    ).pack(side="right", padx=5)

    # Datos de prueba (quitar después)
    usuario_activo.update({
        "user": "docente1",
        "grupo": "1° A",
        "rol": "Docente"
    })
    mostrar_asistencia_docente()


# ---------------------- DASHBOARD DIRECTOR ----------------------


def mostrar_dashboard_director():
    limpiar_contenido()

    titulo("Dashboard - Director")

    frame = tk.Frame(contenido, bg=NEGRO_PANEL, padx=25, pady=20)
    frame.pack(fill="x", padx=25, pady=(10, 0))

    boton(
        frame,
        "Resumen general",
        mostrar_directivo,
        True
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame,
        "Gestión de personal y alumnos",
        mostrar_gestion_directivo
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame,
        "Carga masiva CSV / Excel",
        importar_csv_masivo
    ).pack(side="left", fill="x", expand=True, padx=5)

    frame2 = tk.Frame(contenido, bg=NEGRO_PANEL, padx=25, pady=20)
    frame2.pack(fill="x", padx=25, pady=(10, 0))

    boton(
        frame2,
        "Justificantes",
        mostrar_justificante
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame2,
        "Cartas compromiso",
        mostrar_carta_compromiso
    ).pack(side="left", fill="x", expand=True, padx=5)

    boton(
        frame2,
        "Cerrar sesión",
        cerrar_sesion
    ).pack(side="right", padx=5)

    # Resumen rápido
    zona = tk.Frame(contenido, bg=NEGRO_FONDO)
    zona.pack(fill="x", padx=25, pady=(5, 10))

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

    # Notificaciones
    panel = tk.Frame(
        contenido,
        bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=15,
        pady=10
    )
    panel.pack(fill="both", expand=True, padx=25, pady=(0, 10))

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

# ---------------------- GESTIÓN DIRECTIVO ----------------------


def mostrar_gestion_directivo():
    limpiar_contenido()

    titulo("Gestión de personal y alumnos")

    marco = tk.Frame(contenido, bg=NEGRO_PANEL, padx=25, pady=20)
    marco.pack(fill="both", expand=True, padx=25, pady=(10, 0))

    # Carga masiva
    izq_a = tk.Frame(marco, bg=NEGRO_PANEL)
    izq_a.pack(side="left", fill="both", expand=True, padx=5, pady=5)

    der_a = tk.Frame(marco, bg=NEGRO_PANEL)
    der_a.pack(side="right", fill="both", expand=True, padx=5, pady=5)

    titulo("Gestión de alumnos", izq_a)
    titulo("Gestión de docentes", der_a)

    tk.Label(
        izq_a,
        text="Carga masiva de alumnos desde CSV / Excel:",
        bg=NEGRO_PANEL,
        fg=TEXTO_BLANCO,
        font=("Segoe UI", 10)
    ).pack(anchor="w", pady=(0, 10))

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
