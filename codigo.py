#No esta el script completo para crear la base de datos, solo el de las tablas. 

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime


NEGRO_FONDO = "#121212"
NEGRO_PANEL = "#1E1E1E"
TEXTO_BLANCO = "#F3F4F6"
TEXTO_GRIS = "#9CA3AF"
VINO_PRIMARIO = "#800020"
VINO_HOVER = "#A00028"
VINO_OSCURO = "#500014"
BORDE_COLOR = "#2D2D2D"


# Credenciales de acceso y asignación directa de grupo para cada docente (y el director)
CREDENCIALES = {
    "docente1": {"password": "clave123", "grupo": "1° A"},
    "docente2": {"password": "clave456", "grupo": "2° A"},
    "docente3": {"password": "clave789", "grupo": "3° A"},
    "docente4": {"password": "passABC", "grupo": "4° A"},
    "docente5": {"password": "passDEF", "grupo": "5° A"},
    "docente6": {"password": "passGHI", "grupo": "6° A"},
    "director": {"password": "admin2026", "grupo": None},
}

# Variable global para guardar la sesión del usuario actual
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

GRADOS = [
    "1° A", "2° A", "3° A", "4° A", "5° A", "6° A"
]

TIPOS_INCIDENCIA = [
    "Inasistencia", "Retardo", "No entrega tareas", "Conducta", "Otro"
]

ESTADOS = {
    grado: {alumno: "Asistio" for alumno in ALUMNOS}
    for grado in GRADOS
}

# Guarda None si no hay incidencia marcada, o el tipo de incidencia (str) si está marcada
INCIDENCIAS = {
    grado: {alumno: None for alumno in ALUMNOS}
    for grado in GRADOS
}

REPORTES = []
JUSTIFICANTES = []
CARTAS_COMPROMISO = []


ventana = tk.Tk()
ventana.title("Sistema de Gestión Escolar - Primaria Nezahualcóyotl")
ventana.geometry("1024x680")
ventana.minsize(800, 500)

try:
    ventana.state("zoomed")
except tk.TclError:
    ventana.attributes("-zoomed", True)

ventana.configure(bg=NEGRO_FONDO)


style = ttk.Style()
style.theme_use("clam")
style.configure(
    "TCombobox",
    fieldbackground=NEGRO_PANEL,
    background=VINO_PRIMARIO,
    foreground=TEXTO_BLANCO,
    selectbackground=VINO_PRIMARIO
)
style.map(
    "TCombobox",
    fieldbackground=[("readonly", NEGRO_PANEL)],
    foreground=[("readonly", TEXTO_BLANCO)]
)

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

btn_salir = tk.Button(
    header,
    text="Cerrar sesión",
    bg=VINO_OSCURO,
    fg=TEXTO_BLANCO,
    activebackground=VINO_PRIMARIO,
    activeforeground=TEXTO_BLANCO,
    font=("Segoe UI", 10, "bold"),
    bd=0,
    cursor="hand2",
    command=lambda: mostrar_login()
)
btn_salir.pack(side="right", padx=25)

tk.Frame(ventana, bg=VINO_PRIMARIO, height=3).pack(fill="x")

contenido = tk.Frame(ventana, bg=NEGRO_FONDO)
contenido.pack(fill="both", expand=True)


# --- UTILIDADES DE INTERFAZ ---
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
        fg=TEXTO_BLANCO if principal else TEXTO_BLANCO,
        activebackground=VINO_HOVER if principal else BORDE_COLOR,
        activeforeground=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold"),
        bd=0,
        relief="flat",
        cursor="hand2",
        padx=16,
        pady=8
    )


def tarjeta(parent, texto, numero, detalle=""):
    card = tk.Frame(
        parent, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=14, pady=12
    )
    card.pack(side="left", expand=True, fill="both", padx=5)

    tk.Label(
        card, text=texto, bg=NEGRO_PANEL, fg=TEXTO_GRIS,
        font=("Segoe UI", 9, "bold")
    ).pack(anchor="w")

    numero_label = tk.Label(
        card, text=str(numero), bg=NEGRO_PANEL, fg="#E57373",
        font=("Segoe UI", 22, "bold")
    )
    numero_label.pack(anchor="w", pady=2)

    tk.Label(
        card, text=detalle, bg=NEGRO_PANEL, fg=TEXTO_GRIS,
        font=("Segoe UI", 8)
    ).pack(anchor="w")

    return numero_label


def resumen_grado(grado):
    estados = ESTADOS[grado]
    presentes = sum(v == "Asistio" for v in estados.values())
    faltas = sum(v == "Falto" for v in estados.values())
    retardos = sum(v == "Retardo" for v in estados.values())
    incidencias_marcadas = sum(
        1 for val in INCIDENCIAS[grado].values() if bool(val)
    )
    incidencias_reportes = sum(
        1 for rep in REPORTES
        if rep.get("Grado") == grado and rep.get("Tipo") != "Retardo"
    )
    incidencias = incidencias_marcadas + incidencias_reportes
    return presentes, faltas, retardos, incidencias


def destino_anterior_resumen():
    if usuario_activo["rol"] == "Director":
        return mostrar_directivo
    return mostrar_menu_docente


