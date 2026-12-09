# Detección de presencia: PIR y Wi-Fi CSI

Proyecto de Taller de Proyecto II para evaluar la detección de presencia humana en vivo mediante **sensor PIR** y **Wi-Fi CSI con router comercial**, mostrando ambos sensores en simultáneo con estados y gráficos independientes, además de un historial de lecturas guardadas en SQLite.

```text
ESP32 → MQTT / Mosquitto → FastAPI
                            ├── Estado en memoria → WebSocket / REST → React
                            └── SQLite → REST de historial y observaciones → React
```

El firmware PIR de `firmware/pir/` publica por MQTT. `firmware/csi_router/` captura CSI del router y publica amplitudes por MQTT. La pantalla principal **PIR + CSI** (`/`) muestra ambas fuentes en vivo, permite calibrar el detector CSI con la habitación vacía y registrar marcas de presencia observada (`Presencia`, `Ausencia`, `Terminar observación`) por sensor. La pantalla **Comparación** (`/comparison`) consulta las muestras almacenadas en SQLite. Cada placa publica su estado de conexión en un tópico `estado_esp32` con QoS 1 y retain. `prueba_CSI/` conserva la captura por Serial y las herramientas de análisis y reproducción de grabaciones por MQTT.

## Iniciar con un comando

En macOS, desde la raíz del repositorio:

```bash
./start.sh
```

En Windows:

```text
.\start.bat
```

El comando instala las herramientas faltantes que pueda gestionar el sistema, crea `.env` y el entorno Python, instala las dependencias y levanta Mosquitto, backend y frontend. Espera a que respondan y abre **http://localhost:5173**. **Ctrl+C** detiene sus procesos. En macOS también sirve `bash start.sh` si falta permiso de ejecución.

El arranque compila la web para la sesión y aplica los cambios de código en el próximo arranque. Para editar la web con recarga automática en una sesión de desarrollo, se puede usar `npm --prefix frontend run dev` con el puerto web libre.

La primera vez necesita Internet y puede pedir permisos de administrador. En macOS usa Homebrew y en Windows usa WinGet. Las instalaciones existentes y las dependencias que no cambiaron se reutilizan. `start.bat` llama al script interno de PowerShell en `scripts/start-windows.ps1`.

- Web (**PIR + CSI**): http://localhost:5173
- Historial (**Comparación**): http://localhost:5173/comparison
- API: http://localhost:8000/docs

La preparación del servidor no configura ni flashea los ESP32. Programá las placas de PIR y CSI con router una vez, completá sus credenciales e IP del broker y calibrá CSI desde la web. No hay que iniciar por separado el backend, frontend ni un broker local nuevo.

## Dónde está cada cosa

| Carpeta | Para qué sirve |
| --- | --- |
| `scripts/` | Implementación del arranque en Windows y preparación de dependencias para ambos sistemas. |
| `backend/app/` | Recibir mensajes MQTT, procesarlos y servir la API. |
| `backend/app/api/` | Direcciones HTTP y WebSocket que consulta la web. |
| `backend/app/telemetry_state.py` | Estado en vivo y buffers de las señales. |
| `backend/app/repositories/` | Guardar y consultar telemetría, calibraciones y observaciones en SQLite. |
| `backend/app/schemas/` | Validar la forma de los datos con Pydantic. |
| `backend/app/signal_processing/` | Detector CSI con indicadores de movimiento, forma y calibración. |
| `frontend/src/pages/` | Pantallas principales: `JointCasePage.tsx` (**PIR + CSI**) y `ComparisonPage.tsx` (**Comparación**). |
| `frontend/src/components/` | Componentes agrupados en `charts/`, `layout/`, `metrics/`, `signal/`, `system/` y `ui/`. |
| `frontend/src/hooks/` | Conectar los datos con las pantallas de React. |
| `frontend/src/services/` | Comunicación HTTP y WebSocket. |
| `frontend/src/types/` | Tipos TypeScript de los datos. |
| `frontend/src/context/`, `config/`, `styles/` | Telemetría compartida, tema claro/oscuro, configuración y estilos. |
| `firmware/pir/` | Proyecto PlatformIO del PIR, basado en la rama `bernardo`, con salida USB y publicación MQTT. |
| `firmware/csi_router/` | Captura CSI del router y publicación de amplitudes por MQTT. |
| `prueba_CSI/` | Captura por Serial, análisis y reproducción de grabaciones por MQTT. |
| `mosquitto/` | Configuración del broker MQTT. |
| `tests/` | Pruebas automáticas del backend, frontend y arranque. |

