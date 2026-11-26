# boot.py - conexión Wi-Fi al arrancar
import network, time
import config

def conectar_wifi(timeout_s=15):
    sta = network.WLAN(network.STA_IF)
    sta.active(True)
    if not sta.isconnected():
        print("[WIFI] Conectando a", config.WIFI_SSID)
        sta.connect(config.WIFI_SSID, config.WIFI_PASS)
        t0 = time.time()
        while not sta.isconnected():
            if time.time() - t0 > timeout_s:
                print("[WIFI] ERROR: tiempo de conexión agotado")
                return None
            time.sleep_ms(250)
    print("[WIFI] Conectado:", sta.ifconfig())
    return sta

wlan = conectar_wifi()
