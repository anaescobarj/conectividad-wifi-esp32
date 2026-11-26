# Configuración de red y pines - Laboratorio Conectividad WiFi (UMNG)
WIFI_SSID = "LAB_MICROS_UMNG"
WIFI_PASS = "cambiar_clave"

# IP del teléfono celular (destino de la telemetría)
PHONE_IP = "192.168.1.105"
PHONE_PORT = 5005      # puerto donde escucha la app (telemetría)
LOCAL_PORT = 5006      # puerto donde escucha el ESP32 (comandos)

PERIODO_MS = 200       # 5 Hz (> 4 Hz requerido)

PIN_DHT = 4            # DHT11 -> GPIO4
PIN_LDR = 34           # LDR (divisor resistivo) -> GPIO34 (ADC1_CH6)
PINES_LED = [26, 27, 25, 33]    # Actuadores 1..4: LED rojo, verde, amarillo, azul (220 Ω)
