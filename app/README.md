# App móvil — MIT App Inventor

Extensión UDP: **UrsAI2UDP** (`de.ullisroboterseite.ursai2udp`), importada desde *Extension → Import*.

## Componentes (Screen1)
| Componente | Nombre | Uso |
|---|---|---|
| TextBox | `txtIP` | IP del ESP32 (ej. 192.168.1.120) |
| Button | `btnConectar` | Abre el puerto local 5005 |
| Label | `lblEnlace` | "● Conectado" / "Sin datos" |
| Label | `lblTemp`, `lblHum`, `lblLuz` | Valores de sensores |
| HorizontalArrangement (barra) | `barLuz` | Ancho = % de luz |
| Button ×4 | `btnA1`…`btnA4` | Actuadores (verde = ON, gris = OFF) |
| Button ×2 | `btnTodosOn`, `btnTodosOff` | `ALL:1` / `ALL:0` |
| Label | `lblLog` | Últimos ACK / errores |
| Clock | `clkWatchdog` | 1000 ms, detecta pérdida de enlace |
| UrsAI2UDP | `UDP1` | Socket UDP |

## Bloques (pseudocódigo)
```
cuando Screen1.Initialize:     global estado = [0,0,0,0]; global ultimoPaquete = 0
cuando btnConectar.Click:      UDP1.Start(LocalPort = 5005)
cuando UDP1.DataReceived(Data, RemoteIP, RemotePort):
    global ultimoPaquete = Clock.SystemTime
    partes = split Data at ","
    si select(partes,1) = "D":
        lblTemp.Text = select(partes,3) & " °C"
        lblHum.Text  = select(partes,4) & " %"
        lblLuz.Text  = select(partes,5) & " %"
        barLuz.Width = -1000 * select(partes,5) / 100   (porcentaje)
        para i de 1 a 4:
            estado[i] = segment(select(partes,6), i, 1)
            btnA_i.BackgroundColor = si estado[i]=1 entonces Verde si no Gris
            btnA_i.Text = nombre_i & (si estado[i]=1 "ENCENDIDO" si no "APAGADO")
        si select(partes,7) ≠ "OK": lblLog.Text = select(partes,7) & "\n" & lblLog.Text
    si no: lblLog.Text = Data & "\n" & lblLog.Text        (ACK / ERR / PONG)
cuando btnA1.Click:            UDP1.Xmit(txtIP.Text, 5006, "A1:" & (1 - estado[1]))
   (igual para btnA2..btnA4)
cuando btnTodosOn.Click:       UDP1.Xmit(txtIP.Text, 5006, "ALL:1")
cuando clkWatchdog.Timer:
    si Clock.SystemTime - ultimoPaquete > 1500: lblEnlace.Text = "Sin datos"; color rojo
    si no: lblEnlace.Text = "● Conectado"; color verde
```
Nota: el color del botón se actualiza con el estado que **reporta el ESP32**, no al pulsar;
así la interfaz siempre refleja el estado real aunque se pierda un paquete.

![App](../docs/figuras/app.png)
