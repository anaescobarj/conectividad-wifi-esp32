# main.py - Servidor UDP en ESP32 (MicroPython)
# Lee DHT11 (T, H) y LDR (luz %), envía telemetría a >=4 Hz al teléfono
# y recibe comandos para 4 actuadores ON/OFF (LEDs).
#
# Telemetría (ESP32 -> App), CSV:
#   D,<seq>,<temp_C>,<hum_%>,<luz_%>,<a1><a2><a3><a4>,<estado>
#   ej: D,152,23.0,58,71.4,1010,OK
# Comandos (App -> ESP32):
#   A<n>:<0|1>   -> fija actuador n (1..4)    ej: A2:1
#   ALL:<0|1>    -> todos los actuadores
#   PING:<t>     -> responde PONG:<t> (medición de latencia)
#   STATUS       -> responde estado inmediato
# Respuestas: ACK,A2,1  |  ERR,<motivo>
import socket, time, machine, dht, network
from machine import Pin, ADC
import config

# ---------- Hardware ----------
sensor = dht.DHT11(Pin(config.PIN_DHT))
ldr = ADC(Pin(config.PIN_LDR))
ldr.atten(ADC.ATTN_11DB)       # rango 0-3.3 V
ldr.width(ADC.WIDTH_12BIT)     # 0-4095
salidas = [Pin(p, Pin.OUT) for p in config.PINES_LED]
estado_salidas = [0, 0, 0, 0]

def aplicar_salida(i, v):
    estado_salidas[i] = 1 if v else 0
    salidas[i].value(estado_salidas[i])

for i in range(4):
    aplicar_salida(i, 0)

# ---------- Lectura de sensores ----------
ult_t, ult_h = 0.0, 0
ult_dht_ms = 0

def leer_luz():
    # promedio de 8 muestras para reducir ruido del ADC
    s = 0
    for _ in range(8):
        s += ldr.read()
    return round((s / 8) * 100 / 4095, 1)

def leer_dht():
    # El DHT11 solo admite 1 lectura/s: se reutiliza el último valor válido
    global ult_t, ult_h, ult_dht_ms
    ahora = time.ticks_ms()
    if time.ticks_diff(ahora, ult_dht_ms) >= 1000:
        ult_dht_ms = ahora
        try:
            sensor.measure()
            ult_t, ult_h = float(sensor.temperature()), int(sensor.humidity())
            return "OK"
        except OSError:
            return "ERR_DHT"
    return "OK"

# ---------- Red ----------
wlan = network.WLAN(network.STA_IF)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", config.LOCAL_PORT))
sock.setblocking(False)
destino = (config.PHONE_IP, config.PHONE_PORT)
print("[UDP] Escuchando en puerto", config.LOCAL_PORT, "-> telemetría a", destino)

def responder(msg, addr):
    try:
        sock.sendto(msg.encode(), addr)
    except OSError as e:
        print("[UDP] ERROR envío:", e)

def procesar(cmd, addr):
    global destino
    cmd = cmd.strip().upper()
    # La app que envía comandos pasa a ser el destino de la telemetría
    destino = (addr[0], config.PHONE_PORT)
    if cmd.startswith("A") and ":" in cmd:
        try:
            n, v = cmd[1:].split(":")
            n, v = int(n), int(v)
            if 1 <= n <= 4 and v in (0, 1):
                aplicar_salida(n - 1, v)
                responder("ACK,A%d,%d" % (n, v), addr)
                return
        except ValueError:
            pass
        responder("ERR,COMANDO_INVALIDO", addr)
    elif cmd.startswith("ALL:"):
        v = 1 if cmd.endswith("1") else 0
        for i in range(4):
            aplicar_salida(i, v)
        responder("ACK,ALL,%d" % v, addr)
    elif cmd.startswith("PING:"):
        responder("PONG:" + cmd[5:], addr)
    elif cmd == "STATUS":
        enviar_telemetria(addr)
    else:
        responder("ERR,DESCONOCIDO", addr)

seq = 0
def enviar_telemetria(addr=None):
    global seq
    est = leer_dht()
    if not wlan.isconnected():
        est = "ERR_WIFI"
    luz = leer_luz()
    r = "".join(str(x) for x in estado_salidas)
    msg = "D,%d,%.1f,%d,%.1f,%s,%s" % (seq, ult_t, ult_h, luz, r, est)
    seq += 1
    try:
        sock.sendto(msg.encode(), addr or destino)
    except OSError:
        print("[UDP] Fallo de transmisión seq", seq)

# ---------- Bucle principal ----------
led = Pin(2, Pin.OUT)
t_prev = time.ticks_ms()
while True:
    # 1) Atender comandos pendientes
    try:
        data, addr = sock.recvfrom(64)
        procesar(data.decode(), addr)
    except OSError:
        pass
    # 2) Telemetría periódica (5 Hz)
    if time.ticks_diff(time.ticks_ms(), t_prev) >= config.PERIODO_MS:
        t_prev = time.ticks_ms()
        enviar_telemetria()
        led.value(not led.value())
    # 3) Reconexión Wi-Fi
    if not wlan.isconnected():
        print("[WIFI] Desconectado, reintentando...")
        for i in range(4):
            aplicar_salida(i, 0)   # estado seguro
        wlan.connect(config.WIFI_SSID, config.WIFI_PASS)
        time.sleep_ms(2000)
    time.sleep_ms(5)
