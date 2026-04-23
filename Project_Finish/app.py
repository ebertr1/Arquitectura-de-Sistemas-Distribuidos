import streamlit as st
import threading
import time
import random
from logic import Taquilla, Gimnasio, Panaderia, Tablon, PuntoEncuentro

# CONFIGURACIÓN GENERAL
st.set_page_config(page_title="Simulación Concurrente", layout="wide")

st.title("Simulación de Problemas Clásicos de Concurrencia")
st.caption("Práctica de Sistemas Distribuidos - UNL")

# SIDEBAR
st.sidebar.header("Configuración")
choice = st.sidebar.radio(
    "Seleccione un ejercicio",
    ["Mutex", "Semáforos", "Productor-Consumidor", "Lectores-Escritores", "Barrera"]
)

st.divider()

# MONITORIZADOR
def monitorizar(hilos, logs, objeto=None, metricas=None):
    log_box = st.empty()

    while any(h.is_alive() for h in hilos):
        if objeto and metricas:
            metricas[0].metric("Uso actual", getattr(objeto, 'en_uso', 0))
            metricas[1].metric("Máximo alcanzado", getattr(objeto, 'max_alcanzado', 0))

        log_box.code("\n".join(logs), language="bash")
        time.sleep(0.3)

    log_box.code("\n".join(logs), language="bash")
    st.success("Simulación finalizada correctamente")

# =========================
# 1. MUTEX
# =========================
if choice == "Mutex":
    st.subheader("Venta de boletos (Exclusión Mutua)")

    col1, col2 = st.columns(2)
    h_c = col1.number_input("Número de hilos", 2, 10, 5)
    v_c = col2.number_input("Ventas por hilo", 1000, 100000, 10000)

    if st.button("Iniciar simulación"):
        obj = Taquilla()
        logs = []

        hilos = [
            threading.Thread(target=obj.vender, args=(v_c, i, logs))
            for i in range(1, h_c + 1)
        ]

        for t in hilos:
            t.start()

        monitorizar(hilos, logs)

        esperado = h_c * v_c
        st.info(f"Total esperado: {esperado}")
        st.info(f"Total obtenido: {obj.boletos_vendidos}")

# =========================
# 2. SEMÁFOROS
# =========================
elif choice == "Semáforos":
    st.subheader("Control de acceso a recursos (Gimnasio)")

    col1, col2 = st.columns(2)
    maq = col1.number_input("Máquinas disponibles", 1, 5, 3)
    atl = col2.number_input("Atletas", 1, 30, 8)

    if st.button("Iniciar simulación"):
        g = Gimnasio(maq)
        logs = []

        m1, m2 = st.columns(2)
        met1, met2 = m1.empty(), m2.empty()

        hilos = [
            threading.Thread(target=g.simular_atleta, args=(i, logs))
            for i in range(1, atl + 1)
        ]

        for t in hilos:
            t.start()

        monitorizar(hilos, logs, g, [met1, met2])

# =========================
# 3. PRODUCTOR-CONSUMIDOR
# =========================
elif choice == "Productor-Consumidor":
    st.subheader("Gestión de buffer (Panadería)")

    col1, col2 = st.columns(2)
    cap = col1.number_input("Capacidad del buffer", 1, 15, 10)
    cant = col2.number_input("Cantidad de panes", 10, 50, 20)

    if st.button("Iniciar simulación"):
        p = Panaderia(cap)
        logs = []

        hilos = [
            threading.Thread(target=p.panadero, args=(cant, logs)),
            threading.Thread(target=p.cliente, args=(1, cant // 2, logs)),
            threading.Thread(target=p.cliente, args=(2, cant - (cant // 2), logs))
        ]

        for t in hilos:
            t.start()

        monitorizar(hilos, logs)

# =========================
# 4. LECTORES-ESCRITORES
# =========================
elif choice == "Lectores-Escritores":
    st.subheader("Acceso concurrente al recurso (Tablón)")

    col1, col2 = st.columns(2)
    l_n = col1.number_input("Lectores", 1, 15, 5)
    e_n = col2.number_input("Escritores", 1, 5, 1)

    if st.button("Iniciar simulación"):
        tab = Tablon()
        logs = []

        h_l = [threading.Thread(target=tab.lector, args=(i, logs)) for i in range(1, l_n + 1)]
        h_e = [threading.Thread(target=tab.escritor, args=(i, logs)) for i in range(1, e_n + 1)]

        hilos = h_l + h_e
        random.shuffle(hilos)

        for t in hilos:
            t.start()

        monitorizar(hilos, logs)

# =========================
# 5. BARRERA
# =========================
elif choice == "Barrera":
    st.subheader("Sincronización por fases")

    n_b = st.number_input("Número de hilos", 2, 15, 5)

    if st.button("Iniciar simulación"):
        bar = PuntoEncuentro(n_b)
        logs = []

        def flujo(id_h):
            time.sleep(random.uniform(1, 3))
            bar.llegar(id_h, logs)

        hilos = [
            threading.Thread(target=flujo, args=(i,))
            for i in range(1, n_b + 1)
        ]

        for t in hilos:
            t.start()

        monitorizar(hilos, logs)