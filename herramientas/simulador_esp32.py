"""Simulador del ESP32 en PC: implementa el mismo protocolo UDP que firmware/main.py.
Permite probar la app de MIT App Inventor o cliente_prueba.py sin hardware.
Uso: python simulador_esp32.py --phone 192.168.1.105
"""
import argparse, math, random, socket, time

ap = argparse.ArgumentParser()
ap.add_argument("--phone", default="127.0.0.1")
ap.add_argument("--phone-port", type=int, default=5005)
ap.add_argument("--port", type=int, default=5006)
ap.add_argument("--hz", type=float, default=5.0)
a = ap.parse_args()

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(("0.0.0.0", a.port)); s.setblocking(False)
dest = (a.phone, a.phone_port); salidas = [0]*4; seq = 0; t0 = time.time()
print(f"Simulador ESP32 en :{a.port} -> {dest} a {a.hz} Hz")
while True:
    try:
        data, addr = s.recvfrom(64); cmd = data.decode().strip().upper()
        dest = (addr[0], a.phone_port)
        if cmd.startswith("A") and ":" in cmd:
            n, v = map(int, cmd[1:].split(":")); salidas[n-1] = v
            s.sendto(f"ACK,A{n},{v}".encode(), addr)
        elif cmd.startswith("ALL:"):
            salidas = [int(cmd[-1])]*4; s.sendto(f"ACK,ALL,{cmd[-1]}".encode(), addr)
        elif cmd.startswith("PING:"):
            s.sendto(("PONG:" + cmd[5:]).encode(), addr)
    except (BlockingIOError, ValueError, IndexError):
        pass
    t = time.time() - t0
    temp = 23 + 1.5*math.sin(t/60) + random.choice([0, 0, 1])
    hum = int(58 + 4*math.sin(t/90))
    luz = round(max(0, min(100, 70 + 10*math.sin(t/20) + random.gauss(0, 1.5))), 1)
    msg = f"D,{seq},{temp:.1f},{hum},{luz},{''.join(map(str, salidas))},OK"
    s.sendto(msg.encode(), dest); seq += 1
    time.sleep(1/a.hz)