# --- LOGIN ---
def mostrar_login():
    limpiar_contenido()
    btn_salir.pack_forget()

    caja = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=35, pady=30
    )
    caja.place(relx=0.5, rely=0.5, anchor="center", width=400)

    tk.Label(
        caja, text="INICIAR SESIÓN",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 18, "bold")
    ).pack(pady=(0, 20))

    tk.Label(
        caja, text="Usuario",
        bg=NEGRO_PANEL, fg=TEXTO_GRIS
    ).pack(anchor="w", pady=(5, 0))

    usuario = tk.Entry(
        caja, font=("Segoe UI", 11), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    usuario.pack(fill="x", pady=6, ipady=7)

    tk.Label(
        caja, text="Contraseña",
        bg=NEGRO_PANEL, fg=TEXTO_GRIS
    ).pack(anchor="w", pady=(8, 0))

    contrasena = tk.Entry(
        caja, font=("Segoe UI", 11), show="*", bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    contrasena.pack(fill="x", pady=6, ipady=7)

    tk.Label(
        caja,
        text="Usa 'docente1' a 'docente6' (grupos 1° a 6°) o 'director'.",
        bg=NEGRO_PANEL, fg=TEXTO_GRIS,
        font=("Segoe UI", 8),
        wraplength=330
    ).pack(anchor="w", pady=8)

    def entrar():
        user = usuario.get().strip()
        pwd = contrasena.get()

        if not user or not pwd:
            messagebox.showwarning(
                "Datos incompletos",
                "Escribe tu usuario y contraseña."
            )
            return

        if user in CREDENCIALES and CREDENCIALES[user]["password"] == pwd:
            usuario_activo["user"] = user
            usuario_activo["grupo"] = CREDENCIALES[user]["grupo"]
            usuario_activo["rol"] = "Director" if user == "director" else "Docente"

            btn_salir.pack(side="right", padx=25)
            if user == "director":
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


# --- MENÚ DOCENTE ---
def mostrar_menu_docente():
    limpiar_contenido()
    titulo(
        f"Bienvenido, Docente ({usuario_activo['user'].upper()} - Grupo asignado: {usuario_activo['grupo']})",
        "Selecciona el módulo que deseas utilizar."
    )

    contenedor_scroll = tk.Frame(contenido, bg=NEGRO_FONDO)
    contenedor_scroll.pack(fill="both", expand=True, padx=20, pady=10)

    lienzo = tk.Canvas(contenedor_scroll, bg=NEGRO_FONDO, highlightthickness=0)
    barra = ttk.Scrollbar(contenedor_scroll, orient="vertical", command=lienzo.yview)
    panel = tk.Frame(lienzo, bg=NEGRO_FONDO)

    win = lienzo.create_window((0, 0), window=panel, anchor="nw")
    panel.bind("<Configure>", lambda e: lienzo.configure(scrollregion=lienzo.bbox("all")))
    lienzo.bind("<Configure>", lambda e: lienzo.itemconfigure(win, width=e.width))
    lienzo.configure(yscrollcommand=barra.set)

    lienzo.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")

    opciones = [
        (
            "CONTROL DE ASISTENCIA",
            f"Registra presentes, faltas, retardos y el tipo de incidencia para tu grupo ({usuario_activo['grupo']}).",
            mostrar_asistencia
        ),
        (
            "REPORTES Y ALERTAS",
            "Registra incidencias detalladas y niveles de riesgo para Dirección.",
            mostrar_reportes
        ),
        (
            "RESUMEN GENERAL",
            "Consulta los datos generales de los grupos.",
            mostrar_directivo
        )
    ]

    for nombre, descripcion, comando in opciones:
        c = tk.Frame(
            panel, bg=NEGRO_PANEL,
            highlightbackground=BORDE_COLOR,
            highlightthickness=1,
            padx=20, pady=15
        )
        c.pack(fill="x", padx=5, pady=6)

        tk.Label(
            c, text=nombre, bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        tk.Label(
            c, text=descripcion, bg=NEGRO_PANEL, fg=TEXTO_GRIS,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=4)

        boton(c, "ABRIR MÓDULO", comando, True).pack(
            anchor="e", pady=(4, 0)
        )


# --- CONTROL DE ASISTENCIA (DOCENTE) ---
def mostrar_asistencia():
    limpiar_contenido()
    grupo_asignado = usuario_activo["grupo"] or GRADOS[0]
    titulo(
        f"Control de asistencia - Grupo {grupo_asignado}",
        "Busca un alumno, marca su asistencia e indica qué incidencia tuvo."
    )

    barra_busqueda = tk.Frame(contenido, bg=NEGRO_FONDO)
    barra_busqueda.pack(fill="x", padx=25, pady=5)

    tk.Label(
        barra_busqueda, text="Buscar alumno:",
        bg=NEGRO_FONDO, fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).pack(side="left", padx=(0, 10))

    busqueda_var = tk.StringVar()
    entrada_buscar = tk.Entry(
        barra_busqueda, textvariable=busqueda_var,
        font=("Segoe UI", 11), bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        insertbackground=TEXTO_BLANCO, relief="flat", width=30
    )
    entrada_buscar.pack(side="left", ipady=4)

    zona_resumen = tk.Frame(contenido, bg=NEGRO_FONDO)
    zona_resumen.pack(fill="x", padx=18, pady=8)

    acciones_asistencia = tk.Frame(contenido, bg=NEGRO_FONDO)
    acciones_asistencia.pack(side="bottom", anchor="e", padx=25, pady=8)
    boton(acciones_asistencia, "ANTERIOR", mostrar_menu_docente).pack(side="left", padx=5)

    lista_contenedor = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR, highlightthickness=1
    )
    lista_contenedor.pack(fill="both", expand=True, padx=25, pady=(0, 8))

    lienzo = tk.Canvas(lista_contenedor, bg=NEGRO_PANEL, highlightthickness=0)
    barra = ttk.Scrollbar(lista_contenedor, orient="vertical", command=lienzo.yview)
    lista = tk.Frame(lienzo, bg=NEGRO_PANEL)

    ventana_lista = lienzo.create_window((0, 0), window=lista, anchor="nw")

    lista.bind(
        "<Configure>",
        lambda e: lienzo.configure(scrollregion=lienzo.bbox("all"))
    )
    lienzo.bind(
        "<Configure>",
        lambda e: lienzo.itemconfigure(ventana_lista, width=e.width)
    )
    lienzo.configure(yscrollcommand=barra.set)

    lienzo.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")

    def actualizar_resumen():
        for w in zona_resumen.winfo_children():
            w.destroy()

        p, f, r, i = resumen_grado(grupo_asignado)
        tarjeta(zona_resumen, "ASISTIERON", p, "Presentes")
        tarjeta(zona_resumen, "FALTARON", f, "Inasistencias")
        tarjeta(zona_resumen, "RETARDOS", r, "Llegadas tarde")
        tarjeta(zona_resumen, "INCIDENCIAS", i, "Alumnos reportados")

    def cargar_lista(filtro=""):
        for w in lista.winfo_children():
            w.destroy()

        encabezado = tk.Frame(lista, bg=VINO_OSCURO)
        encabezado.pack(fill="x")

        tk.Label(
            encabezado, text="ALUMNO",
            bg=VINO_OSCURO, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold"),
            width=28, anchor="w"
        ).pack(side="left", padx=12, pady=10)

        tk.Label(
            encabezado, text="ESTADO",
            bg=VINO_OSCURO, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=5)

        tk.Label(
            encabezado, text="INCIDENCIA",
            bg=VINO_OSCURO, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=12)

        tk.Label(
            encabezado, text="TIPO DE INCIDENCIA",
            bg=VINO_OSCURO, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=10)

        filtro_min = filtro.lower().strip()
        contador_mostrados = 0

        for indice, alumno in enumerate(ALUMNOS):
            if filtro_min and filtro_min not in alumno.lower():
                continue

            contador_mostrados += 1
            color = NEGRO_PANEL if contador_mostrados % 2 == 0 else "#161616"
            fila = tk.Frame(lista, bg=color)
            fila.pack(fill="x")

            tk.Label(
                fila, text=f"{indice + 1:02d}. {alumno}",
                bg=color, fg=TEXTO_BLANCO,
                font=("Segoe UI", 9),
                width=28, anchor="w"
            ).pack(side="left", padx=12, pady=6)

            estado_var = tk.StringVar(
                value=ESTADOS.setdefault(grupo_asignado, {}).get(alumno, "Asistio")
            )

            def al_cambiar_estado(nom=alumno, var=estado_var):
                ESTADOS[grupo_asignado][nom] = var.get()
                actualizar_resumen()

            for texto_rb, valor_rb in [
                ("Asistió", "Asistio"),
                ("Faltó", "Falto"),
                ("Retardo", "Retardo")
            ]:
                tk.Radiobutton(
                    fila, text=texto_rb,
                    variable=estado_var, value=valor_rb,
                    bg=color, fg=TEXTO_BLANCO,
                    selectcolor=VINO_PRIMARIO,
                    activebackground=color,
                    activeforeground=TEXTO_BLANCO,
                    font=("Segoe UI", 9),
                    command=al_cambiar_estado
                ).pack(side="left", padx=3)

            incidencia_actual = INCIDENCIAS.setdefault(grupo_asignado, {}).get(alumno)
            tiene_inc_var = tk.BooleanVar(value=bool(incidencia_actual))
            tipo_inc_var = tk.StringVar(
                value=incidencia_actual if incidencia_actual in TIPOS_INCIDENCIA else TIPOS_INCIDENCIA[0]
            )

            combo_inc = ttk.Combobox(
                fila,
                textvariable=tipo_inc_var,
                values=TIPOS_INCIDENCIA,
                state="readonly" if tiene_inc_var.get() else "disabled",
                width=18
            )

            def al_seleccionar_tipo(event=None, nom=alumno, chk=tiene_inc_var, cmb_var=tipo_inc_var):
                if chk.get():
                    INCIDENCIAS[grupo_asignado][nom] = cmb_var.get()
                    actualizar_resumen()

            def al_cambiar_incidencia(nom=alumno, chk=tiene_inc_var, cmb_var=tipo_inc_var, cmb_widget=combo_inc):
                if chk.get():
                    cmb_widget.configure(state="readonly")
                    INCIDENCIAS[grupo_asignado][nom] = cmb_var.get()
                else:
                    cmb_widget.configure(state="disabled")
                    INCIDENCIAS[grupo_asignado][nom] = None
                actualizar_resumen()

            tk.Checkbutton(
                fila, text="Sí",
                variable=tiene_inc_var,
                bg=color, fg=TEXTO_BLANCO,
                selectcolor=VINO_PRIMARIO,
                activebackground=color,
                activeforeground=TEXTO_BLANCO,
                command=al_cambiar_incidencia
            ).pack(side="left", padx=12)

            combo_inc.bind("<<ComboboxSelected>>", al_seleccionar_tipo)
            combo_inc.pack(side="left", padx=6)

        actualizar_resumen()
        lienzo.update_idletasks()
        lienzo.configure(scrollregion=lienzo.bbox("all"))

    busqueda_var.trace_add("write", lambda *args: cargar_lista(busqueda_var.get()))
    cargar_lista()

# --- JUSTIFICANTES (EXCLUSIVO DEL DIRECTOR) ---
def mostrar_justificante():
    if usuario_activo["rol"] != "Director":
        messagebox.showwarning("Acceso restringido", "Solo el director puede generar justificantes.")
        mostrar_menu_docente()
        return

    limpiar_contenido()
    titulo("Generar justificante (Dirección)", "Completa los datos de la inasistencia del alumno.")

    cuerpo = tk.Frame(contenido, bg=NEGRO_FONDO)
    cuerpo.pack(fill="both", expand=True, padx=25, pady=5)

    lienzo = tk.Canvas(cuerpo, bg=NEGRO_FONDO, highlightthickness=0)
    barra = ttk.Scrollbar(
        cuerpo, orient="vertical", command=lienzo.yview
    )
    formulario = tk.Frame(lienzo, bg=NEGRO_FONDO)

    win = lienzo.create_window(
        (0, 0), window=formulario, anchor="nw"
    )
    formulario.bind(
        "<Configure>",
        lambda e: lienzo.configure(scrollregion=lienzo.bbox("all"))
    )
    lienzo.bind(
        "<Configure>",
        lambda e: lienzo.itemconfigure(win, width=e.width)
    )
    lienzo.configure(yscrollcommand=barra.set)
    lienzo.pack(side="left", fill="both", expand=True)
    barra.pack(side="right", fill="y")

    variables = {
        "Alumno": tk.StringVar(),
        "Grado y grupo": tk.StringVar(value=GRADOS[0]),
        "Emitido por": tk.StringVar(value=usuario_activo["user"]),
        "Fecha de falta": tk.StringVar(
            value=datetime.now().strftime("%d/%m/%Y")
        ),
        "Días de ausencia": tk.StringVar(value="1"),
        "Motivo": tk.StringVar(value="Enfermedad"),
        "Tutor": tk.StringVar(),
        "Teléfono": tk.StringVar()
    }

    caja = tk.Frame(
        formulario, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=20, pady=12
    )
    caja.pack(fill="x", pady=5)

    fila = 0
    for campo_key, variable in variables.items():
        tk.Label(
            caja, text=campo_key + ":",
            bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold")
        ).grid(row=fila, column=0, sticky="w", pady=5, padx=5)

        if campo_key == "Alumno":
            entrada = ttk.Combobox(
                caja, textvariable=variable,
                values=ALUMNOS
            )
        elif campo_key == "Grado y grupo":
            entrada = ttk.Combobox(
                caja, textvariable=variable,
                values=GRADOS, state="readonly"
            )
        elif campo_key == "Emitido por":
            entrada = tk.Entry(
                caja, textvariable=variable, state="readonly",
                bg=NEGRO_FONDO, fg=TEXTO_BLANCO, relief="flat"
            )
        elif campo_key == "Motivo":
            entrada = ttk.Combobox(
                caja, textvariable=variable,
                values=[
                    "Enfermedad", "Cita médica",
                    "Asunto familiar", "Trámite", "Otro"
                ],
                state="readonly"
            )
        elif campo_key == "Días de ausencia":
            entrada = tk.Spinbox(
                caja, from_=1, to=30,
                textvariable=variable, bg=NEGRO_FONDO,
                fg=TEXTO_BLANCO, buttonbackground=VINO_PRIMARIO
            )
        elif campo_key == "Teléfono":
            entrada = tk.Entry(
                caja, textvariable=variable, bg=NEGRO_FONDO,
                fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
            )
            entrada.configure(
                validate="key",
                validatecommand=(
                    ventana.register(
                        lambda p: p.isdigit() or p == ""
                    ),
                    "%P"
                )
            )
        else:
            entrada = tk.Entry(
                caja, textvariable=variable, bg=NEGRO_FONDO,
                fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
            )

        entrada.grid(
            row=fila, column=1, sticky="ew",
            padx=10, pady=5, ipady=4
        )
        fila += 1

    caja.columnconfigure(1, weight=1)

    tk.Label(
        caja, text="Descripción:",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=fila, column=0, sticky="nw", padx=5, pady=5)

    descripcion = tk.Text(
        caja, height=3, font=("Segoe UI", 10), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    descripcion.grid(
        row=fila, column=1, sticky="ew",
        padx=10, pady=5
    )

    def limpiar_formulario():
        for campo_key, variable in variables.items():
            if campo_key == "Grado y grupo":
                variable.set(GRADOS[0])
            elif campo_key == "Emitido por":
                variable.set(usuario_activo["user"])
            elif campo_key == "Fecha de falta":
                variable.set(datetime.now().strftime("%d/%m/%Y"))
            elif campo_key == "Días de ausencia":
                variable.set("1")
            elif campo_key == "Motivo":
                variable.set("Enfermedad")
            else:
                variable.set("")
        descripcion.delete("1.0", "end")

    def generar():
        if not variables["Alumno"].get().strip():
            messagebox.showwarning(
                "Falta información", "Escribe o selecciona el nombre del alumno."
            )
            return

        if not variables["Tutor"].get().strip():
            messagebox.showwarning(
                "Falta información", "Escribe el nombre del tutor."
            )
            return

        datos = "\n".join(
            f"{campo_key}: {variable.get()}"
            for campo_key, variable in variables.items()
        )
        datos += "\nDescripción: " + descripcion.get("1.0", "end").strip()

        JUSTIFICANTES.append(datos)

        messagebox.showinfo(
            "Justificante generado",
            datos + "\n\nEl justificante quedó registrado en esta sesión."
        )

    acciones = tk.Frame(formulario, bg=NEGRO_FONDO)
    acciones.pack(pady=8)

    boton(
        acciones, "GENERAR JUSTIFICANTE", generar, True
    ).pack(side="left", padx=5)

    boton(
        acciones, "LIMPIAR", limpiar_formulario
    ).pack(side="left", padx=5)

    boton(
        acciones, "ANTERIOR", mostrar_directivo
    ).pack(side="left", padx=5)


# --- CARTAS COMPROMISO (EXCLUSIVO DEL DIRECTOR) ---
def mostrar_carta_compromiso():
    if usuario_activo["rol"] != "Director":
        messagebox.showwarning("Acceso restringido", "Solo el director puede generar cartas compromiso.")
        mostrar_menu_docente()
        return

    limpiar_contenido()
    titulo("Generar carta compromiso (Dirección)", "Registra los acuerdos y compromisos con el alumno y tutor.")

    caja = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=20, pady=12
    )
    caja.pack(fill="both", expand=True, padx=25, pady=8)

    alumno_var = tk.StringVar()
    grado_var = tk.StringVar(value=GRADOS[0])
    tutor_var = tk.StringVar()
    fecha_var = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
    motivo_var = tk.StringVar(value="Conducta")
    compromisos_var = tk.StringVar(value="Asistencia puntual y seguimiento diario en casa")

    caja.columnconfigure(1, weight=1)

    def fila_campo(texto, widget_creator, fila):
        tk.Label(
            caja, text=texto + ":",
            bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold")
        ).grid(row=fila, column=0, sticky="w", pady=5)
        w = widget_creator()
        w.grid(row=fila, column=1, sticky="ew", padx=10, pady=4, ipady=3)
        return w

    fila_campo(
        "Alumno",
        lambda: ttk.Combobox(caja, textvariable=alumno_var, values=ALUMNOS),
        0
    )
    fila_campo(
        "Grado y grupo",
        lambda: ttk.Combobox(caja, textvariable=grado_var, values=GRADOS, state="readonly"),
        1
    )
    fila_campo(
        "Padre / Madre / Tutor",
        lambda: tk.Entry(
            caja, textvariable=tutor_var, bg=NEGRO_FONDO,
            fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
        ),
        2
    )
    fila_campo(
        "Fecha",
        lambda: tk.Entry(
            caja, textvariable=fecha_var, bg=NEGRO_FONDO,
            fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
        ),
        3
    )
    fila_campo(
        "Motivo principal",
        lambda: ttk.Combobox(
            caja, textvariable=motivo_var,
            values=["Conducta", "Inasistencia reiterada", "Bajo rendimiento / Tareas", "Convivencia escolar", "Otro"],
            state="readonly"
        ),
        4
    )
    fila_campo(
        "Compromiso acordado",
        lambda: tk.Entry(
            caja, textvariable=compromisos_var, bg=NEGRO_FONDO,
            fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
        ),
        5
    )

    tk.Label(
        caja, text="Observaciones / Acuerdos:",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=6, column=0, sticky="nw", pady=5)

    observaciones = tk.Text(
        caja, height=3, font=("Segoe UI", 10), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    observaciones.grid(row=6, column=1, sticky="ew", padx=10, pady=4)

    def guardar_carta():
        if not alumno_var.get().strip():
            messagebox.showwarning("Falta información", "Escribe o selecciona el nombre del alumno.")
            return
        if not tutor_var.get().strip():
            messagebox.showwarning("Falta información", "Escribe el nombre del padre, madre o tutor.")
            return

        carta = {
            "Alumno": alumno_var.get().strip(),
            "Grado": grado_var.get(),
            "Tutor": tutor_var.get().strip(),
            "Fecha": fecha_var.get().strip(),
            "Motivo": motivo_var.get(),
            "Compromiso": compromisos_var.get().strip(),
            "Observaciones": observaciones.get("1.0", "end").strip(),
            "Director": usuario_activo["user"]
        }
        CARTAS_COMPROMISO.append(carta)

        messagebox.showinfo(
            "Carta compromiso generada",
            f"Alumno: {carta['Alumno']} ({carta['Grado']})\n"
            f"Tutor: {carta['Tutor']}\n"
            f"Motivo: {carta['Motivo']}\n"
            f"Compromiso: {carta['Compromiso']}\n"
            f"Fecha: {carta['Fecha']}\n\n"
            f"Cartas compromiso registradas en esta sesión: {len(CARTAS_COMPROMISO)}"
        )

    def limpiar_carta():
        alumno_var.set("")
        grado_var.set(GRADOS[0])
        tutor_var.set("")
        fecha_var.set(datetime.now().strftime("%d/%m/%Y"))
        motivo_var.set("Conducta")
        compromisos_var.set("Asistencia puntual y seguimiento diario en casa")
        observaciones.delete("1.0", "end")

    botones = tk.Frame(caja, bg=NEGRO_PANEL)
    botones.grid(row=7, column=0, columnspan=2, pady=10)

    boton(botones, "GENERAR CARTA COMPROMISO", guardar_carta, True).pack(side="left", padx=5)
    boton(botones, "LIMPIAR", limpiar_carta).pack(side="left", padx=5)
    boton(botones, "ANTERIOR", mostrar_directivo).pack(side="left", padx=5)


# --- REPORTES Y ALERTAS (DOCENTE) ---
def mostrar_reportes():
    limpiar_contenido()
    titulo("Reportes y alertas", "Indica la incidencia ocurrida y su nivel de riesgo.")

    caja = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=20, pady=12
    )
    caja.pack(fill="both", expand=True, padx=25, pady=8)

    alumno = tk.StringVar()
    grupo_inicial = usuario_activo["grupo"] if usuario_activo["grupo"] else "1° A"
    grado = tk.StringVar(value=grupo_inicial)
    docente = tk.StringVar(value=usuario_activo["user"] if usuario_activo["rol"] == "Docente" else "")
    fecha = tk.StringVar(value=datetime.now().strftime("%d/%m/%Y"))
    tipo = tk.StringVar(value=TIPOS_INCIDENCIA[0])
    riesgo = tk.StringVar(value="Medio")
    apercibimiento = tk.BooleanVar(value=False)
    plan_apoyo = tk.BooleanVar(value=False)

    caja.columnconfigure(1, weight=1)

    def campo_form(texto, variable, fila, opciones=None, solo_lectura=False, editable_combo=False):
        tk.Label(
            caja, text=texto + ":",
            bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold")
        ).grid(row=fila, column=0, sticky="w", pady=5)

        if solo_lectura:
            w = tk.Entry(
                caja, textvariable=variable, state="readonly",
                bg=NEGRO_FONDO, fg=TEXTO_BLANCO, relief="flat"
            )
        elif opciones:
            w = ttk.Combobox(
                caja, textvariable=variable,
                values=opciones, state="normal" if editable_combo else "readonly"
            )
        else:
            w = tk.Entry(
                caja, textvariable=variable, bg=NEGRO_FONDO,
                fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
            )

        w.grid(
            row=fila, column=1, sticky="ew",
            padx=10, pady=4, ipady=3
        )

    campo_form("Alumno", alumno, 0, opciones=ALUMNOS, editable_combo=True)

    es_docente = (usuario_activo["rol"] == "Docente")
    campo_form(
        "Grado y grupo", grado, 1,
        GRADOS if not es_docente else None, solo_lectura=es_docente
    )

    campo_form("Docente", docente, 2, solo_lectura=es_docente)
    campo_form("Fecha", fecha, 3)
    campo_form("Incidencia ocurrida", tipo, 4, TIPOS_INCIDENCIA)
    campo_form("Nivel de riesgo", riesgo, 5, ["Bajo", "Medio", "Alto"])

    tk.Label(
        caja, text="Descripción:",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=6, column=0, sticky="nw", pady=5)

    descripcion = tk.Text(
        caja, height=2, font=("Segoe UI", 10), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    descripcion.grid(row=6, column=1, sticky="ew", padx=10, pady=4)

    tk.Label(
        caja, text="Acción propuesta:",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).grid(row=7, column=0, sticky="nw", pady=5)

    accion = tk.Text(
        caja, height=2, font=("Segoe UI", 10), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    accion.grid(row=7, column=1, sticky="ew", padx=10, pady=4)

    tk.Checkbutton(
        caja, text="Generar apercibimiento",
        variable=apercibimiento, bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        selectcolor=VINO_PRIMARIO, activebackground=NEGRO_PANEL,
        activeforeground=TEXTO_BLANCO
    ).grid(row=8, column=1, sticky="w", padx=10, pady=2)

    tk.Checkbutton(
        caja, text="Generar plan de recuperación",
        variable=plan_apoyo, bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        selectcolor=VINO_PRIMARIO, activebackground=NEGRO_PANEL,
        activeforeground=TEXTO_BLANCO
    ).grid(row=9, column=1, sticky="w", padx=10, pady=2)

    def generar_reporte():
        alumno_txt = alumno.get().strip()
        if not alumno_txt:
            messagebox.showwarning(
                "Falta información", "Escribe o selecciona el nombre del alumno."
            )
            return

        if not docente.get().strip():
            messagebox.showwarning(
                "Falta información", "Escribe el nombre del docente."
            )
            return

        grado_txt = grado.get()
        tipo_txt = tipo.get()

        reporte = {
            "Alumno": alumno_txt,
            "Grado": grado_txt,
            "Docente": docente.get().strip(),
            "Fecha": fecha.get(),
            "Tipo": tipo_txt,
            "Riesgo": riesgo.get(),
            "Descripción": descripcion.get("1.0", "end").strip(),
            "Acción": accion.get("1.0", "end").strip(),
            "Apercibimiento": apercibimiento.get(),
            "Plan de recuperación": plan_apoyo.get()
        }

        REPORTES.append(reporte)

        if grado_txt in ESTADOS and alumno_txt in ESTADOS[grado_txt]:
            if tipo_txt == "Inasistencia":
                ESTADOS[grado_txt][alumno_txt] = "Falto"
            elif tipo_txt == "Retardo":
                ESTADOS[grado_txt][alumno_txt] = "Retardo"
            else:
                INCIDENCIAS[grado_txt][alumno_txt] = tipo_txt

        messagebox.showinfo(
            "Reporte generado",
            f"Alumno: {reporte['Alumno']}\n"
            f"Grado: {reporte['Grado']}\n"
            f"Incidencia: {reporte['Tipo']}\n"
            f"Riesgo: {reporte['Riesgo']}\n"
            f"Fecha: {reporte['Fecha']}\n"
            f"Reportes registrados en esta sesión: {len(REPORTES)}"
        )

    def limpiar_reporte():
        alumno.set("")
        if not es_docente:
            grado.set("1° A")
            docente.set("")
        fecha.set(datetime.now().strftime("%d/%m/%Y"))
        tipo.set(TIPOS_INCIDENCIA[0])
        riesgo.set("Medio")
        apercibimiento.set(False)
        plan_apoyo.set(False)
        descripcion.delete("1.0", "end")
        accion.delete("1.0", "end")

    botones = tk.Frame(caja, bg=NEGRO_PANEL)
    botones.grid(row=10, column=0, columnspan=2, pady=10)

    boton(
        botones, "GENERAR REPORTE", generar_reporte, True
    ).pack(side="left", padx=5)

    boton(
        botones, "LIMPIAR", limpiar_reporte
    ).pack(side="left", padx=5)

    boton(
        botones, "ANTERIOR", mostrar_menu_docente
    ).pack(side="left", padx=5)


# --- DASHBOARD DEL DIRECTOR (GRÁFICA + ALERTAS DE INCIDENCIAS DE TODOS LOS DOCENTES) ---
def mostrar_dashboard_director():
    limpiar_contenido()
    titulo(
        "Dashboard Directivo",
        "Desglose en tiempo real y alertas de incidencias registradas por todos los docentes."
    )

    barra_controles = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=16, pady=10
    )
    barra_controles.pack(fill="x", padx=25, pady=(0, 8))

    tk.Label(
        barra_controles, text="Seleccionar grupo:",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 10, "bold")
    ).pack(side="left", padx=(0, 10))

    opciones_grupo = ["Todos los grupos"] + GRADOS
    grupo_sel_var = tk.StringVar(value="Todos los grupos")

    combo_grupo = ttk.Combobox(
        barra_controles, textvariable=grupo_sel_var,
        values=opciones_grupo, state="readonly", width=22
    )
    combo_grupo.pack(side="left", padx=(0, 15))

    tk.Canvas(barra_controles, width=14, height=14, bg="#E57373", highlightthickness=0).pack(side="left", padx=(8, 4))
    tk.Label(
        barra_controles, text="Incidencias",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 9, "bold")
    ).pack(side="left", padx=(0, 12))

    tk.Canvas(barra_controles, width=14, height=14, bg="#FBBF24", highlightthickness=0).pack(side="left", padx=(0, 4))
    tk.Label(
        barra_controles, text="Faltas",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 9, "bold")
    ).pack(side="left", padx=(0, 12))

    tk.Canvas(barra_controles, width=14, height=14, bg="#38BDF8", highlightthickness=0).pack(side="left", padx=(0, 4))
    tk.Label(
        barra_controles, text="Retardos",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 9, "bold")
    ).pack(side="left")

    boton(
        barra_controles, "VOLVER AL RESUMEN", mostrar_directivo, True
    ).pack(side="right")

    zona_desglose = tk.Frame(contenido, bg=NEGRO_FONDO)
    zona_desglose.pack(fill="x", padx=20, pady=(0, 8))

    panel_grafica = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=14, pady=10
    )
    panel_grafica.pack(fill="both", expand=True, padx=25, pady=(0, 8))

    lienzo_grafica = tk.Canvas(
        panel_grafica, bg=NEGRO_FONDO,
        highlightbackground=BORDE_COLOR, highlightthickness=1, height=230
    )
    lienzo_grafica.pack(fill="both", expand=True)

    # Panel de alertas de incidencias de todos los docentes
    panel_alertas_dash = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=14, pady=10
    )
    panel_alertas_dash.pack(fill="both", expand=True, padx=25, pady=(0, 12))

    tk.Label(
        panel_alertas_dash,
        text="Alertas de Incidencias Registradas por los Docentes",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 11, "bold")
    ).pack(anchor="w", pady=(0, 5))

    frame_alertas = tk.Frame(panel_alertas_dash, bg=NEGRO_PANEL)
    frame_alertas.pack(fill="both", expand=True)

    lienzo_alertas = tk.Canvas(frame_alertas, bg=NEGRO_PANEL, highlightthickness=0, height=130)
    barra_alertas = ttk.Scrollbar(frame_alertas, orient="vertical", command=lienzo_alertas.yview)
    scroll_alertas = tk.Frame(lienzo_alertas, bg=NEGRO_PANEL)

    win_alt = lienzo_alertas.create_window((0, 0), window=scroll_alertas, anchor="nw")
    scroll_alertas.bind("<Configure>", lambda e: lienzo_alertas.configure(scrollregion=lienzo_alertas.bbox("all")))
    lienzo_alertas.bind("<Configure>", lambda e: lienzo_alertas.itemconfigure(win_alt, width=e.width))
    lienzo_alertas.configure(yscrollcommand=barra_alertas.set)

    lienzo_alertas.pack(side="left", fill="both", expand=True)
    barra_alertas.pack(side="right", fill="y")

    _ultimo_conteo_reportes = [len(REPORTES)]

    def refrescar_alertas(seleccion):
        for w in scroll_alertas.winfo_children():
            w.destroy()

        alertas_visibles = []
        for rep in REPORTES:
            if seleccion != "Todos los grupos" and rep.get("Grado") != seleccion:
                continue
            alertas_visibles.append(("reporte", rep))

        for g in (GRADOS if seleccion == "Todos los grupos" else [seleccion]):
            for alum, inc_tipo in INCIDENCIAS.get(g, {}).items():
                if inc_tipo:
                    ya_en_reporte = any(
                        r.get("Alumno") == alum and r.get("Grado") == g and r.get("Tipo") == inc_tipo
                        for _, r in alertas_visibles
                    )
                    if not ya_en_reporte:
                        alertas_visibles.append((
                            "pase_lista",
                            {
                                "Alumno": alum,
                                "Grado": g,
                                "Tipo": inc_tipo,
                                "Riesgo": "Medio",
                                "Docente": f"Docente {g}",
                                "Fecha": datetime.now().strftime("%d/%m/%Y"),
                                "Descripción": "Marcada directamente en el pase de lista."
                            }
                        ))

        if not alertas_visibles:
            tk.Label(
                scroll_alertas,
                text="No hay alertas de incidencias registradas para este filtro.",
                bg=NEGRO_PANEL, fg=TEXTO_GRIS, font=("Segoe UI", 9, "italic")
            ).pack(anchor="w", padx=8, pady=4)
            return

        for origen, rep in alertas_visibles:
            riesgo = rep.get("Riesgo", "Medio")
            if riesgo == "Alto":
                bg_box, fg_box, tag = "#5A1818", "#FFCDD2", "[ALERTA ALTA]"
            elif riesgo == "Bajo":
                bg_box, fg_box, tag = "#1E3A5F", "#BAE6FD", "[ALERTA BAJA]"
            else:
                bg_box, fg_box, tag = "#5A4A18", "#FFF9C4", "[ALERTA MEDIA]"

            fuente_txt = "Pase de lista" if origen == "pase_lista" else "Reporte"
            box = tk.Frame(scroll_alertas, bg=bg_box, padx=10, pady=5)
            box.pack(fill="x", pady=2, padx=4)

            txt = (
                f"{tag} ({fuente_txt}) | Alumno: {rep['Alumno']} ({rep['Grado']}) — Incidencia: {rep['Tipo']}\n"
                f"Docente: {rep['Docente']} | Fecha: {rep['Fecha']} | Detalle: {rep['Descripción'] or 'Sin descripción'}"
            )
            tk.Label(
                box, text=txt, bg=bg_box, fg=fg_box,
                font=("Segoe UI", 9), justify="left"
            ).pack(anchor="w")

    def refrescar_desglose_y_grafica(event=None):
        seleccion = grupo_sel_var.get()
        grupos_a_mostrar = GRADOS if seleccion == "Todos los grupos" else [seleccion]

        datos = []
        total_inc = 0
        total_fal = 0
        total_ret = 0

        for g in grupos_a_mostrar:
            _, faltas, retardos, incidencias = resumen_grado(g)
            datos.append((g, incidencias, faltas, retardos))
            total_inc += incidencias
            total_fal += faltas
            total_ret += retardos

        for w in zona_desglose.winfo_children():
            w.destroy()

        alcance = "Todos los grupos" if seleccion == "Todos los grupos" else f"Grupo {seleccion}"
        tarjeta(zona_desglose, "INCIDENCIAS", total_inc, alcance)
        tarjeta(zona_desglose, "FALTAS", total_fal, alcance)
        tarjeta(zona_desglose, "RETARDOS", total_ret, alcance)

        refrescar_alertas(seleccion)

        lienzo_grafica.delete("all")
        ancho = lienzo_grafica.winfo_width()
        alto = lienzo_grafica.winfo_height()
        if ancho < 100 or alto < 80:
            return

        max_val = max(
            [max(inc, fal, ret) for _, inc, fal, ret in datos] + [5]
        )

        margen_izq = 60
        margen_der = 35
        margen_sup = 42
        margen_inf = 45

        area_ancho = max(120, ancho - margen_izq - margen_der)
        area_alto = max(60, alto - margen_sup - margen_inf)
        base_y = margen_sup + area_alto

        sub_titulo = (
            "Comparativa por grupo (1° A - 6° A)"
            if seleccion == "Todos los grupos"
            else f"Desglose del grupo {seleccion}"
        )
        lienzo_grafica.create_text(
            ancho / 2, 18,
            text=f"Incidencias, Faltas y Retardos — {sub_titulo}",
            fill=TEXTO_BLANCO, font=("Segoe UI", 11, "bold")
        )

        divisiones = 4
        for d in range(divisiones + 1):
            frac = d / divisiones
            y = base_y - (frac * area_alto)
            valor_etiqueta = int(round(frac * max_val))
            lienzo_grafica.create_line(
                margen_izq, y, ancho - margen_der, y,
                fill="#242424", dash=(3, 3)
            )
            lienzo_grafica.create_text(
                margen_izq - 10, y,
                text=str(valor_etiqueta),
                fill=TEXTO_GRIS, font=("Segoe UI", 8), anchor="e"
            )

        lienzo_grafica.create_line(
            margen_izq, base_y, ancho - margen_der, base_y,
            fill="#4B5563", width=2
        )

        n_grupos = len(datos)
        paso_x = area_ancho / max(1, n_grupos)
        ancho_barra = min(34, max(12, paso_x * 0.18))
        separacion = max(4, ancho_barra * 0.2)

        for idx, (grado_lbl, inc_val, fal_val, ret_val) in enumerate(datos):
            centro_x = margen_izq + (idx + 0.5) * paso_x

            alt_inc = (inc_val / max_val) * area_alto
            x1_inc = centro_x - ancho_barra * 1.5 - separacion
            y1_inc = base_y - alt_inc
            x2_inc = x1_inc + ancho_barra
            lienzo_grafica.create_rectangle(x1_inc, y1_inc, x2_inc, base_y, fill="#E57373", outline="")
            lienzo_grafica.create_text((x1_inc + x2_inc) / 2, y1_inc - 9, text=str(inc_val), fill="#FCA5A5", font=("Segoe UI", 8, "bold"))

            alt_fal = (fal_val / max_val) * area_alto
            x1_fal = centro_x - ancho_barra * 0.5
            y1_fal = base_y - alt_fal
            x2_fal = x1_fal + ancho_barra
            lienzo_grafica.create_rectangle(x1_fal, y1_fal, x2_fal, base_y, fill="#FBBF24", outline="")
            lienzo_grafica.create_text((x1_fal + x2_fal) / 2, y1_fal - 9, text=str(fal_val), fill="#FDE68A", font=("Segoe UI", 8, "bold"))

            alt_ret = (ret_val / max_val) * area_alto
            x1_ret = centro_x + ancho_barra * 0.5 + separacion
            y1_ret = base_y - alt_ret
            x2_ret = x1_ret + ancho_barra
            lienzo_grafica.create_rectangle(x1_ret, y1_ret, x2_ret, base_y, fill="#38BDF8", outline="")
            lienzo_grafica.create_text((x1_ret + x2_ret) / 2, y1_ret - 9, text=str(ret_val), fill="#BAE6FD", font=("Segoe UI", 8, "bold"))

            lienzo_grafica.create_text(
                centro_x, base_y + 16,
                text=grado_lbl,
                fill=TEXTO_BLANCO, font=("Segoe UI", 9, "bold")
            )

    def vigilar_cambios_tiempo_real():
        if not lienzo_grafica.winfo_exists():
            return
        if len(REPORTES) != _ultimo_conteo_reportes[0]:
            _ultimo_conteo_reportes[0] = len(REPORTES)
            refrescar_desglose_y_grafica()
        ventana.after(500, vigilar_cambios_tiempo_real)

    combo_grupo.bind("<<ComboboxSelected>>", refrescar_desglose_y_grafica)
    lienzo_grafica.bind("<Configure>", refrescar_desglose_y_grafica)
    ventana.after(50, refrescar_desglose_y_grafica)
    ventana.after(500, vigilar_cambios_tiempo_real)


