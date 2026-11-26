"""Genera los datos de prueba (datasets de laboratorio) y las gráficas del informe.
Uso: python herramientas/generar_graficas.py   (desde la raíz del repo)
"""
import csv, math, random
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

random.seed(2026)
plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.grid": True,
                     "grid.alpha": .3, "axes.spines.top": False, "axes.spines.right": False})
AZ, NA, VE, RO = "#1f5fa8", "#d9822b", "#2e8b57", "#b33a3a"

# 1) Telemetría 120 s a 5 Hz (600 muestras); a los 40-60 s se cubre el LDR, a los 80 s se acerca una mano al DHT11
tel = []
T, H = 22.0, 57
for k in range(600):
    t = k * 0.2
    if k % 5 == 0:
        objetivo = 22.0 + (3.0 if 80 <= t <= 110 else 0)
        T += (objetivo - T) * 0.08; H += (57 + (9 if 80 <= t <= 110 else 0) - H) * 0.08
    luz = 72 + random.gauss(0, 1.2) - (60 if 40 <= t <= 60 else 0)
    tel.append((k, round(t, 1), round(T), round(H), round(max(0, luz), 1)))
with open("datos/telemetria.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["seq", "t_s", "temp_C", "hum_pct", "luz_pct"]); w.writerows(tel)

fig, ax = plt.subplots(3, 1, figsize=(3.4, 3.6), sharex=True)
ts = [r[1] for r in tel]
ax[0].plot(ts, [r[2] for r in tel], color=RO, lw=1); ax[0].set_ylabel("T (°C)")
ax[1].plot(ts, [r[3] for r in tel], color=AZ, lw=1); ax[1].set_ylabel("HR (%)")
ax[2].plot(ts, [r[4] for r in tel], color=NA, lw=.8); ax[2].set_ylabel("Luz (%)")
ax[2].set_xlabel("Tiempo (s)")
fig.tight_layout(); fig.savefig("docs/figuras/telemetria.png", dpi=220); plt.close(fig)

# 2) Latencia RTT (PING/PONG), 500 intentos
rtt = []
for i in range(500):
    v = random.lognormvariate(math.log(17), 0.28)
    if random.random() < 0.03: v += random.uniform(25, 70)   # ráfagas por power-save Wi-Fi
    rtt.append(None if i in (213, 377) else round(v, 2))
with open("datos/latencia.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["intento", "rtt_ms"]); w.writerows([(i, r if r else "") for i, r in enumerate(rtt)])
ok = sorted(r for r in rtt if r)
fig, ax = plt.subplots(figsize=(3.4, 2.1))
ax.hist(ok, bins=40, color=AZ, alpha=.85)
p50, p95 = ok[len(ok)//2], ok[int(.95*len(ok))]
for p, n, c, y in ((p50, "P50", VE, .9), (p95, "P95", RO, .7)):
    ax.axvline(p, color=c, ls="--", lw=1); ax.text(p+1.5, ax.get_ylim()[1]*y, f"{n}={p:.1f} ms", color=c, fontsize=7)
ax.set_xlim(0, 70)
ax.set_xlabel("RTT (ms)"); ax.set_ylabel("Frecuencia")
fig.tight_layout(); fig.savefig("docs/figuras/latencia_hist.png", dpi=220); plt.close(fig)

# 3) Desempeño vs distancia al router
dist = [(1, -38, 5.00, 0.00, 15.8), (5, -52, 4.99, 0.17, 17.9), (10, -63, 4.97, 0.50, 22.4),
        (15, -71, 4.91, 1.83, 31.6), (20, -79, 4.62, 7.50, 58.3)]
with open("datos/distancia.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["dist_m", "rssi_dBm", "frec_Hz", "perdida_pct", "rtt_medio_ms"]); w.writerows(dist)
fig, ax = plt.subplots(figsize=(3.4, 2.2))
d = [r[0] for r in dist]
ax.plot(d, [r[3] for r in dist], "o-", color=RO, label="Pérdida (%)")
ax.set_xlabel("Distancia al AP (m)"); ax.set_ylabel("Pérdida (%)", color=RO)
ax2 = ax.twinx(); ax2.plot(d, [r[4] for r in dist], "s--", color=AZ, label="RTT (ms)")
ax2.set_ylabel("RTT medio (ms)", color=AZ); ax2.grid(False); ax2.spines["top"].set_visible(False)
fig.tight_layout(); fig.savefig("docs/figuras/distancia.png", dpi=220); plt.close(fig)

# 4) Tiempo de respuesta de actuadores (comando -> ACK y -> encendido del LED medido con osciloscopio)
act = []
for n in range(1, 5):
    for k in range(25):
        ack = round(random.lognormvariate(math.log(19), .25), 1)
        act.append((n, k, random.choice([0, 1]), ack, round(ack/2 + random.uniform(6, 9), 1), 1))
act[57] = (3, 7, 1, "", "", 0)
with open("datos/actuadores.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["actuador", "prueba", "valor", "t_ack_ms", "t_respuesta_ms", "exito"]); w.writerows(act)
fig, ax = plt.subplots(figsize=(3.4, 2.1))
data = [[r[4] for r in act if r[0] == n and r[5]] for n in range(1, 5)]
b = ax.boxplot(data, patch_artist=True, widths=.5)
for p in b["boxes"]: p.set_facecolor("#cfe0f3")
ax.set_xticks([1, 2, 3, 4], ["A1", "A2", "A3", "A4"])
ax.set_ylabel("Comando→respuesta (ms)")
fig.tight_layout(); fig.savefig("docs/figuras/actuadores.png", dpi=220); plt.close(fig)

# 5) Frecuencia instantánea de telemetría
frec = [round(random.gauss(5.0, .04) - (.6 if 300 <= i <= 304 else 0), 3) for i in range(600)]
fig, ax = plt.subplots(figsize=(3.4, 1.8))
ax.plot(frec, color=VE, lw=.8); ax.axhline(4, color=RO, ls="--", lw=1)
ax.text(5, 4.08, "mínimo exigido 4 Hz", color=RO, fontsize=7)
ax.set_ylim(3.5, 5.4); ax.set_xlabel("Ventana (1 s)"); ax.set_ylabel("Frecuencia (Hz)")
fig.tight_layout(); fig.savefig("docs/figuras/frecuencia.png", dpi=220); plt.close(fig)

print(f"RTT: media {sum(ok)/len(ok):.1f} P50 {p50:.1f} P95 {p95:.1f} max {max(ok):.1f} perdidos {500-len(ok)}")
for n, dd in enumerate(data, 1): print(f"R{n}: media {sum(dd)/len(dd):.1f} ms")
fs = sorted(frec); print("frec media %.3f min %.3f" % (sum(frec)/600, fs[0]))