`backend/.venv/` y `frontend/node_modules/` son dependencias instaladas automáticamente. No se editan ni se suben a Git. `frontend/dist/` se genera con `npm run build`.

## Configuración y datos

- **Backend:** `.env` en la raíz. Si existe `backend/.env`, tiene prioridad; las variables de la terminal tienen prioridad sobre ambos archivos.
- **Depuración:** `APP_DEBUG=true` habilita los registros de acceso. La variable genérica `DEBUG` no configura este backend.
- **ESP32 PIR:** editar `firmware/pir/include/config.h`, completar Wi-Fi e IP LAN del broker y compilar/cargar con PlatformIO. El repositorio incluye valores genéricos; no subir credenciales reales.
- **ESP32 CSI con router:** editar `firmware/csi_router/include/config.h`, completar Wi-Fi y broker, y compilar/cargar con PlatformIO. Ver [su guía](firmware/csi_router/README.md).
- **Frontend:** usa `localhost:8000`; se puede cambiar con `VITE_API_URL` y `VITE_WS_URL` en `frontend/.env.local`.
- **Mediciones:** SQLite, normalmente `backend/presence-hardware.db` al iniciar con `start.sh`, con las tablas `telemetry`, `observations`, `csi_calibration_events` y la vista `evaluated_samples`. Una ruta relativa en `DATABASE_URL` se resuelve desde la carpeta en que se ejecuta el backend.

La telemetría MQTT se guarda automáticamente en `telemetry`. Desde **PIR + CSI** se calibran los umbrales de CSI (`csi_calibration_events`) y se marcan las observaciones (`observations`: `Presencia`, `Ausencia`, `Terminar observación`) por sensor; cada marca se aplica a las muestras siguientes hasta la próxima marca o el fin de la observación. En **Comparación** podés consultar las muestras guardadas en SQLite por día y sensor, según la hora local del navegador.

Para las pruebas por USB, el monitor Serial de PlatformIO muestra las lecturas del PIR y `prueba_CSI/` permite capturar CSI por Serial. La web recibe las mediciones por MQTT.

## Compilar y cargar el PIR

Instalá PlatformIO IDE en VS Code y abrí `firmware/pir/` como proyecto. Con PlatformIO Core también podés ejecutar desde la raíz:

```bash
pio run --project-dir firmware/pir
pio run --project-dir firmware/pir --target upload
```

La placa configurada es `upesy_wroom`, como en el proyecto de Bernardo. El puerto USB se detecta automáticamente; no se fija `COM9`. El firmware mantiene GPIO27 con `INPUT_PULLDOWN`, mensajes Serial a 115200 baud y muestreo nominal cada 100 ms (10 Hz). MQTT y Serial funcionan desde el mismo programa. Más detalles en [firmware/pir/README.md](firmware/pir/README.md).

## Comprobar el proyecto

```bash
backend/.venv/bin/python -m pytest
npm --prefix frontend test
npm --prefix frontend run build
```

Pruebas opcionales con procesos reales, con los puertos 1883, 8000 y 5173 libres. Los mensajes los publican los tests; no requieren ESP32 ni validan la detección física:

```bash
RUN_MQTT_INTEGRATION=1 backend/.venv/bin/python -m pytest tests/integration
```

Los tests usan bases temporales. La prueba física requiere conectar y programar las placas.

## Documentación

- [Firmware PIR](firmware/pir/README.md).
- [Firmware CSI con router](firmware/csi_router/README.md).
- [Captura por Serial, análisis y reproducción de CSI](prueba_CSI/README.md).
- [Bitácora del trabajo](BITACORA.md).
