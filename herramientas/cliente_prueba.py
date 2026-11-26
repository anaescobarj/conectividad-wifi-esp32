"""Cliente de pruebas (emula la app móvil): mide frecuencia de telemetría,
pérdida de paquetes (por número de secuencia) y latencia ida-vuelta (PING/PONG).
Uso: python cliente_prueba.py --esp 192.168.1.120 --n 200 --csv ../datos/latencia.csv
"""
import argparse, csv, socket, time

ap = argparse.ArgumentParser()
ap.add_argument("--esp", default="127.0.0.1")
ap.add_argument("--esp-port", type=int, default=5006)
ap.add_argument("--port", type=int, default=5005)
ap.add_argument("--n", type=int, default=100)
ap.add_argument("--csv", default="latencia.csv")
a = ap.parse_args()

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(("0.0.0.0", a.port)); s.settimeout(1.0)
esp = (a.esp, a.esp_port)
filas, seqs, tiempos = [], [], []
for i in range(a.n):
    t_env = time.perf_counter()
    s.sendto(f"PING:{i}".encode(), esp)
    rtt = None
    fin = t_env + 1.0
    while time.perf_counter() < fin:
        try:
            data = s.recv(128).decode()
        except socket.timeout:
            break
        if data.startswith("D,"):
            seqs.append(int(data.split(",")[1])); tiempos.append(time.perf_counter())
        elif data == f"PONG:{i}":
            rtt = (time.perf_counter() - t_env) * 1000; break
    filas.append((i, round(rtt, 2) if rtt else ""))
    time.sleep(0.1)

with open(a.csv, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["intento", "rtt_ms"]); w.writerows(filas)
ok = [r for _, r in filas if r != ""]
if ok:
    print(f"RTT medio {sum(ok)/len(ok):.1f} ms, max {max(ok):.1f} ms, perdidos {a.n-len(ok)}/{a.n}")
if len(seqs) > 1:
    esperados = seqs[-1] - seqs[0] + 1
    print(f"Telemetría: {len(seqs)} recibidos / {esperados} enviados "
          f"({100*(1-len(seqs)/esperados):.2f}% pérdida), "
          f"frecuencia {(len(tiempos)-1)/(tiempos[-1]-tiempos[0]):.2f} Hz")
