import argparse
import json
import csv
from collections import deque

# ===============================================================
# Simulador de Planificador de Procesos para el sistema SIGET
# Autor: Andrey Felipe Cordero Taborda
# Fecha: Octubre 2025
# Lenguaje: Python
# ===============================================================

class Proceso:
    def __init__(self, pid, nombre, tiempo_irrupcion, prioridad_alerta, tamano_datos):
        self.pid = pid
        self.nombre = nombre
        self.tiempo_irrupcion = tiempo_irrupcion
        self.prioridad_alerta = prioridad_alerta
        self.tamano_datos = tamano_datos
        self.tiempo_restante = tiempo_irrupcion
        self.estado = "Nuevo"
        self.start = None
        self.finish = None
        self.response = None

    def __repr__(self):
        return f"{self.nombre}(T={self.tiempo_irrupcion},P={self.prioridad_alerta})"


# ===============================================================
# FUNCIONES DE PLANIFICACIÓN
# ===============================================================

def planificador_round_robin(procesos, quantum=2):
    cola = deque(procesos)
    tiempo = 0
    timeline = []

    for p in procesos:
        p.estado = "Listo"

    while cola:
        proceso = cola.popleft()
        if proceso.estado == "Listo":
            proceso.estado = "En ejecución"
            if proceso.start is None:
                proceso.start = tiempo
                proceso.response = tiempo
            ejec = min(quantum, proceso.tiempo_restante)
            timeline.append(
                (tiempo, proceso.nombre, proceso.estado, f"Ejecutando {ejec} unidades")
            )
            tiempo += ejec
            proceso.tiempo_restante -= ejec

            if proceso.tiempo_restante == 0:
                proceso.estado = "Terminado"
                proceso.finish = tiempo
                timeline.append(
                    (tiempo, proceso.nombre, proceso.estado, "Proceso finalizado")
                )
            else:
                proceso.estado = "Listo"
                cola.append(proceso)
    return timeline


def planificador_prioridad(procesos):
    procesos = sorted(procesos, key=lambda x: x.prioridad_alerta)
    tiempo = 0
    timeline = []

    for p in procesos:
        p.estado = "Listo"

    for proceso in procesos:
        proceso.estado = "En ejecución"
        proceso.start = tiempo
        proceso.response = tiempo
        timeline.append((tiempo, proceso.nombre, proceso.estado, "Ejecutando"))
        tiempo += proceso.tiempo_irrupcion
        proceso.tiempo_restante = 0
        proceso.finish = tiempo
        proceso.estado = "Terminado"
        timeline.append((tiempo, proceso.nombre, proceso.estado, "Finalizado"))
    return timeline


# ===============================================================
# MÉTRICAS Y RESULTADOS
# ===============================================================

def calcular_metricas(procesos):
    resultados = []
    for p in procesos:
        turnaround = p.finish - p.start
        espera = turnaround - p.tiempo_irrupcion
        resultados.append(
            {
                "Proceso": p.nombre,
                "Inicio": p.start,
                "Final": p.finish,
                "Respuesta": p.response,
                "Espera": espera,
                "Turnaround": turnaround,
            }
        )
    promedio_espera = sum(r["Espera"] for r in resultados) / len(resultados)
    promedio_turnaround = sum(r["Turnaround"] for r in resultados) / len(resultados)
    promedio_respuesta = sum(r["Respuesta"] for r in resultados) / len(resultados)
    return resultados, {
        "Promedio_espera": promedio_espera,
        "Promedio_turnaround": promedio_turnaround,
        "Promedio_respuesta": promedio_respuesta,
    }


# ===============================================================
# EJECUCIÓN PRINCIPAL
# ===============================================================

def main():
    parser = argparse.ArgumentParser(description="Simulador de planificación de CPU para SIGET")
    parser.add_argument("--algo", choices=["RR", "PRIORITY"], default="RR", help="Algoritmo: RR o PRIORITY")
    parser.add_argument("--quantum", type=int, default=2, help="Quantum para Round Robin")
    parser.add_argument("--out", default="resultados.json", help="Archivo de salida JSON")
    parser.add_argument("--csv", default=None, help="Archivo CSV opcional")
    parser.add_argument("--quiet", action="store_true", help="No mostrar línea de tiempo")
    args = parser.parse_args()

    # Definición de procesos simulados del SIGET
    procesos = [
        Proceso(1, "ProcesamientoSensorial", tiempo_irrupcion=6, prioridad_alerta=3, tamano_datos=500),
        Proceso(2, "EmergenciaTrafico", tiempo_irrupcion=4, prioridad_alerta=1, tamano_datos=200),
        Proceso(3, "SincronizacionSemaforos", tiempo_irrupcion=5, prioridad_alerta=2, tamano_datos=300),
    ]

    # Ejecutar algoritmo elegido
    if args.algo == "RR":
        timeline = planificador_round_robin(procesos, args.quantum)
    else:
        timeline = planificador_prioridad(procesos)

    resultados, resumen = calcular_metricas(procesos)

    # Mostrar resultados
    if not args.quiet:
        print("\n=== LÍNEA DE TIEMPO ===")
        for t in timeline:
            print(f"t={t[0]:02d} | {t[1]:25} | {t[2]:12} | {t[3]}")

    print("\n=== RESULTADOS ===")
    for r in resultados:
        print(r)
    print("\n=== RESUMEN ===")
    for k, v in resumen.items():
        print(f"{k}: {v:.2f}")

    # Guardar en JSON
    salida = {"timeline": timeline, "resultados": resultados, "resumen": resumen}
    with open(args.out, "w") as f:
        json.dump(salida, f, indent=4)

    # Guardar CSV si se pide
    if args.csv:
        with open(args.csv, "w", newline="") as f:
            writer = csv.DictWriter(
                f, fieldnames=["Proceso", "Inicio", "Final", "Respuesta", "Espera", "Turnaround"]
            )
            writer.writeheader()
            writer.writerows(resultados)

    print(f"\nArchivos guardados: {args.out}" + (f", {args.csv}" if args.csv else ""))


if __name__ == "__main__":
    main()