# --- GESTIÓN EXCLUSIVA DEL DIRECTOR (DOCENTES Y ALUMNOS) ---
def mostrar_gestion_directivo():
    if usuario_activo["rol"] != "Director":
        messagebox.showwarning("Acceso restringido", "Solo el director puede gestionar docentes y alumnos.")
        mostrar_menu_docente()
        return

    limpiar_contenido()
    titulo(
        "Gestión de Personal y Alumnos (Dirección)",
        "Únicamente el director puede agregar o eliminar docentes y alumnos."
    )

    notebook = ttk.Notebook(contenido)
    notebook.pack(fill="both", expand=True, padx=25, pady=10)

    tab_docentes = tk.Frame(notebook, bg=NEGRO_FONDO)
    notebook.add(tab_docentes, text="  Docentes y Credenciales  ")

    tab_alumnos = tk.Frame(notebook, bg=NEGRO_FONDO)
    notebook.add(tab_alumnos, text="  Alumnos  ")

    # --- SECCIÓN 1: DOCENTES ---
    f_izq_doc = tk.Frame(
        tab_docentes, bg=NEGRO_PANEL, highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=15
    )
    f_izq_doc.pack(side="left", fill="y", padx=10, pady=10)

    tk.Label(
        f_izq_doc, text="Añadir / Editar Docente",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=(0, 10))

    tk.Label(f_izq_doc, text="Usuario ID (ej. docente7):", bg=NEGRO_PANEL, fg=TEXTO_GRIS).pack(anchor="w")
    txt_id_doc = tk.Entry(
        f_izq_doc, font=("Segoe UI", 10), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat", width=25
    )
    txt_id_doc.pack(anchor="w", pady=4, ipady=3)

    tk.Label(f_izq_doc, text="Contraseña:", bg=NEGRO_PANEL, fg=TEXTO_GRIS).pack(anchor="w")
    txt_pwd_doc = tk.Entry(
        f_izq_doc, font=("Segoe UI", 10), show="*", bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat", width=25
    )
    txt_pwd_doc.pack(anchor="w", pady=4, ipady=3)

    tk.Label(f_izq_doc, text="Grupo asignado:", bg=NEGRO_PANEL, fg=TEXTO_GRIS).pack(anchor="w")
    cmb_grupo_doc = ttk.Combobox(f_izq_doc, values=GRADOS, state="readonly", width=23)
    cmb_grupo_doc.pack(anchor="w", pady=4)
    if GRADOS:
        cmb_grupo_doc.set(GRADOS[0])

    def guardar_docente():
        uid = txt_id_doc.get().strip()
        pwd = txt_pwd_doc.get().strip()
        grp = cmb_grupo_doc.get()
        if not uid or not pwd:
            messagebox.showwarning("Campos vacíos", "Introduce el usuario y contraseña.")
            return
        CREDENCIALES[uid] = {"password": pwd, "grupo": grp}
        messagebox.showinfo("Éxito", f"Docente '{uid}' guardado correctamente.")
        actualizar_lista_docentes()
        txt_id_doc.delete(0, "end")
        txt_pwd_doc.delete(0, "end")

    boton(f_izq_doc, "GUARDAR / CREAR DOCENTE", guardar_docente, True).pack(anchor="w", pady=(15, 0))

    f_der_doc = tk.Frame(
        tab_docentes, bg=NEGRO_PANEL, highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=15
    )
    f_der_doc.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    tk.Label(
        f_der_doc, text="Docentes Registrados",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=(0, 10))

    tree_docentes_frame = tk.Frame(f_der_doc, bg=NEGRO_PANEL)
    tree_docentes_frame.pack(fill="both", expand=True)

    columns_doc = ("Usuario", "Grupo")
    tree_doc = ttk.Treeview(tree_docentes_frame, columns=columns_doc, show="headings", height=10)
    tree_doc.heading("Usuario", text="Usuario")
    tree_doc.heading("Grupo", text="Grupo Asignado")
    tree_doc.column("Usuario", width=150)
    tree_doc.column("Grupo", width=150)

    scrollbar_doc = ttk.Scrollbar(tree_docentes_frame, orient="vertical", command=tree_doc.yview)
    tree_doc.configure(yscrollcommand=scrollbar_doc.set)
    tree_doc.pack(side="left", fill="both", expand=True)
    scrollbar_doc.pack(side="right", fill="y")

    def actualizar_lista_docentes():
        for item in tree_doc.get_children():
            tree_doc.delete(item)
        for u, data in CREDENCIALES.items():
            if u == "director":
                continue
            tree_doc.insert("", "end", values=(u, data["grupo"]))

    def eliminar_docente():
        seleccion = tree_doc.selection()
        if not seleccion:
            messagebox.showwarning("Seleccionar", "Selecciona un docente de la lista para eliminar.")
            return
        item_vals = tree_doc.item(seleccion[0], "values")
        user_to_del = item_vals[0]
        if user_to_del in CREDENCIALES:
            del CREDENCIALES[user_to_del]
            messagebox.showinfo("Eliminado", f"Docente {user_to_del} eliminado.")
            actualizar_lista_docentes()

    boton(f_der_doc, "ELIMINAR DOCENTE SELECCIONADO", eliminar_docente).pack(anchor="w", pady=10)
    actualizar_lista_docentes()

    # --- SECCIÓN 2: ALUMNOS ---
    f_izq_al = tk.Frame(
        tab_alumnos, bg=NEGRO_PANEL, highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=15
    )
    f_izq_al.pack(side="left", fill="y", padx=10, pady=10)

    tk.Label(
        f_izq_al, text="Añadir Alumno",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=(0, 10))

    tk.Label(f_izq_al, text="Nombre Completo:", bg=NEGRO_PANEL, fg=TEXTO_GRIS).pack(anchor="w")
    txt_nombre_al = tk.Entry(
        f_izq_al, font=("Segoe UI", 10), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat", width=25
    )
    txt_nombre_al.pack(anchor="w", pady=4, ipady=3)

    tk.Label(f_izq_al, text="Grado y Grupo:", bg=NEGRO_PANEL, fg=TEXTO_GRIS).pack(anchor="w")
    cmb_grupo_al = ttk.Combobox(f_izq_al, values=GRADOS, state="readonly", width=23)
    cmb_grupo_al.pack(anchor="w", pady=4)
    if GRADOS:
        cmb_grupo_al.set(GRADOS[0])

    def guardar_alumno():
        nombre = txt_nombre_al.get().strip()
        grupo_sel = cmb_grupo_al.get()
        if not nombre:
            messagebox.showwarning("Nombre vacío", "Introduce el nombre completo del alumno.")
            return
        if nombre not in ALUMNOS:
            ALUMNOS.append(nombre)

        for g in GRADOS:
            ESTADOS[g][nombre] = "Asistio"
            INCIDENCIAS[g][nombre] = None

        messagebox.showinfo("Éxito", f"Alumno '{nombre}' registrado en el sistema ({grupo_sel}).")
        actualizar_lista_alumnos()
        txt_nombre_al.delete(0, "end")

    boton(f_izq_al, "REGISTRAR ALUMNO", guardar_alumno, True).pack(anchor="w", pady=(15, 0))

    f_der_al = tk.Frame(
        tab_alumnos, bg=NEGRO_PANEL, highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=15
    )
    f_der_al.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    tk.Label(
        f_der_al, text="Alumnos Registrados en el Sistema",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=(0, 10))

    tree_alumnos_frame = tk.Frame(f_der_al, bg=NEGRO_PANEL)
    tree_alumnos_frame.pack(fill="both", expand=True)

    columns_al = ("Nombre",)
    tree_al = ttk.Treeview(tree_alumnos_frame, columns=columns_al, show="headings", height=10)
    tree_al.heading("Nombre", text="Nombre del Alumno")
    tree_al.column("Nombre", width=350)

    scrollbar_al = ttk.Scrollbar(tree_alumnos_frame, orient="vertical", command=tree_al.yview)
    tree_al.configure(yscrollcommand=scrollbar_al.set)
    tree_al.pack(side="left", fill="both", expand=True)
    scrollbar_al.pack(side="right", fill="y")

    def actualizar_lista_alumnos():
        for item in tree_al.get_children():
            tree_al.delete(item)
        for alumno in ALUMNOS:
            tree_al.insert("", "end", values=(alumno,))

    def eliminar_alumno():
        seleccion = tree_al.selection()
        if not seleccion:
            messagebox.showwarning("Seleccionar", "Selecciona un alumno de la lista para eliminar.")
            return
        item_vals = tree_al.item(seleccion[0], "values")
        alumno_to_del = item_vals[0]
        if alumno_to_del in ALUMNOS:
            ALUMNOS.remove(alumno_to_del)
            for g in GRADOS:
                if alumno_to_del in ESTADOS[g]:
                    del ESTADOS[g][alumno_to_del]
                if alumno_to_del in INCIDENCIAS[g]:
                    del INCIDENCIAS[g][alumno_to_del]
            messagebox.showinfo("Eliminado", f"Alumno {alumno_to_del} eliminado del sistema.")
            actualizar_lista_alumnos()

    boton(f_der_al, "ELIMINAR ALUMNO SELECCIONADO", eliminar_alumno).pack(anchor="w", pady=10)
    actualizar_lista_alumnos()

    acciones_gestion = tk.Frame(contenido, bg=NEGRO_FONDO)
    acciones_gestion.pack(anchor="e", padx=25, pady=10)

    boton(acciones_gestion, "VOLVER AL RESUMEN", mostrar_directivo, True).pack(side="left")


