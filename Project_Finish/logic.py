import threading
import time
import random

# =========================================================
# EJERCICIO 1: EL DILEMA DE LA TAQUILLA (Exclusión Mutua)
# =========================================================
class Taquilla:
    def __init__(self):
        # Según algoritmo: Inicializar contador en 0 y definir Mutex 
        self.boletos_vendidos = 0 
        self.mutex = threading.Lock()

    def vender(self, m_ventas, id_hilo, logs):
        for _ in range(m_ventas):
            # Protocolo: Intentar adquirir -> Sección Crítica 
            self.mutex.acquire()
            self.boletos_vendidos += 1
            self.mutex.release()
        logs.append(f"Vendedor {id_hilo} finalizó {m_ventas} ventas.")

# =========================================================
# EJERCICIO 2: EL GIMNASIO (Semáforos de Conteo Manual)
# =========================================================
class MiSemaforo:
    def __init__(self, valor):
        # Variables 
        self.contador = valor
        self.cerrojo = threading.Lock()
        self.cola_espera = threading.Condition(self.cerrojo)

    def Esperar(self):
        # Algoritmo: BLOQUEAR 
        with self.cerrojo:
            while self.contador == 0:
                self.cola_espera.wait()
            self.contador -= 1 # Decrementa y pasa 

    def Senial(self):
        # Algoritmo: BLOQUEAR -> contador + 1 -> NOTIFICAR 
        with self.cerrojo:
            self.contador += 1
            self.cola_espera.notify()

class Gimnasio:
    def __init__(self, maquinas):
        self.semaforo = MiSemaforo(maquinas)
        self.en_use_count = 0 # Para métricas visuales
        self.max_alcanzado = 0
        self.lock_metricas = threading.Lock()

    def simular_atleta(self, atleta_id, logs):
        logs.append(f"Atleta {atleta_id} en fila...")
        self.semaforo.Esperar() # Protocolo de entrada [cite: 132]
        
        with self.lock_metricas:
            self.en_use_count += 1
            if self.en_use_count > self.max_alcanzado: 
                self.max_alcanzado = self.en_use_count
        
        logs.append(f"Atleta {atleta_id} ENTRENANDO...")
        time.sleep(random.uniform(1, 2)) # Sección crítica (uso de máquina) 
        
        with self.lock_metricas:
            self.en_use_count -= 1
        
        logs.append(f"Atleta {atleta_id} LIBERÓ máquina.")
        self.semaforo.Senial() # Protocolo de salida 

# =========================================================
# EJERCICIO 3: LA PANADERÍA (Productor-Consumidor)
# =========================================================
class Panaderia:
    def __init__(self, capacidad):
        # Variables según algoritmo de la guía
        self.espacios_vacios = threading.Semaphore(capacidad)
        self.panes_listos = threading.Semaphore(0)
        self.mutex_vitrina = threading.Lock()
        self.vitrina = [] # Simula el ARRAY[10] 

    def panadero(self, cant, logs):
        for i in range(cant):
            time.sleep(random.uniform(0.1, 0.3))
            # Lógica Panadero: ESPERAR(vacíos) -> BLOQUEAR(mutex) 
            self.espacios_vacios.acquire()
            with self.mutex_vitrina:
                self.vitrina.append(f"Pan_{i}") # Insertar 
                logs.append(f"Panadero puso pan en vitrina.")
            self.panes_listos.release() # SEÑAL(panes_listos) 

    def cliente(self, id_c, cant, logs):
        for _ in range(cant):
            time.sleep(random.uniform(0.2, 0.5))
            # Lógica Cliente: ESPERAR(listos) -> BLOQUEAR(mutex) 
            self.panes_listos.acquire()
            with self.mutex_vitrina:
                if self.vitrina:
                    self.vitrina.pop(0) # Sacar [cite: 181]
                    logs.append(f"Cliente {id_c} compró un pan.")
            self.espacios_vacios.release() # SEÑAL(espacios_vacios) 

# =========================================================
# EJERCICIO 4: EL TABLÓN DE NOTAS (Lectores-Escritores)
# =========================================================
class Tablon:
    def __init__(self):
        # Variables exactas del algoritmo 
        self.cant_lectores = 0
        self.mutex_lectores = threading.Lock()
        self.sem_escritor = threading.Semaphore(1)

    def lector(self, id_l, logs):
        # --- SECCIÓN DE ENTRADA 
        self.mutex_lectores.acquire()
        self.cant_lectores += 1
        if self.cant_lectores == 1:
            self.sem_escritor.acquire() # Primer lector cierra la puerta 
        self.mutex_lectores.release()

        logs.append(f"Estudiante {id_l} LEYENDO tablón...")
        time.sleep(1) # Leer_Tablon()

        # --- SECCIÓN DE SALIDA 
        self.mutex_lectores.acquire()
        self.cant_lectores -= 1
        if self.cant_lectores == 0:
            self.sem_escritor.release() # Último lector abre la puerta 
        self.mutex_lectores.release()
        logs.append(f"Estudiante {id_l} se retiró.")

    def escritor(self, id_e, logs):
        # Escritor pide llave exclusiva 
        self.sem_escritor.acquire()
        logs.append(f"Profesor {id_e} ESCRIBIENDO notas...")
        time.sleep(2) # Escribir_Tablon() 
        self.sem_escritor.release() # 
        logs.append(f"Profesor {id_e} terminó de escribir.")

# =========================================================
# EJERCICIO 5: PUNTO DE ENCUENTRO (Barreras)
# =========================================================
class PuntoEncuentro:
    def __init__(self, n):
        # Variables 
        self.contador = 0
        self.N_TOTAL = n
        self.mtx_barrera = threading.Lock()
        self.var_cond_barrera = threading.Condition(self.mtx_barrera)

    def llegar(self, id_h, logs):
        # Algoritmo LlegarABarrera 
        with self.mtx_barrera: # Paso 1: Poner candado 
            self.contador += 1
            if self.contador == self.N_TOTAL:
                # Paso 2: El último hilo despierta a todos 
                logs.append(f"Hilo {id_h} es el último. ¡LIBERANDO BARRERA!")
                self.var_cond_barrera.notify_all()
            else:
                # Paso 3: Los demás se duermen [cite: 271, 272]
                logs.append(f"Hilo {id_h} esperando en la barrera...")
                while self.contador < self.N_TOTAL:
                    self.var_cond_barrera.wait() # Suelta mutex y espera
        
        logs.append(f"Hilo {id_h} cruzó la barrera e inició Fase 2.")