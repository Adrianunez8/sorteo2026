import random
import sqlite3
from contextlib import contextmanager
from pathlib import Path

import streamlit as st

# ---------------- Configuración ----------------
PARTICIPANTES = [
    "Ivonne", "Manuel", "Javi", "Theo", "Celena",
    "Ariana", "Adrian", "Fabricio", "Gustavo", "Isacc",
]
ADMIN_PASSWORD = "admin123"
# Las personas de un mismo grupo no se regalan entre sí
GRUPOS_EXCLUIDOS = [{"Ivonne", "Manuel", "Javi", "Theo"}]

st.set_page_config(page_title="Amigo Secreto", page_icon="🎄")


# ---------------- Base de datos (SQLite) ----------------
DB = Path(__file__).with_name("sorteo.db")


@contextmanager
def conexion():
    con = sqlite3.connect(DB, timeout=10)
    try:
        with con:  # transacción: o se guarda todo o no cambia nada
            con.execute(
                "CREATE TABLE IF NOT EXISTS sorteo ("
                "participante TEXT PRIMARY KEY, amigo TEXT NOT NULL UNIQUE)"
            )
            yield con
    finally:
        con.close()


def leer_sorteo():
    with conexion() as con:
        return dict(con.execute("SELECT participante, amigo FROM sorteo"))


def guardar_sorteo(asignaciones):
    with conexion() as con:
        con.execute("DELETE FROM sorteo")
        con.executemany("INSERT INTO sorteo VALUES (?, ?)", asignaciones.items())


# ---------------- Sorteo ----------------
def es_valido(da, recibe):
    if da == recibe:
        return False
    return not any(da in g and recibe in g for g in GRUPOS_EXCLUIDOS)


def hacer_sorteo():
    azar = random.SystemRandom()
    for _ in range(10_000):
        receptores = PARTICIPANTES[:]
        azar.shuffle(receptores)
        if all(es_valido(d, r) for d, r in zip(PARTICIPANTES, receptores)):
            return dict(zip(PARTICIPANTES, receptores))
    raise RuntimeError("No se pudo sortear. Revisa las restricciones.")


# ---------------- Interfaz ----------------
st.title("🎄 Amigo Secreto de Navidad 🎁")

sorteo = leer_sorteo()
tab_participante, tab_admin = st.tabs(["🎅 Mi amigo secreto", "🔐 Administrador"])

with tab_participante:
    if not sorteo:
        st.info("El sorteo todavía no se ha realizado. ¡Vuelve pronto!")
    else:
        escrito = st.text_input("Escribe tu nombre", placeholder="Tu nombre...").strip()
        # Acepta mayúsculas o minúsculas
        nombre = next(
            (p for p in PARTICIPANTES if p.casefold() == escrito.casefold()), None
        )
        if escrito and not nombre:
            st.error("Ese nombre no está en la lista. Revisa cómo lo escribiste.")
        if nombre:
            with st.container(border=True):
                st.markdown("### 👇 Activar Boton")
                if st.toggle("Mostrar mi amigo secreto", key=f"ver_{nombre}"):
                    if nombre in sorteo:
                        st.success(f"🎁 {nombre}, tu amigo secreto es: **{sorteo[nombre]}**")
                        st.caption("Apaga el interruptor antes de pasar el dispositivo.")
                    else:
                        st.error("No estás en el sorteo actual. Avisa al administrador.")

with tab_admin:
    clave = st.text_input("Contraseña de administrador", type="password")
    if clave == ADMIN_PASSWORD:
        if "aviso" in st.session_state:
            st.success(st.session_state.pop("aviso"))

        if sorteo:
            st.info(f"Ya existe un sorteo guardado ({len(sorteo)} participantes).")
            confirmado = st.text_input("Para repetirlo escribe REPETIR") == "REPETIR"
            etiqueta = "Repetir sorteo"
        else:
            confirmado = True
            etiqueta = "Realizar sorteo"

        if st.button(etiqueta, type="primary", disabled=not confirmado):
            guardar_sorteo(hacer_sorteo())
            st.session_state["aviso"] = "✅ Sorteo realizado y guardado."
            st.rerun()

        if sorteo:
            st.download_button(
                "💾 Descargar respaldo (sorteo.db)",
                data=DB.read_bytes(),
                file_name="sorteo.db",
            )
            st.warning(
                "Sube este archivo a tu repositorio de GitHub, junto a app.py. "
                "Si no, el sorteo puede perderse cuando la app se reinicie."
            )
    elif clave:
        st.error("Contraseña incorrecta.")