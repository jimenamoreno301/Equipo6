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


# Acceso basado en contraseñas seguras designadas por grupo (o dirección),
# permitiendo entrar con cualquier nombre de usuario.
ACCESOS_POR_CONTRASENA = {
    "Neza#1A!2026": {"grupo": "1° A", "rol": "Docente"},
    "Neza#2A!2026": {"grupo": "2° A", "rol": "Docente"},
    "Neza#3A!2026": {"grupo": "3° A", "rol": "Docente"},
    "Neza#4A!2026": {"grupo": "4° A", "rol": "Docente"},
    "Neza#5A!2026": {"grupo": "5° A", "rol": "Docente"},
    "Neza#6A!2026": {"grupo": "6° A", "rol": "Docente"},
    "DirNeza$2026#Admin": {"grupo": None, "rol": "Director"},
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

ESTADOS = {
    grado: {alumno: "Asistio" for alumno in ALUMNOS}
    for grado in GRADOS
}

INCIDENCIAS = {
    grado: {alumno: False for alumno in ALUMNOS}
    for grado in GRADOS
}

REPORTES = []
JUSTIFICANTES = []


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
    incidencias = sum(INCIDENCIAS[grado].values())
    return presentes, faltas, retardos, incidencias


def mostrar_login():
    limpiar_contenido()
    btn_salir.pack_forget()

    caja = tk.Frame(
        contenido, bg=NEGRO_PANEL,
        highlightbackground=BORDE_COLOR,
        highlightthickness=1,
        padx=35, pady=30
    )
    caja.place(relx=0.5, rely=0.5, anchor="center", width=420)

    tk.Label(
        caja, text="INICIAR SESIÓN",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
        font=("Segoe UI", 18, "bold")
    ).pack(pady=(0, 20))

    tk.Label(
        caja, text="Usuario (cualquier nombre)",
        bg=NEGRO_PANEL, fg=TEXTO_GRIS
    ).pack(anchor="w", pady=(5, 0))

    usuario = tk.Entry(
        caja, font=("Segoe UI", 11), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    usuario.pack(fill="x", pady=6, ipady=7)

    tk.Label(
        caja, text="Contraseña de grupo / dirección",
        bg=NEGRO_PANEL, fg=TEXTO_GRIS
    ).pack(anchor="w", pady=(8, 0))

    contrasena = tk.Entry(
        caja, font=("Segoe UI", 11), show="*", bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat"
    )
    contrasena.pack(fill="x", pady=6, ipady=7)

    tk.Label(
        caja,
        text=(
            "Ingresa cualquier usuario y la clave asignada:\n"
            "1° A: Neza#1A!2026 | 2° A: Neza#2A!2026 | 3° A: Neza#3A!2026\n"
            "4° A: Neza#4A!2026 | 5° A: Neza#5A!2026 | 6° A: Neza#6A!2026\n"
            "Director: DirNeza$2026#Admin"
        ),
        bg=NEGRO_PANEL, fg=TEXTO_GRIS,
        font=("Segoe UI", 8),
        justify="left",
        wraplength=350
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

        if pwd in ACCESOS_POR_CONTRASENA:
            acceso = ACCESOS_POR_CONTRASENA[pwd]
            usuario_activo["user"] = user
            usuario_activo["grupo"] = acceso["grupo"]
            usuario_activo["rol"] = acceso["rol"]

            btn_salir.pack(side="right", padx=25)
            if acceso["rol"] == "Director":
                mostrar_directivo()
            else:
                mostrar_menu_docente()
        else:
            messagebox.showerror(
                "Acceso denegado",
                "Contraseña no válida para ningún grupo o dirección."
            )

    boton(caja, "ENTRAR", entrar, True).pack(fill="x", pady=(12, 0))
    contrasena.bind("<Return>", lambda e: entrar())
    usuario.focus_set()


def mostrar_menu_docente():
    limpiar_contenido()
    titulo(
        f"Bienvenido, {usuario_activo['user']} (Grupo asignado: {usuario_activo['grupo']})",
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
        ("CONTROL DE ASISTENCIA",
         f"Registra presentes, faltas, retardos e incidencias para tu grupo ({usuario_activo['grupo']}).",
         mostrar_asistencia),
        ("JUSTIFICANTES",
         "Registra y genera justificantes de inasistencia.",
         mostrar_justificante),
        ("REPORTES Y ALERTAS",
         "Registra incidencias y niveles de riesgo.",
         mostrar_reportes),
        ("RESUMEN GENERAL",
         "Consulta los datos generales de los grupos.",
         mostrar_directivo)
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


def mostrar_asistencia():
    limpiar_contenido()
    grupo_asignado = usuario_activo["grupo"]
    titulo(f"Control de asistencia - Grupo {grupo_asignado}", "Busca o marca el estado de cada alumno.")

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

    lista_contenedor = tk.Frame(contenido, bg=NEGRO_PANEL)
    lista_contenedor.pack(
        fill="both", expand=True, padx=25, pady=(0, 10)
    )

    lienzo = tk.Canvas(
        lista_contenedor, bg=NEGRO_PANEL, highlightthickness=0
    )
    barra = ttk.Scrollbar(
        lista_contenedor, orient="vertical",
        command=lienzo.yview
    )
    lista = tk.Frame(lienzo, bg=NEGRO_PANEL)

    ventana_lista = lienzo.create_window(
        (0, 0), window=lista, anchor="nw"
    )

    lista.bind(
        "<Configure>",
        lambda e: lienzo.configure(
            scrollregion=lienzo.bbox("all")
        )
    )
    lienzo.bind(
        "<Configure>",
        lambda e: lienzo.itemconfigure(
            ventana_lista, width=e.width
        )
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
            width=30, anchor="w"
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
        ).pack(side="left", padx=10)

        filtro = filtro.lower()
        contador_mostrados = 0

        for indice, alumno in enumerate(ALUMNOS):
            if filtro and filtro not in alumno.lower():
                continue

            contador_mostrados += 1
            color = NEGRO_PANEL if contador_mostrados % 2 == 0 else "#161616"
            fila = tk.Frame(lista, bg=color)
            fila.pack(fill="x")

            tk.Label(
                fila, text=f"{indice + 1:02d}. {alumno}",
                bg=color, fg=TEXTO_BLANCO,
                font=("Segoe UI", 9),
                width=30, anchor="w"
            ).pack(side="left", padx=12, pady=6)

            estado = tk.StringVar(
                value=ESTADOS[grupo_asignado][alumno]
            )

            def cambiar_estado(alumno=alumno, estado=estado):
                ESTADOS[grupo_asignado][alumno] = estado.get()
                actualizar_resumen()

            for texto, valor in [
                ("Asistió", "Asistio"),
                ("Faltó", "Falto"),
                ("Retardo", "Retardo")
            ]:
                tk.Radiobutton(
                    fila, text=texto,
                    variable=estado, value=valor,
                    bg=color, fg=TEXTO_BLANCO,
                    selectcolor=VINO_PRIMARIO,
                    activebackground=color,
                    activeforeground=TEXTO_BLANCO,
                    font=("Segoe UI", 9),
                    command=cambiar_estado
                ).pack(side="left", padx=3)

            incidencia = tk.BooleanVar(
                value=INCIDENCIAS[grupo_asignado][alumno]
            )

            def cambiar_incidencia(
                alumno=alumno, incidencia=incidencia
            ):
                INCIDENCIAS[grupo_asignado][alumno] = incidencia.get()
                actualizar_resumen()

            tk.Checkbutton(
                fila, text="Sí",
                variable=incidencia,
                bg=color, fg=TEXTO_BLANCO,
                selectcolor=VINO_PRIMARIO,
                activebackground=color,
                activeforeground=TEXTO_BLANCO,
                command=cambiar_incidencia
            ).pack(side="left", padx=12)

        actualizar_resumen()

    busqueda_var.trace("w", lambda *args: cargar_lista(busqueda_var.get()))
    cargar_lista()

    acciones_asistencia = tk.Frame(contenido, bg=NEGRO_FONDO)
    acciones_asistencia.pack(anchor="e", padx=25, pady=8)

    boton(
        acciones_asistencia, "ANTERIOR",
        mostrar_menu_docente
    ).pack(side="left", padx=5)


def mostrar_justificante():
    limpiar_contenido()
    titulo("Generar justificante", "Completa los datos de la inasistencia.")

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

    grupo_inicial = usuario_activo["grupo"] if usuario_activo["grupo"] else "1° A"

    variables = {
        "Alumno": tk.StringVar(),
        "Grado y grupo": tk.StringVar(value=grupo_inicial),
        "Docente": tk.StringVar(value=usuario_activo["user"] if usuario_activo["rol"] == "Docente" else ""),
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

    entradas = {}
    fila = 0

    for campo_key, variable in variables.items():
        tk.Label(
            caja, text=campo_key + ":",
            bg=NEGRO_PANEL, fg=TEXTO_BLANCO,
            font=("Segoe UI", 10, "bold")
        ).grid(row=fila, column=0, sticky="w", pady=5, padx=5)

        if campo_key == "Grado y grupo":
            if usuario_activo["rol"] == "Docente":
                entrada = tk.Entry(
                    caja, textvariable=variable, state="readonly",
                    bg=NEGRO_FONDO, fg=TEXTO_BLANCO, relief="flat"
                )
            else:
                entrada = ttk.Combobox(
                    caja, textvariable=variable,
                    values=GRADOS, state="readonly"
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
        entradas[campo_key] = entrada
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
                if usuario_activo["rol"] != "Docente":
                    variable.set("1° A")
            elif campo_key == "Fecha de falta":
                variable.set(datetime.now().strftime("%d/%m/%Y"))
            elif campo_key == "Días de ausencia":
                variable.set("1")
            elif campo_key == "Motivo":
                variable.set("Enfermedad")
            elif campo_key == "Docente":
                if usuario_activo["rol"] != "Docente":
                    variable.set("")
            else:
                variable.set("")
        descripcion.delete("1.0", "end")

    def generar():
        if not variables["Alumno"].get().strip():
            messagebox.showwarning(
                "Falta información", "Escribe el nombre del alumno."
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
        acciones, "ANTERIOR",
        mostrar_menu_docente if usuario_activo["rol"] == "Docente" else mostrar_directivo
    ).pack(side="left", padx=5)


def mostrar_reportes():
    limpiar_contenido()
    titulo("Reportes y alertas", "Registra una incidencia y su acción propuesta.")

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
    tipo = tk.StringVar(value="Inasistencia")
    riesgo = tk.StringVar(value="Medio")
    apercibimiento = tk.BooleanVar(value=False)
    plan_apoyo = tk.BooleanVar(value=False)

    caja.columnconfigure(1, weight=1)

    def campo_form(texto, variable, fila, opciones=None, solo_lectura=False):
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
                values=opciones, state="readonly"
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

    campo_form("Alumno", alumno, 0)

    es_docente = (usuario_activo["rol"] == "Docente")
    campo_form(
        "Grado y grupo", grado, 1,
        GRADOS if not es_docente else None, solo_lectura=es_docente
    )

    campo_form("Docente", docente, 2, solo_lectura=es_docente)
    campo_form("Fecha", fecha, 3)
    campo_form(
        "Tipo de incidencia", tipo, 4,
        ["Inasistencia", "Retardo", "No entrega tareas", "Conducta", "Otro"]
    )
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
        if not alumno.get().strip():
            messagebox.showwarning(
                "Falta información", "Escribe el nombre del alumno."
            )
            return

        if not docente.get().strip():
            messagebox.showwarning(
                "Falta información", "Escribe el nombre del docente."
            )
            return

        reporte = {
            "Alumno": alumno.get().strip(),
            "Grado": grado.get(),
            "Docente": docente.get().strip(),
            "Fecha": fecha.get(),
            "Tipo": tipo.get(),
            "Riesgo": riesgo.get(),
            "Descripción": descripcion.get("1.0", "end").strip(),
            "Acción": accion.get("1.0", "end").strip(),
            "Apercibimiento": apercibimiento.get(),
            "Plan de recuperación": plan_apoyo.get()
        }

        REPORTES.append(reporte)

        messagebox.showinfo(
            "Reporte generado",
            f"Alumno: {reporte['Alumno']}\n"
            f"Grado: {reporte['Grado']}\n"
            f"Tipo: {reporte['Tipo']}\n"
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
        tipo.set("Inasistencia")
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


# --- INTERFAZ DE GESTIÓN PARA EL DIRECTOR (DOCENTES Y ALUMNOS) ---
def mostrar_gestion_directivo():
    limpiar_contenido()
    titulo(
        "Gestión de Personal y Alumnos",
        "Administra las contraseñas de acceso por grupo y el registro de alumnos."
    )

    notebook = ttk.Notebook(contenido)
    notebook.pack(fill="both", expand=True, padx=25, pady=10)

    tab_docentes = tk.Frame(notebook, bg=NEGRO_FONDO)
    notebook.add(tab_docentes, text="  Claves por Grupo  ")

    tab_alumnos = tk.Frame(notebook, bg=NEGRO_FONDO)
    notebook.add(tab_alumnos, text="  Alumnos  ")

    # --- SECCIÓN 1: GESTIÓN DE CLAVES POR GRUPO ---
    f_izq_doc = tk.Frame(
        tab_docentes, bg=NEGRO_PANEL, highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=15
    )
    f_izq_doc.pack(side="left", fill="y", padx=10, pady=10)

    tk.Label(
        f_izq_doc, text="Asignar / Cambiar Clave de Grupo",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=(0, 10))

    tk.Label(f_izq_doc, text="Grupo asignado:", bg=NEGRO_PANEL, fg=TEXTO_GRIS).pack(anchor="w")
    cmb_grupo_doc = ttk.Combobox(f_izq_doc, values=GRADOS, state="readonly", width=23)
    cmb_grupo_doc.pack(anchor="w", pady=4)
    if GRADOS:
        cmb_grupo_doc.set(GRADOS[0])

    tk.Label(f_izq_doc, text="Nueva contraseña segura:", bg=NEGRO_PANEL, fg=TEXTO_GRIS).pack(anchor="w")
    txt_pwd_doc = tk.Entry(
        f_izq_doc, font=("Segoe UI", 10), bg=NEGRO_FONDO,
        fg=TEXTO_BLANCO, insertbackground=TEXTO_BLANCO, relief="flat", width=25
    )
    txt_pwd_doc.pack(anchor="w", pady=4, ipady=3)

    def guardar_clave_grupo():
        grp = cmb_grupo_doc.get()
        pwd = txt_pwd_doc.get().strip()
        if not grp or not pwd:
            messagebox.showwarning("Campos vacíos", "Selecciona un grupo e introduce la contraseña.")
            return

        # Elimina contraseñas anteriores asignadas a ese grupo
        claves_a_borrar = [
            k for k, v in ACCESOS_POR_CONTRASENA.items()
            if v["rol"] == "Docente" and v["grupo"] == grp
        ]
        for k in claves_a_borrar:
            del ACCESOS_POR_CONTRASENA[k]

        ACCESOS_POR_CONTRASENA[pwd] = {"grupo": grp, "rol": "Docente"}
        messagebox.showinfo("Éxito", f"Clave actualizada para el grupo {grp}.")
        actualizar_lista_claves()
        txt_pwd_doc.delete(0, "end")

    boton(f_izq_doc, "GUARDAR CLAVE", guardar_clave_grupo, True).pack(anchor="w", pady=(15, 0))

    f_der_doc = tk.Frame(
        tab_docentes, bg=NEGRO_PANEL, highlightbackground=BORDE_COLOR,
        highlightthickness=1, padx=15, pady=15
    )
    f_der_doc.pack(side="right", fill="both", expand=True, padx=10, pady=10)

    tk.Label(
        f_der_doc, text="Claves Activas por Grupo / Rol",
        bg=NEGRO_PANEL, fg=TEXTO_BLANCO, font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=(0, 10))

    tree_docentes_frame = tk.Frame(f_der_doc, bg=NEGRO_PANEL)
    tree_docentes_frame.pack(fill="both", expand=True)

    columns_doc = ("Grupo", "Contraseña")
    tree_doc = ttk.Treeview(tree_docentes_frame, columns=columns_doc, show="headings", height=10)
    tree_doc.heading("Grupo", text="Grupo / Rol")
    tree_doc.heading("Contraseña", text="Contraseña")
    tree_doc.column("Grupo", width=150)
    tree_doc.column("Contraseña", width=220)

    scrollbar_doc = ttk.Scrollbar(tree_docentes_frame, orient="vertical", command=tree_doc.yview)
    tree_doc.configure(yscrollcommand=scrollbar_doc.set)
    tree_doc.pack(side="left", fill="both", expand=True)
    scrollbar_doc.pack(side="right", fill="y")

    def actualizar_lista_claves():
        for item in tree_doc.get_children():
            tree_doc.delete(item)
        for pwd, data in ACCESOS_POR_CONTRASENA.items():
            etiqueta = "Director" if data["rol"] == "Director" else data["grupo"]
            tree_doc.insert("", "end", values=(etiqueta, pwd))

    def eliminar_clave():
        seleccion = tree_doc.selection()
        if not seleccion:
            messagebox.showwarning("Seleccionar", "Selecciona una fila para eliminar.")
            return
        item_vals = tree_doc.item(seleccion[0], "values")
        etiqueta_sel, pwd_sel = item_vals[0], item_vals[1]
        if etiqueta_sel == "Director":
            messagebox.showwarning("Protegido", "No puedes eliminar la clave principal de dirección.")
            return
        if pwd_sel in ACCESOS_POR_CONTRASENA:
            del ACCESOS_POR_CONTRASENA[pwd_sel]
            messagebox.showinfo("Eliminado", f"Clave del grupo {etiqueta_sel} eliminada.")
            actualizar_lista_claves()

    boton(f_der_doc, "ELIMINAR CLAVE SELECCIONADA", eliminar_clave).pack(anchor="w", pady=10)
    actualizar_lista_claves()

    # --- SECCIÓN 2: GESTIÓN DE ALUMNOS ---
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
            if g == grupo_sel:
                ESTADOS[g][nombre] = "Asistio"
                INCIDENCIAS[g][nombre] = False

        messagebox.showinfo("Éxito", f"Alumno '{nombre}' registrado en el grupo {grupo_sel}.")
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

    # --- CENTRO DE NOTIFICACIONES Y ALERTAS DE INCIDENCIAS ---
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
                f"{etiqueta_riesgo} | Alumno: {rep['Alumno']} ({rep['Grado']}) - Tipo: {rep['Tipo']}\n"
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
        text=f"Alumnos matriculados: {len(ALUMNOS)}  |  Justificantes: {len(JUSTIFICANTES)}  |  Reportes/Alertas totales: {len(REPORTES)}",
        bg=NEGRO_PANEL, fg=TEXTO_GRIS,
        font=("Segoe UI", 9)
    ).pack(side="left", padx=5)

    botones = tk.Frame(panel_inferior, bg=NEGRO_PANEL)
    botones.pack(side="right")

    if usuario_activo["rol"] == "Director":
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