# --- RESUMEN GENERAL ---
def mostrar_directivo():
    limpiar_contenido()
    titulo(
        "Resumen general de la escuela",
        "Consulta el estado de asistencia y alertas de incidencias de la institución."
    )

    contenedor_kpis = tk.Frame(contenido, bg=NEGRO_FONDO)
    contenedor_kpis.pack(fill="x", padx=15, pady=5)

    for grado in GRADOS:
        p, f, r, i = resumen_grado(grado)

        card_grado = tk.Frame(
            contenedor_kpis, bg=NEGRO_PANEL,
            highlightbackground=BORDE_COLOR,
            highlightthickness=1,
            padx=10, pady=8
        )
        card_grado.pack(side="left", expand=True, fill="both", padx=4)

        tk.Label(
            card_grado, text=f"GRUPO {grado}", bg=NEGRO_PANEL, fg=VINO_PRIMARIO,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        tk.Label(
            card_grado, text=f"Presentes: {p}", bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
            font=("Segoe UI", 8)
        ).pack(anchor="w", pady=1)

        tk.Label(
            card_grado, text=f"Faltas: {f} | Retardos: {r}", bg=NEGRO_PANEL, fg=TEXTO_GRIS,
            font=("Segoe UI", 8)
        ).pack(anchor="w")

        tk.Label(
            card_grado, text=f"Incidencias: {i}", bg=NEGRO_PANEL, fg=TEXTO_GRIS,
            font=("Segoe UI", 8)
        ).pack(anchor="w")

    panel_alertas = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=10
    )
    panel_alertas.pack(fill="both", expand=True, padx=25, pady=6)

    tk.Label(
        panel_alertas, text="Centro de Notificaciones y Alertas de Incidencias",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 11, "bold")
    ).pack(anchor="w", pady=(0, 5))

    frame_lista_alertas = tk.Frame(panel_alertas, bg=NEGRO_PANEL)
    frame_lista_alertas.pack(fill="both", expand=True)

    lienzo_alertas = tk.Canvas(frame_lista_alertas, bg=NEGRO_PANEL, highlightthickness=0, height=140)
    barra_alertas = ttk.Scrollbar(frame_lista_alertas, orient="vertical", command=lienzo_alertas.yview)
    scroll_inner_alertas = tk.Frame(lienzo_alertas, bg=NEGRO_PANEL)

    win_alt = lienzo_alertas.create_window((0, 0), window=scroll_inner_alertas, anchor="nw")
    scroll_inner_alertas.bind("<Configure>", lambda e: lienzo_alertas.configure(scrollregion=lienzo_alertas.bbox("all")))
    lienzo_alertas.bind("<Configure>", lambda e: lienzo_alertas.itemconfigure(win_alt, width=e.width))
    lienzo_alertas.configure(yscrollcommand=barra_alertas.set)

    lienzo_alertas.pack(side="left", fill="both", expand=True)
    barra_alertas.pack(side="right", fill="y")

    if not REPORTES:
        tk.Label(
            scroll_inner_alertas, text="No hay reportes ni alertas registradas en esta sesión.",
            bg=NEGRO_PANEL, fg=TEXTO_GRIS, font=("Segoe UI", 9, "italic")
        ).pack(anchor="w", padx=10, pady=5)
    else:
        for rep in REPORTES:
            riesgo = rep.get("Riesgo", "Medio")
            if riesgo == "Alto":
                color_bg_alerta = "#5A1818"
                color_txt_alerta = "#FFCDD2"
                etiqueta_riesgo = "[GRAVE - ALTO RIESGO]"
            else:
                color_bg_alerta = "#5A4A18"
                color_txt_alerta = "#FFF9C4"
                etiqueta_riesgo = "[LEVE / MODERADO]"

            card_rep = tk.Frame(scroll_inner_alertas, bg=color_bg_alerta, padx=10, pady=6)
            card_rep.pack(fill="x", pady=3, padx=5)

            info_txt = (
                f"{etiqueta_riesgo} | Alumno: {rep['Alumno']} ({rep['Grado']}) - Incidencia: {rep['Tipo']}\n"
                f"Docente: {rep['Docente']} | Fecha: {rep['Fecha']}\n"
                f"Descripción: {rep['Descripción']}"
            )
            tk.Label(
                card_rep, text=info_txt, bg=color_bg_alerta, fg=color_txt_alerta,
                font=("Segoe UI", 9), justify="left"
            ).pack(anchor="w")

    panel_inferior = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=8
    )
    panel_inferior.pack(fill="x", padx=25, pady=(0, 10))

    tk.Label(
        panel_inferior,
        text=(
            f"Alumnos: {len(ALUMNOS)}  |  Justificantes: {len(JUSTIFICANTES)}  |  "
            f"Cartas compromiso: {len(CARTAS_COMPROMISO)}  |  Reportes: {len(REPORTES)}"
        ),
        bg=NEGRO_PANEL, fg=TEXTO_GRIS,
        font=("Segoe UI", 9)
    ).pack(side="left", padx=5)

    botones = tk.Frame(panel_inferior, bg=NEGRO_PANEL)
    botones.pack(side="right")

    boton(
        botones, "ANTERIOR", destino_anterior_resumen()
    ).pack(side="left", padx=5)

    if usuario_activo["rol"] == "Director":
        boton(
            botones, "JUSTIFICANTES", mostrar_justificante
        ).pack(side="left", padx=5)
#HAMLET SOLANO HERNANDEZ
        boton(
            botones, "CARTAS COMPROMISO", mostrar_carta_compromiso
        ).pack(side="left", padx=5)

        boton(
            botones, "DASHBOARD", mostrar_dashboard_director, True
        ).pack(side="left", padx=5)

        boton(
            botones, "GESTIÓN DE PERSONAL Y ALUMNOS", mostrar_gestion_directivo, True
        ).pack(side="left", padx=5)

    boton(
        botones, "ACTUALIZAR", mostrar_directivo
    ).pack(side="left", padx=5)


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