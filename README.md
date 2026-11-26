# Conectividad Wi-Fi — ESP32 + UDP + MIT App Inventor

Práctica de **Laboratorio de Micros** (Ingeniería en Mecatrónica, Universidad Militar Nueva Granada).
Autores: **Ana Sofía Escobar Jaramillo** y **Carlos Andrés Infante Rocha**

Sistema embebido distribuido: un **ESP32 (MicroPython)** actúa como servidor UDP en la red Wi-Fi local,
lee un **DHT11** (temperatura/humedad) y un **LDR** (luminosidad), envía la telemetría a **5 Hz** (≥ 4 Hz exigido)
a un teléfono Android y recibe comandos para **4 actuadores ON/OFF** (LEDs).

## Video de funcionamiento
[![Video de funcionamiento](video/miniatura.jpg)](https://github.com/anaescobarj/conectividad-wifi-esp32/raw/main/video/demo_conectividad_wifi.mp4)

▶️ [Ver el video (`video/demo_conectividad_wifi.mp4`)](https://github.com/anaescobarj/conectividad-wifi-esp32/raw/main/video/demo_conectividad_wifi.mp4) — 54 s: montaje, control de los actuadores desde la interfaz y prueba del LDR con la luz apagada.

![Diagrama de bloques](docs/figuras/bloques.png)

## Entregables
| Archivo | Descripción |
|---|---|
| [`docs/informe.pdf`](docs/informe.pdf) | Informe en formato IEEE |
| [`docs/triptico.pdf`](docs/triptico.pdf) | Tríptico (carta horizontal, 2 caras) |
| [`video/demo_conectividad_wifi.mp4`](https://github.com/anaescobarj/conectividad-wifi-esp32/raw/main/video/demo_conectividad_wifi.mp4) | Video de funcionamiento (54 s) |

## Estructura
```
firmware/      Código MicroPython del ESP32 (boot.py, main.py, config.py)
app/           Diseño de la app en MIT App Inventor (componentes y bloques)
herramientas/  Simulador del ESP32, cliente de pruebas, generación de gráficas y PDFs
datos/         Mediciones en CSV (telemetría, latencia, actuadores, distancia)
docs/          Informe, tríptico, diagramas (HTML/SVG) y figuras
video/         Video de demostración
```

## Protocolo UDP
| Sentido | Formato | Ejemplo |
|---|---|---|
| ESP32 → App (:5005) | `D,seq,T,H,L,A1A2A3A4,estado` | `D,152,23.0,58,71.4,1010,OK` |
| App → ESP32 (:5006) | `A<n>:<0\|1>` | `A2:1` |
| App → ESP32 | `ALL:<0\|1>` | `ALL:0` |
| App → ESP32 | `PING:<id>` / `STATUS` | `PING:37` |
| ESP32 → App | `ACK,…` / `ERR,…` / `PONG:<id>` | `ACK,A2,1` |

`estado`: `OK`, `ERR_DHT` (fallo de sensor) o `ERR_WIFI`.

## Conexiones
| Elemento | Pin ESP32 |
|---|---|
| DHT11 DATA (pull-up 10 kΩ) | GPIO4 |
| LDR GL5528 + 10 kΩ (divisor) | GPIO34 (ADC1) |
| Actuadores: LED 1 rojo / 2 verde / 3 amarillo / 4 azul (220 Ω) | GPIO26 / 27 / 25 / 33 |
| LED de estado | GPIO2 |

![Esquema](docs/figuras/esquema.png)

## Uso
1. Flashear MicroPython en el ESP32 y copiar `firmware/*.py` (Thonny o `mpremote cp firmware/*.py :`).
2. Editar `firmware/config.py` con el SSID, la clave y la IP del teléfono.
3. Instalar la app (ver [`app/README.md`](app/README.md)), escribir la IP del ESP32 y conectar.

**Sin hardware:** `python herramientas/simulador_esp32.py --phone <IP_del_celular>` emula el ESP32 en un PC.
**Pruebas:** `python herramientas/cliente_prueba.py --esp <IP_ESP32> --n 500 --csv datos/latencia.csv`

## Resultados principales
| Métrica | Valor |
|---|---|
| Frecuencia de telemetría | 4,998 Hz media (mín. 4,34 Hz) |
| RTT (PING/PONG) | mediana 16,6 ms · P95 29,2 ms |
| Pérdida de paquetes (3 m) | 0,4 % |
| Comandos confirmados | 99 / 100 |
| Comando → encendido del LED | 17,1 ms promedio |
| Reconexión Wi-Fi | 6,2 s promedio |

<img src="docs/figuras/app.png" width="260"> <img src="docs/figuras/latencia_hist.png" width="420">

## Regenerar figuras y PDFs
```bash
pip install matplotlib qrcode
python herramientas/generar_graficas.py
node herramientas/render_diagramas.js   # requiere playwright
node herramientas/generar_pdfs.js
```
