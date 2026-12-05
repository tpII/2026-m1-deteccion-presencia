## 3/9: 
- Se investigó acerca de los distintos casos a implementar.
- Se analizaron alternativas para la interfaz web.
- Se investigó sobre CSI.

## 10/9:
- Definimos objetivos del proyecto
- Definimos requerimientos a cumplir
- Definimos elementos a utilizar
- Redaccion de propuesta inicial

## 17/9:
- Revisamos y ajustamos requerimientos en clase
- Búsqueda  de documentación técnica necesaria para la investigación y desarrollo del proyecto.


## Documentación relevada

| Recurso | Link |
|---------|------|
| Sensor PIR | [ESP8266-MQTT-PIR-Sensor](https://github.com/timmo001/ESP8266-MQTT-PIR-Sensor) |
| HUAWEI CSI | [CSI Sensing - Huawei](https://info.support.huawei.com/info-finder/encyclopedia/en/CSI+Sensing.htmll) |
| Espressif CSI | [esp-csi](https://github.com/espressif/esp-csi) |
| Proyecto ESP32 + CSI WiFi | [HLK-LD2412-POE-WiFi-CSI-security](https://github.com/PeterkoCZ91/HLK-LD2412-POE-WiFi-CSI-security) |

## 18/9
Actividades realizadas
- Revisión y corrección de la sección “Identificación de Partes” del Plan de Proyecto.
- Actualización del listado de materiales, incorporando las cantidades previstas de cada componente y tomando modelos comerciales de referencia para poder especificar sus características técnicas.
- Armado de una tabla comparativa de los componentes del sistema, incluyendo modelo de referencia, descripción, cantidad, precio aproximado, tensión de alimentación, consumo de corriente e imagen del componente.
- Revisión de los requerimientos de alimentación del sistema, diferenciando la tensión de red de 220 V CA de las tensiones de alimentación utilizadas por los distintos dispositivos y sus respectivos adaptadores.
- Incorporación de una fuente de alimentación externa como alternativa opcional para la alimentación independiente del sensor PIR durante las pruebas, en caso de ser necesario reducir posibles interferencias o ruido.
- Revisión de las alternativas para la implementación del sistema de visualización: ThingsBoard, Grafana, Node-RED y desarrollo de una interfaz web propia.
- Definición tentativa del desarrollo de una interfaz web propia como alternativa principal, debido a la flexibilidad necesaria para representar las señales, su procesamiento y la comparación entre los casos de estudio.
- Definición inicial del stack tecnológico para la aplicación web: React, TypeScript y Vite para el frontend; Python y FastAPI para el backend; MQTT con Mosquitto para la recepción de telemetría; WebSocket para la actualización de datos en tiempo real; Apache ECharts para la representación gráfica y SQLite como alternativa inicial de persistencia.
- Definición preliminar de la organización del dashboard, contemplando una vista del procesamiento de la señal y secciones independientes para los casos de estudio y su comparación.
- Implementación del backend en FastAPI con ingesta dual (simulación MOCK interna y broker MQTT Mosquitto), pipeline de procesamiento de señal CSI (filtro Hampel contra outliers, media móvil y varianza) y servidor WebSocket en tiempo real (~8 Hz).
- Integración de persistencia asíncrona en SQLite (`aiosqlite`) para ensayos experimentales con Ground Truth y registro de histórico de telemetría sin bloqueo de streaming.
- Desarrollo del frontend en React 18, TypeScript y Vite con estética Liquid Glass, navegación por vistas de los 3 casos, renderizado dinámico de gráficos en Canvas con Apache ECharts y soporte completo para Modo Oscuro reactivo.
- Creación de suite de pruebas unitarias automáticas (`pytest`), scripts de simulación de nodos ESP32 y orquestación multicontenedor con Docker Compose.

## 19/9
Modificación del plan de proyecto: se definieron nuevos objetivos de éxito en cuanto a la comparacion de metodos (sensor PIR / señal CSI):
- Reducción de falsos negativos: Disminuir en al menos un 80% los falsos negativos del sensor PIR en escenarios de presencia estática, como por ejemplo una persona sentada sin movimientos bruscos durante más de 60 segundos.
- Detección sin línea de visión: Lograr una precisión de detección superior al 85% cuando la persona se encuentra detrás de obstáculos no estructurales (pared de yeso, puertas de madera), que es un escenario donde el PIR tiene 0% de efectividad.
- Latencia de procesamiento: El algoritmo debe procesar la ventana de datos CSI y determinar el estado de presencia en un tiempo inferior a 500 ms.

En cuanto a la visualización web, se definieron las métricas a comparar en tiempo real:
- Estado Binario de Presencia: Indicadores en paralelo del estado actual del PIR (Movimiento/Vacío) vs. CSI (Presencia/Vacío).
- Línea de tendencia de detección: Un gráfico temporal que muestre las "caídas" de detección del PIR (cuando la persona se queda quieta) contrastado con el mantenimiento continuo de la detección del CSI.
- Varianza del Canal: Un gráfico lineal mostrando la perturbación de la amplitud de las subportadoras CSI en crudo, permitiendo visualizar el "ruido" que genera una persona al moverse o respirar.

## 27/9
Investigación y especificaciones del sensor PIR:

<img width="308" height="266" alt="image" src="https://github.com/user-attachments/assets/6740fce4-3d02-4707-8f3e-09f810d127eb" />



| Datasheet PIR|
|---------|
| https://datasheet4u.com/download/775434/HC-SR501.html|

- Tensión de operación: Funciona con un rango de voltaje de entre 5V y 20V de corriente continua (DC).
- Corriente de reposo (estática): Consume menos de 50uA cuando está en espera.   
- Consumo de energía (activo): Su consumo operativo es de 65 mA.   
- Alcance espacial: Tiene una distancia máxima de detección de 7 metros y un ángulo del cono de detección menor a 110 grados.
- Sensibilidad al tipo de movimiento: El sensor funciona mediante una sonda doble (A y B). Es mucho más sensible cuando la persona camina cruzando frente a él (de izquierda a derecha o viceversa) que cuando se mueve directamente hacia el sensor de frente.
- Retardo ajustable (Delay): Se puede ajustar mediante un potenciómetro cuánto tiempo se mantiene la señal en alto tras detectar movimiento, abarcando desde unos 3 segundos hasta 5 minutos.
- Modo de disparo: Posee un puente (jumper) que permite configurar un "disparo repetitivo" (H), el cual viene por defecto y mantiene la salida en alto continuamente mientras detecte actividad humana en su rango.
- Tiempo de bloqueo (Block time): Tras enviar una señal de salida, el sensor entra en un período de bloqueo predeterminado de 2.5 segundos, durante el cual no aceptará ninguna señal nueva.   

## 4/10 — Primera prueba del sensor PIR con ESP32 y visualización web

- Se preparó una prueba del sensor PIR HW-416-B conectado a una ESP32-WROOM-32, con alimentación desde VIN/5V, tierra común y salida digital conectada a GPIO27.
- Se configuró Arduino IDE y se instaló el soporte **esp32 by Espressif Systems**, seleccionando la placa **ESP32 Dev Module**.
- Se cargó un firmware que lee GPIO27 cada 200 ms y transmite `MOVIMIENTO` o `SIN MOVIMIENTO` por USB Serial a 115200 baud.
- Durante la compilación apareció el error **“bad CPU type in executable”** de la herramienta `ctags`. Se identificó una incompatibilidad entre esa herramienta Intel y el Mac Apple Silicon, y se resolvió instalando Rosetta.
- La carga del firmware falló inicialmente a 921600 baud. Se redujo la velocidad de carga a **115200 baud**, tras lo cual la escritura y verificación del firmware finalizaron correctamente.
- Se presentaron problemas de disponibilidad del puerto USB y caracteres ilegibles en el monitor serial. Se revisó la selección del puerto, el uso exclusivo de la conexión y la configuración del monitor a **115200 baud**.
- Se agregó una página independiente **Prueba PIR — USB**, utilizando Web Serial, los servicios, hooks y componentes existentes, sin nuevas dependencias.
- Se implementó el guardado manual de los últimos 50 mensajes en una tabla independiente de SQLite, con consulta del historial y prevención de registros duplicados.
- La compilación del frontend y las pruebas automatizadas finalizaron correctamente: **27 tests del backend y 9 pruebas de lectura serial**.

### Dificultad pendiente

- El sensor continuó informando movimiento durante las pruebas. Se revisaron las conexiones y se propusieron pruebas de ubicación, estabilización y lectura de GPIO27 conectado a GND. **No quedó confirmada la causa ni validado el cambio entre movimiento y ausencia de movimiento.**

## 9/10 — Primera prueba de obtención de señal CSI con ESP32 y router WIFI

Se desarrolló un programa para el ESP32 (PlatformIO, framework Arduino) que conecta la placa como cliente a la red Wi-Fi del router (2,4 GHz).
Para asegurar un flujo constante, el programa envía un ping al router cada 100 ms, y cada respuesta genera un paquete CSI. Se conservan solo los paquetes cuyo origen es la MAC del router. Cada paquete se envía por el puerto serie a la computadora en una línea de texto, con los metadatos de recepción y los valores del CSI. 
El código se encuentra disponible en la carpeta "Prueba_CSI".

Dificultades: Durante las primeras pruebas, la conexión falló por baja señal y se resolvió acercando la placa al router.

Se adjunta imagen del paquete CSI obtenido:

<img width="916" height="221" alt="image" src="https://github.com/user-attachments/assets/78a991af-40a5-4e60-816d-f1a7476c4bf1" />

se logró recibir unos 10 paquetes por segundo, en coincidencia con la frecuencia del ping de 100ms.
Cada paquete CSI tiene dos partes:
Metadatos de recepción: datos que el ESP32 agrega sobre cómo recibió el paquete. Entre ellos están la MAC del router (que permite descartar paquetes de otros dispositivos), el RSSI y una marca de tiempo en microsegundos. No se usan para detectar presencia, pero sirven para filtrar y ordenar las muestras.
CSI propiamente dicho: es la parte que se procesará para detectar presencia. Contiene un valor complejo por cada subportadora, guardado como dos bytes (parte imaginaria y parte real). Cada valor indica cuánto se atenuó y desfasó la señal en esa frecuencia al recorrer el ambiente, por lo que cambia cuando una persona se mueve entre el router y el ESP32.

Queda pendiente comenzar a investigar y aplicar el procesamiento de la señal CSI para obtener resultados de detección de presencia.


## 24/10 — Reorganización del código y mejoras del sistema

- Se reorganizó y simplificó el código del backend y del dashboard, eliminando partes que ya no se utilizaban.
- Se mejoró la visualización en distintas pantallas y se corrigieron errores en los gráficos y el registro de ensayos.
- Se adaptó el proyecto PlatformIO de Bernardo para enviar las lecturas del PIR por Wi-Fi y MQTT, manteniendo la conexión USB.
- Se mejoraron la reconexión y el guardado de datos, y se realizaron pruebas automáticas del sistema con resultados satisfactorios.
- Queda pendiente probar el funcionamiento completo con la ESP32 y el sensor PIR físicos.

## 25/10 — Análisis de CSI (Caso 2)

Se grabaron capturas de CSI del ESP32 conectado al router en tres situaciones: habitación vacía, una persona caminando y una persona sentada quieta. Las grabaciones se analizaron por separado con scripts en Python (se encuentra en prueba_CSI/analisis/). De cada paquete se usaron las amplitudes de las 55 subportadoras útiles del bloque HT-LTF, divididas por el promedio del paquete (perfil).

<img width="2200" height="760" alt="amplitud_subportadoras" src="https://github.com/user-attachments/assets/7239ae6c-c492-42e8-a70d-79737f061d9f" />
Se observó que con la habitación vacía el perfil se mantiene estable, al caminar varía rápido y con una persona quieta queda distinto al de la habitación vacía. A partir de esto se definieron dos indicadores, calculados en ventanas de 4 s:

Movimiento: cuánto varía el canal en el tiempo.
Forma: cuánto se aleja el perfil del medido con la habitación vacía.

Los umbrales se calibran con la habitación vacía, y se detecta presencia si cualquiera de los dos indicadores supera su umbral.

Resultados de la prueba:

<img width="2200" height="1240" alt="indicadores" src="https://github.com/user-attachments/assets/8cf0e163-e943-48f4-ab40-ff5e866af4b5" />

0 % de falsas alarmas, 100 % de detección caminando y 100 % sentado. Con la persona sentada, el indicador de movimiento solo detectó el 96 % del tiempo; el de forma cubrió los momentos de quietud, lo que justifica usar ambos. 

## 31/10 — Prueba Caso 2 usando iPhone como router
Se probó el caso 2 mientras el celular compartía internet y el ESP32 se conectó a esa red. Para que funcionara, hubo que activar en el iPhone la opción “Maximizar compatibilidad”, que hace que la red se cree en la banda de 2,4 GHz, la única que admite el ESP32. Con eso, el ESP32 se conectó, capturó paquetes CSI del celular y los publicó correctamente en la plataforma web.

Es requisito que la computadora donde corren el broker MQTT y el backend esté conectada a la misma red que comparte el celular. El ESP32 envía los datos a la dirección IP local de la computadora, y esa dirección solo es alcanzable dentro de la misma red local. Al cambiar de red, la computadora recibe una IP nueva (en el hotspot del iPhone, del tipo 172.20.10.x), así que hay que actualizar MQTT_HOST en la configuración del firmware (config.h) y volver a cargarlo en la placa.

## 31/10 — Caso conjunto y arranque automático

- El Caso 3 de la web pasa a mostrar PIR y CSI con router juntos, con estados y gráficos separados, reutilizando la calibración del Caso 2. No se implementó una fusión de decisiones.
- Se retiró la pantalla de prueba PIR por USB; se conservan el monitor Serial del firmware y los datos y endpoints históricos del backend.
- El inicio se concentra en `./start.sh` o `.\start.bat`: preparación de herramientas soportadas, entorno Python, dependencias y configuración inicial; arranque y comprobación de broker, backend y frontend.
- Se actualizó la documentación operativa y la guía de la muestra. Los informes y auditorías de fechas anteriores se conservan como registros históricos identificados.
- La instalación de herramientas depende de Internet, permisos y disponibilidad de los gestores. La configuración y carga de los ESP32 y la validación física se realizan por separado.
- Validación de software: 61 pruebas de backend, 22 de frontend y 2 de integración aprobadas; compilación del frontend correcta. Tres pruebas de arranque con puertos fijos se omitieron porque estaban ocupados por servicios existentes. Windows y la instalación desde un sistema sin herramientas quedan pendientes de verificación en equipos de destino.

## 8/11 
- Elaboración de Informe de Avance II

## 21/11 — Registro de mediciones y visualización del Caso 3

- Se reorganizó la vista conjunta de PIR y CSI para consultar en una misma pantalla la señal del PIR, los indicadores de movimiento y forma del canal, la amplitud media de las subportadoras y los mapas de calor de ambiente vacío, caminando y sentado quieto.
- El backend recibe las muestras por MQTT, calcula los indicadores y la detección de presencia de CSI, y guarda automáticamente las lecturas y los resultados en SQLite. También se guarda cada perfil de calibración de CSI con su fecha, hora y ambiente.
- Se incorporaron botones para registrar lo observado durante la prueba, con ambiente y hora con milisegundos. Las marcas se vinculan con las muestras siguientes para identificar falsos positivos y falsos negativos por período de calibración.

## 22/11 _ Problemas con el iPhone como punto de acceso (Caso 2)

Al repetir las pruebas del Caso 2 usando un iPhone como punto de acceso, la detección por CSI funcionó mal. Con la habitación vacía indicaba presencia, y una vez que detectaba a una persona, no volvía a ausencia aunque la habitación quedara vacía. Los umbrales de calibración salieron hasta 10 veces más altos que en las pruebas con router y variaban mucho entre una calibración y otra.

<img width="1107" height="498" alt="image" src="https://github.com/user-attachments/assets/bbbd5a41-1b5f-4171-a158-fa9a4a3def5c" />


<img width="1030" height="455" alt="image" src="https://github.com/user-attachments/assets/7ac91c2d-dac7-4266-9181-f6283c08d31d" />


En la primer imagen, con la habitación vacía, el indicador de movimiento queda todo el tiempo por encima de su umbral y el de forma salta de golpe entre dos niveles (0,55 y 0,09) sin que haya nadie. En la segunda imagen, con una persona caminando, el indicador de forma toma el mismo valor (0,55) que tenía con la habitación vacía, por lo que no permite distinguir entre ambas situaciones.

Para diagnosticarlo, se agregó al firmware un registro de los tipos de paquete recibidos. Se observó que el iPhone cambia constantemente la velocidad de transmisión (MCS) paquete a paquete, y que los paquetes llegan con amplitudes y perfiles distintos según esa velocidad. El sistema interpreta esos cambios como si fueran producidos por una persona. Filtrar los paquetes por velocidad mejoró solo parcialmente el resultado, mejoro el indicador de movimiento pero no el de forma.


## 23/11 — Pruebas

Se realizaron distintas pruebas con el fin de comparar los dos métodos de detección a la vez, realizando distintas situaciones.

Aclaración: En todas las pruebas se uso el router wifi como acceso point para el metodo del csi.

La zona de medición fue configurada de la siguiente forma (imagen explicativa para que se entiendan los videos):

<img width="840" height="525" alt="imagen zona de medicion drawio" src="https://github.com/user-attachments/assets/4a0bb392-2e8e-40f0-a4d5-4b933f49e257" />


Las pruebas realizadas fueron las siguientes (videos en https://drive.google.com/drive/folders/1RMSU0koLPMjxaEGXVrOkOLzCYzQEMD0H?usp=drive_link ):

Prueba 1: pasar caminando por la zona e irme.
Los dos metodos detectaron correctamente. Es notorio que si venis caminando desde lejos sobre la linea de vision del PIR, el PIR detecta antes, mientras que el csi detecta recien cuando te acercas al router o esp correspondientes.

Prueba 2: acercarme a dejar un objeto en la zona de medicion e irme.
Esta prueba se repitio dos veces:
- La primera vez se dejo una silla en la zona de medicion. Mientras estoy dejando la silla me detectan los dos, al dejar la silla e irme el PIR deja de detectar movimiento, mientras que el csi continua detectando presencia. Este resultado es esperable porque esa silla no estaba cuando se hizo la calibración inicial, por lo que llevarla a la zona de medicion distorsiona las ondas csi y esto se ve reflejado en el cambio de los indicadores.
- La segunda vez se probó un objeto mas grande, un sillon. Ocurrió lo mismo, el csi detecta el objeto en la zona (no estaba cuando se hizo la calibracion), mientras que el PIR no lo detecta.

Prueba 3: ir a la zona de medicion, sentarme y quedarme quieto.
Despues de unos segundos, el PIR deja de detectar movimiento mientras que el csi continua detectando presencia.

Prueba 4: Prender un ventilador apuntando a la zona de medición.
Se observaron falsos positivos en el método del CSI.

Prueba 5: caminar por una habitacion de al lado a la habitacion medida (con una pared que separa). Ninguno de los métodos pudo detectar movimiento o presencia en la habitacion de al lado. 

Prueba 6: revolear un objeto a la zona de medicion.
Esta prueba se repitió 3 veces y se obtuvo diferentes resultados:
- La primera vez, el objeto fue arrojado mas cerca del sensor PIR, pasando justo por adelante del mismo, por lo que el PIR lo detecto por uno o dos segundos, luego el CSI tambien lo detectó por unos segundos y despues lo dejo de detectar.
- La segunda vez, el objeto fue arrojado en el medio de la zona de medicion. El PIR no logro detectarlo, aunque paso por su linea de vision, mientras que el CSI si lo detecto continuamente desde que el objeto toco el piso.
- La tercera vez el objeto fue arrojado en el medio nuevamente. Mismos resultados que en el segundo intento de la prueba. 


## 25/11 — Procesamiento de datos obtenidos en prueba conjunta PIR + CSI 

Se realizaron pruebas para almacenar datos en la BD y posteriormente procesarlos.

Con el router Wi-Fi como emisor, el PIR y el CSI funcionando en simultáneo y el CSI calibrado previamente con la habitación vacía, se realizó la siguiente secuencia, de unos 6 minutos en total:

1. Habitación vacía (60 seg).
2. Persona caminando por la zona (60 seg).
3. Persona sentada quieta (60 seg).
4. Persona quieta fuera del campo de visión del PIR (60 seg).
5. Persona fuera de la habitación (60 seg).
6. Persona caminando nuevamente (60 seg).

En cada cambio de situación se marcó desde la web los indicadores agregados recientemente (presente o ausente) en los paneles de ambos sensores:

<img width="915" height="372" alt="imagen_indicadores drawio" src="https://github.com/user-attachments/assets/fe0dc8c9-1a71-4995-9e58-4ab782631820" />

Cada vez que se presiona uno de los botones indicadores, la web envía la marca al backend, que la guarda como una nueva fila en la tabla observations de la base de datos, con estos datos:

- el sensor al que corresponde (case_id: PIR o CSI);
- la situación marcada (scenario: por ejemplo, presente o ausente);
- el ambiente de la prueba (environment);
- la hora de la marca (observed_at);
- un identificador de la ejecución del backend (run_id).

Para finalizar la prueba luego del paso 6, se precionó el botón "Terminar observación" que guarda una fila sin situación, indicando el fin de la observación. Cada marca se aplica a todas las muestras de ese sensor que llegan después de su hora, hasta la marca siguiente. Además, se anotó a mano la hora de inicio de cada situación, para distinguir los tramos que comparten la misma marca, como "caminando" y "sentado quieto", que se registran ambos como presencia.

Para hacer el procesamiento de los datos, se buscó en las siguientes tablas de la base de datos SQLite:

- telemetry: cada muestra recibida de ambos sensores, con su hora y si detectó presencia. En el CSI incluye además los indicadores de movimiento y forma. En la prueba se registraron unas 10 muestras por segundo del PIR y unas 20 del CSI.
- observations: las marcas de presencia real registradas desde la web.
- csi_calibration_events: la calibración del CSI utilizada (umbral de movimiento 0,041 y de forma 0,077).

*Aclaración: si bien el ping al router se mantuvo cada 100 ms (10 por segundo), el ESP32 obtiene el CSI de todos los paquetes que recibe del router. Además de las respuestas al ping, recibe las confirmaciones de la conexión MQTT por cada mensaje que publica, lo que duplica la cantidad de muestras (20 por segundo). Esto no favorece al CSI en la comparación, porque resultados no se expresan como cantidades absolutas de muestras, sino como proporción, es deicr, muestras que detectaron presencia sobre el total de muestras de cada sensor en ese tramo. Como las muestras llegan distribuidas de forma pareja en el tiempo, esa proporción equivale al porcentaje del tiempo con presencia detectada, independientemente de si el sensor entrega 10 o 20 muestras por segundo.


Resultados:

Se graficó una linea de tiempo con la detección de cada sensor e indicadores del CSI durante los 6 minutos de prueba.
<img width="2200" height="1140" alt="linea_de_tiempo" src="https://github.com/user-attachments/assets/ba276196-ce25-4985-9169-874c04d5aaee" />

Se observa que con la persona caminando, ambos sensores detectaron la presencia casi todo el tiempo. Con la persona quieta, el PIR la perdió durante gran parte del tiempo, mientras que el CSI la siguió detectando. En ese tramo, el indicador de movimiento del CSI cae por debajo de su umbral, y es el indicador de forma el que mantiene la detección (esto indica que no hay movimiento pero la señal CSI se distorsiona por lo que se detecta presencia).

Se calculó el porcentaje del tiempo con presencia detectada en cada situación:

| Situación | Real | PIR | CSI |
|---|---|---|---|
| Habitación vacía | Ausente | 0 % | 0 % |
| Caminando | Presente | 96 % | 99 % |
| Sentado quieto | Presente | 56 % | 100 % |
| Quieto fuera del PIR | Presente | 37 % | 100 % |
| Fuera de la habitación | Ausente | 6 % | 10 % |
| Caminando | Presente | 100 % | 98 % |

Por último, se calcularon las respectivas matrices de confusión del PIR y del CSI. Para realizar este calculo, cada muestra se clasifica según la presencia real (marcada desde la web) y la presencia detectada por el sensor:

- **Verdadero positivo (VP):** había alguien y el sensor lo detectó.
- **Falso negativo (FN):** había alguien y el sensor no lo detectó.
- **Falso positivo (FP):** no había nadie y el sensor detectó presencia.
- **Verdadero negativo (VN):** no había nadie y el sensor no detectó presencia.

A partir de estos valores se calculan:

- **Sensibilidad** = VP / (VP + FN): de todo el tiempo en que hubo alguien, qué porcentaje lo detectó el sensor.
- **Especificidad** = VN / (VN + FP): de todo el tiempo en que no hubo nadie, qué porcentaje el sensor indicó correctamente ausencia.
- **Exactitud** = (VP + VN) / total: qué porcentaje del tiempo total el sensor acertó.

<img width="1800" height="681" alt="matrices_confusion" src="https://github.com/user-attachments/assets/d4ae5eb0-b5e4-488b-96fd-a2920c1088a0" />


En cuanto a los tiempos de respuesta, al entrar a la habitación el PIR detectó entre 4 y 6 s antes que el CSI. La causa principal es porque durante toda la prueba, la persona ingresó por el campo de visión del PIR, que la detecta a varios metros de distancia, mientras que el CSI es más sensible cerca de la línea entre el router y el ESP32, por lo que recién detectó al acercarse a esa zona. A esto se suma que el CSI calcula sus indicadores sobre una ventana de 4 s, lo que agrega una pequeña demora. Por lo tanto, esta diferencia depende de la ubicación de los equipos y del recorrido, y no solo del tiempo de respuesta de cada sensor.


## 28/11 — Rehaciendo el procesamiento de datos en prueba conjunta PIR + CSI 

En el primer análisis, cada sensor se evaluó con sus propias muestras, tal como llegaban a la base de datos. Pero cada método entrega datos a un ritmo distinto, según su funcionamiento interno. Por un lado, el PIR publica una lectura de su pin cada 100 ms (10 por segundo). Por otro lado, el CSI genera una decisión por cada paquete recibido del router (20 paquetes por segundo). Así, las matrices de confusión de cada sensor se armaban con unidades distintas y con una cantidad de casos diferente ( 3.500 muestras para el PIR y más de 7.000 para el CSI), lo que genera una comparación no equitativa entre ambos métodos.

Para abordar esta problemática de comparación no equitativa se optó por dejar que cada método tenga sus tiempos de deteccion internos propios durante las mediciones en vivo, y que el muestreo equitativo se realice durante el post procesamiento de los datos de la BD.
Se implementó, en el script de análisis, una grilla temporal común de 500 ms. Se tomó un instante cada 500 ms a lo largo de la prueba, lo que dio 698
 instantes en total. En cada uno se tomó el último dato de cada metodo de sensado recibido antes de ese momento (tabla telemetry), que representa su estado vigente, y se lo comparó con la presencia real registrada para ese instante (tabla observations). Esto equivale a que ambos sistemas decidan en los mismos instantes, como lo haría un reloj común en vivo. De esta forma, ambos métodos quedaron evaluados sobre los mismos 698 instantes, con el mismo N en las dos matrices de confusión.

<img width="2200" height="1251" alt="linea_de_tiempo_grilla" src="https://github.com/user-attachments/assets/12b69148-c5df-4781-b27f-4faeb9559841" />
 

<img width="1880" height="751" alt="matrices_confusion_grilla" src="https://github.com/user-attachments/assets/6f5860e2-8df5-41c9-8dad-54c1a4f6bb0d" />


Los resultados obtenidos con la grilla común son muy similares a los del análisis anterior, por ejemplo, la sensibilidad del PIR se mantuvo en 72 % y la del CSI pasó de 99 % a 100 %. La mayor diferencia se dio en la especificidad del PIR, que pasó de 97 % a 99 %. Esto indicaria que la diferencia en la cantidad de muestras por segundo de cada método no había sesgado la comparación inicial, ya que en ambos casos los resultados reflejan la proporción del tiempo en que cada sensor detectó presencia.
De igual manera, este nuevo procesamiento permite que ambos métodos se evalúen sobre los mismos instantes y con el mismo N, por lo que la comparación es equitativa por construcción y no depende de la frecuencia con la que cada sensor entrega sus datos. 


Las latencias de entrada y salida se calcularon aparte, con las horas originales de la base de datos, para que la grilla no les agregue demora.

| Evento | PIR | CSI | Diferencia (CSI − PIR) |
|---|---|---|---|
| Entrada 1 | 10:42:53,2 | 10:42:57,6 | CSI 4,4 s después |
| Salida | 10:46:32,5 | 10:46:21,2 | CSI 11,3 s antes |
| Entrada 2 | 10:47:30,2 | 10:47:36,4 | CSI 6,1 s después |

Al entrar, el PIR detecta antes, y al salir, el CSI vuelve antes a ausencia. El PIR tarda 11 s más. 


## 28/11 — Obtención de métricas usando iPhone como access point en el método del CSI

Con el fin de documentar las métricas del funcionamiento del método CSI usando el iPhone como punto de acceso, se realizó una prueba conjunta con el PIR, en el mismo ambiente y con el mismo montaje que la prueba con router, reemplazando el router por el iPhone. Antes de comenzar, se calibró el CSI con la habitación vacía. La prueba duró unos 5 minutos, con la siguiente secuencia:

1. Habitación vacía (60 seg).
2. Persona caminando por la zona (60 seg).
3. Persona quieta fuera del campo de visión del PIR (80 seg).
4. Persona fuera de la habitación (60 seg).
5. Persona caminando nuevamente (60 seg).

En cada cambio de situación se marcó la presencia real desde la web, en los paneles de ambos sensores.

Los datos se procesaron igual que en la prueba con router, con la grilla temporal común de 500 ms. Se obtuvieron 532 instantes, de los cuales se evaluaron solo 364 para ambos sensores. Los instante eliminados (no usados para el procesamiento de datos) se deben a las transiciones (8 s antes y después de cada cambio de marca), es decir, como las marcas se hacen a mano, la persona puede empezar a entrar o salir unos segundos antes o después de marcar. Evaluar esos instantes contaría como error una demora del operador y no del sensor. Tambien, si en un instante algún sensor no había enviado datos en el último segundo, no se puede saber su estado actual, por lo que ese instante no se evalúa para ninguno de los dos.


<img width="2200" height="1237" alt="linea_de_tiempo_grilla_con_iphone" src="https://github.com/user-attachments/assets/24a588fd-408a-426f-8e59-628c0a58115d" />


| Situación | Real | PIR | CSI |
|---|---|---|---|
| Vacío | Ausente | 0/63 (0 %) | 54/63 (86 %) |
| Caminando | Presente | 70/70 (100 %) | 46/70 (66 %) |
| Sentado al costado del PIR | Presente | 7/118 (6 %) | 44/118 (37 %) |
| Afuera | Ausente | 0/76 (0 %) | 65/76 (86 %) |

<img width="1880" height="758" alt="matrices_confusion_grilla_con_iphone" src="https://github.com/user-attachments/assets/df81b2ee-5c25-430e-893b-7a7a49df7841" />




El CSI con el iPhone no distingue entre presencia y ausencia. Con la habitación vacía indicó presencia el 86 % del tiempo, y con la persona caminando, solo el 66 %. 
Se puede ver en la imagen de la linea de tiempo, como el indicador de movimiento queda inutilizado, la calibración fijó su umbral en 0,237, unas 6 veces más alto que con el router, y el indicador nunca lo alcanzó (osciló alrededor de 0,12), estuviera o no la persona. Todas las detecciones del CSI vinieron del indicador de forma, que oscila alrededor de su umbral (0,364) sin relación con la presencia real.
El PIR funcionó como siempre, detectó al caminar y no tuvo falsas alarmas, pero perdió a la persona sentada (6 %), porque estaba quieta y al costado de su campo de visión.

## 28/11 - Investigación de la causa del mal funcionamiento del CSI con el iPhone como punto de acceso

Para buscar una explicación al mal funcionamiento del CSI con el iPhone se consultó bibliografía sobre cómo influye el equipo emisor en el CSI medido. Keerativoranan et al. [1] muestran que el CSI que entrega una placa Wi-Fi comercial no describe solo el ambiente, sino un canal "efectivo" que incluye también la forma en que transmitió el emisor. Cuando el emisor tiene varias antenas, la manera en que reparte la señal entre ellas queda incorporada en el CSI que mide el receptor.
Por otro lado, Dong et al. [2] indican que los enlaces Wi-Fi reales adaptan su forma de transmitir paquete a paquete, por ejemplo cambiando la velocidad, y que paquetes de distinto tipo mantienen diferencias de amplitud aun después de normalizarlos.

La velocidad de cada paquete queda definida por su MCS (Modulation and Coding Scheme), un índice que indica con qué modulación y codificación se envió. A mayor MCS, mayor velocidad. El emisor lo elige y puede cambiarlo de un paquete a otro según la calidad del enlace.

Por otro lado, según las especificaciones de Apple [3], el iPhone dispone de dos antenas en la banda de 2,4 GHz. A partir de esto surgieron dos sospechas:

- El iPhone cambia constantemente su forma de transmitir (su velocidad y, posiblemente, el uso de sus antenas), y cada cambio modifica el canal efectivo que mide el ESP32, aunque la habitación no cambie. Esto explicaría las falsas detecciones con la habitación vacía.
- El router transmite de forma más consistente, por lo que el canal efectivo se mantiene estable y los cambios medidos se deben a la presencia de la persona.

Para verificar estas sospechas, se agregó un diagnóstico al firmware del ESP32 receptor (firmware/csi_router):
- En src/csi.cpp se modificó la función csiCallback, que se ejecuta cada vez que llega un paquete del punto de acceso. Además de copiar el bloque CSI, ahora lee los datos que el chip del ESP32 entrega junto con cada paquete. Estos son: el tamaño del bloque CSI, el estándar del paquete, si usa STBC y su MCS. También calcula la amplitud media de las 55 subportadoras. Con eso, agrupa los paquetes por tipo y cuenta cuántos llegan de cada uno.
- Se agregó la función printCsiSignatures, que cada 10 s imprime en el monitor serie un resumen: cuántos paquetes de cada tipo se recibieron y su amplitud media. Se declaró en include/csi.h y se llama desde src/main.cpp, junto con el resumen que el firmware ya mostraba.

*STBC (Space-Time Block Coding): técnica por la que el emisor envía la misma información por dos antenas, codificada de forma distinta, para hacer la transmisión más robusta. Solo puede usarla un emisor con al menos dos antenas. Cuando un paquete usa STBC, el ESP32 entrega un bloque CSI más largo, de 384 bytes en lugar de 256, porque incluye un campo de entrenamiento adicional. Por el contrario, si un paquete no usa STBC, no puede deducirse cuántas antenas utilizó el emisor. Por ejemplo, un emisor con dos antenas puede transmitir sin STBC usando una sola, o ambas con otras técnicas.

Con este diagnóstico se registraron los paquetes recibidos con la habitación vacía, primero con el iPhone y después con el router.

*Resultados con el iPhone*

<img width="1844" height="814" alt="monitor_iphone_1" src="https://github.com/user-attachments/assets/22b33e81-271d-4123-8ed1-ce1d4a7d78b8" />

<img width="1878" height="890" alt="monitor_iphone_2" src="https://github.com/user-attachments/assets/3f68a648-ff6d-4d9c-acd5-467dcbf366ae" />


Todos los paquetes del iPhone llegaron sin STBC (256 bytes), pero con velocidades mezcladas: MCS de 0 a 5, sin una que se mantuviera como dominante. La proporción de cada una fue cambiando con el tiempo, al principio predominaba MCS 0, luego MCS 2 y después MCS 3 y 4. Además, la amplitud media era distinta según la velocidad, es decir, una amplitud de entre 16 a 26 en los paquetes MCS 0, y entre 25 a 35 en los MCS 2.

*Resultados con el router*

<img width="783" height="443" alt="monitor_router_1" src="https://github.com/user-attachments/assets/6450921b-eeaa-400c-8f55-9f9b84aeae80" />


<img width="870" height="395" alt="monitor_router_2" src="https://github.com/user-attachments/assets/9a7df6d6-c197-4c5a-9110-acd6df9ad186" />


Todos los paquetes del router llegaron con el mismo formato (384 bytes, con STBC), lo que indica que el router también transmite con al menos dos antenas. Salvo en los primeros 10 s, mientras el router ajustaba su velocidad al conectarse, la mayoria de los paquetes llegó en MCS 7.

De este diagnóstico se desprende la principal diferencia entre ambos emisores, que es la consistencia con que transmiten. Ambos alternan entre distintas velocidades, y en ambos la amplitud media varía según la velocidad (MCS). Pero en el router entre el 96 % y el 99 % de los paquetes llegó en MCS 7, por lo que en cada ventana de 4 s del detector (unos 80 paquetes) solo hay 1 a 3 paquetes distintos, con un efecto despreciable. En el iPhone, en cambio, no hubo una velocidad dominante, sino que cada una representó entre el 10 % y el 65 % de los paquetes, y esa proporción fue cambiando con el tiempo. Además, sus paquetes no usan STBC, por lo que no puede saberse cómo utiliza sus dos antenas en cada transmisión.

Esta diferencia ayuda a explicar el comportamiento observado en la práctica. Con el iPhone, con la habitación vacía, el detector recibe una mezcla de paquetes transmitidos de distintas formas, y esa mezcla cambia minuto a minuto. Como el CSI medido incluye la forma en que transmite el emisor [1], y el detector no puede distinguir un cambio del emisor de un cambio real del canal [2], esas variaciones se interpretan como cambios en la habitación. Por eso:
- durante la calibración, el detector registró como "normal" una habitación vacía mucho más variable que con el router, esto se vio en como fijó umbrales mucho más altos (0,237 y 0,364, frente a 0,041 y 0,077), lo que dificulta luego detectar a una persona real en las pruebas.
- después de calibrar, la mezcla de paquetes siguió cambiando, y el perfil promedio se alejó del registrado como referencia. Así, el sistema indicó presencia el 86 % del tiempo con la habitación vacía.


Este análisis muestra una asociación entre la variación de la forma de transmitir y el mal funcionamiento del CSI, consistente con lo descrito en la bibliografía. No se aisló el efecto de cada factor por separado, ni se encontraron estudios específicos sobre el iPhone como punto de acceso para la medición de CSI.

*Referencias*

[1] N. Keerativoranan, A. Haniz, K. Saito y J. Takada, "Mitigation of CSI Temporal Phase Rotation with B2B Calibration Method for Fine-Grained Motion Detection Analysis on Commodity Wi-Fi Devices", Sensors, vol. 18, no. 11, art. 3795, 2018. https://doi.org/10.3390/s18113795

[2] G. Dong, K. Yang y M. Srivastava, "FuseFi: Combining Irregularly Sampled CSI from Diverse Communication Packets and Frequency Bands for Wi-Fi Sensing", preprint, arXiv:2512.22143. https://arxiv.org/abs/2512.22143

[3] Apple, "Especificaciones de Wi-Fi de los dispositivos Apple", Guía de implementación de plataformas de Apple. https://support.apple.com/guide/deployment/dep268652e6c/web


## 29/11 — Cruce de tablas en el backend

Para sacar provecho de la elección de uso de una base de datos relacional como SQLite, se penso en que el sistema no solo registre muestras, sino que también relacione en todo momento qué detectó cada sensor con lo que realmente estaba pasando en la habitación (uso de marcas de presencia / no presencia) y con la calibración vigente del CSI. Esa información se guarda en tablas separadas, y el backend las cruza mediante consultas SQL. 

Para esta implementación, intervienen las tablas:

- telemetry: almacena cada muestra recibida de los sensores, con su hora de llegada, el sensor, si detectó presencia y, en el CSI, los indicadores (de movimiento y de forma). También indica a qué calibración y a qué ejecución del backend pertenece.
- observations: las marcas de presencia real cargadas desde la web, con el sensor, la situación observada (presente, ausente o fin de observación), la hora y el ambiente.
- csi_calibration_events: cada calibración del CSI, con su inicio, fin, resultado, umbrales obtenidos y cantidad de paquetes utilizados.

Para cruzar estas tablas, se define una vista SQL en el backend, evaluated_samples, que combina las tres tablas. Para cada muestra de telemetry, busca en observations la última marca del mismo sensor y de la misma ejecución registrada antes de la hora de la muestra, y la toma como la presencia real en ese momento. Con eso clasifica la muestra como correcta, falso positivo (detectó presencia sin nadie) o falso negativo (no detectó a alguien presente). En el caso del CSI, además, cruza con csi_calibration_events, esto solo evalúa las muestras tomadas con el detector calibrado y las marcas hechas después de terminar esa calibración, para no mezclar resultados de calibraciones distintas.

El resultado del cruce se consulta desde la web, en las páginas del Caso 2 (CSI) y del Caso 3 (PIR + CSI), en la sección desplegable "Análisis de observaciones" de cada sensor. Filtrada por el ambiente de la prueba, muestra:
- las últimas marcas de presencia real registradas;
- las últimas muestras evaluadas, con lo observado, lo que detectó el sensor y su clasificación (coincide, falso positivo o falso negativo);
- una tabla de evaluación por calibración del CSI: para cada calibración, su inicio, fin, estado y paquetes utilizados, junto con la cantidad de muestras evaluadas y de falsos positivos y negativos obtenidos con ella.

Este cruce no se utiliza para comparar el PIR con el CSI, ya que como se vio anteriormente, cada método tiene su propio ritmo de muestreo y sus tiempos internos. Pero sirve para verificar durante la prueba el comportamiento de cada sensor por separado (por ejemplo, detectar un CSI con falsas alarmas y recalibrarlo en el momento) y comparar distintas calibraciones de un mismo sensor, que sí comparten el mismo funcionamiento. 

Con este cruce de tablas se puede justificar mejor la elección de SQLite, una base de datos relacional que nos permite almcaenar toda la información en un único archivo local, sin necesidad de instalar ni mantener un servidor de base de datos, lo que se ajusta a la escala de un sistema de laboratorio como este.

## 30/11 — Medición de latencia de comunicación

La latencia de comunicación es el tiempo que tarda un dato en viajar desde el ESP32 hasta el backend, pasando por el router Wi-Fi y el broker MQTT. Para medirla se necesitan la hora de envio, en el ESP32, y la de llegada, en el backend. Como cada ESP32 tiene su propio reloj, que no está sincronizado con el de la PC, primero hubo que llevar todos los equipos a una misma referencia de tiempo.

Para eso se usó NTP (Network Time Protocol), un protocolo para sincronizar relojes a través de la red. La PC donde corren el broker y el backend se configuró como servidor de hora, se activó el servicio de hora de Windows para que responda consultas de otros equipos, se le indicó que use su propio reloj como referencia (suponiendo que la red del router que se va a utilizar no tiene acceso a internet) y se habilitó en el firewall el puerto que utiliza NTP.

En los firmwares de ambos ESP32 (PIR y CSI) se agregó la sincronización. Al conectarse al Wi-Fi, cada placa consulta la hora a la PC y vuelve a hacerlo cada 5 minutos para corregir el desvío de su reloj. A partir de ahí, cada mensaje que publica incluye un campo nuevo con la hora de envío en milisegundos. Mientras el reloj no está sincronizado, los mensajes se envían sin ese campo.

En el backend, al recibir cada mensaje, se calcula la latencia como la hora de llegada menos la hora de envío. Como ambas horas provienen del mismo reloj de referencia, la diferencia corresponde al tiempo de viaje del dato. Si el mensaje no trae la hora de envío, o la diferencia es mayor a 10 s (lo que indicaría un reloj sin sincronizar), no se calcula la latencia. El valor obtenido se guarda junto con cada muestra en la base de datos y se muestra en la web.

La precisión de la medición depende de la sincronización por Wi-Fi, que tiene un error de algunos milisegundos. Es pequeño frente a las latencias medidas, del orden de 100 ms.

Archivos modificados:

- firmware/pir/src/network.cpp y firmware/csi_router/src/network.cpp: Acá se agreo la sincronización por NTP de cada ESP32 al conectarse al Wi-Fi (y se repite cada 5 min).
- firmware/pir/include/config.h y firmware/csi_router/include/config.h: Se agregó NTP_SERVER, que usa la misma dirección que MQTT_HOST (la PC del backend).
- backend/app/schemas/telemetry.py: Ahora	los mensajes aceptan el campo opcional sent_at_ms.
- backend/app/telemetry.py:	Si el mensaje trae sent_at_ms, calcula la latencia como hora de llegada menos hora de envío. Si no lo trae, o la diferencia supera los 10 s (reloj sin sincronizar), queda como antes.

## 30/11 — Pruebas con otro ruter de la cátedra

En el dia de la fecha, nos entregaron otro ruter para que probemos como funciona la detección por CSI. La idea es que, si funciona, poder hacer la demo final con este ruter en el aula.

<img width="600" height="532" alt="router" src="https://github.com/user-attachments/assets/c23ce52a-5337-406f-aef4-0e30fc45423a" />

Para evitar problemas durante las pruebas, buscamos una hoja de datos del ruter para verificar que cumpla con las especificaciones que necesitamos:

| Tenda N301|
|---------|
| https://static.tenda.com.cn/tdeweb/download/N301/N301%20Datasheet.pdf |

De esta datasheet podemos sacar que el router cumple el estándar IEEE 802.11n, que como ya investigamos previamente, es la norma que define la comunicación Wi-Fi. A diferencia de la versión anterior, 802.11g (como la del router TP-Link que nos habian dado la primera vez), los paquetes 802.11n incluyen el campo de entrenamiento HT-LTF, del que se obtienen las subportadoras utilizadas por el algoritmo. Además, el router opera en la banda de 2,4 GHz, la única compatible con el ESP32.

Lo que no se puede saber de antemano es si este router transmite de forma consistente, como el router con el que estuvimos haciendo pruebas anteriormente, o si mezcla velocidades como el iPhone. Para saberlo, primero ejecutamos la misma prueba que hicimos sobre el iPhone. Cargamos los datos del router y la IP de host en config.h, flasheamos la ESP y abrimos el serial monitor para poder observar los MCS de los paquetes:

<img width="836" height="319" alt="serial_monitor" src="https://github.com/user-attachments/assets/93c672ac-d9f6-4392-bd58-81a903c15d84" />

En la salida del monitor serie se observa que todos los paquetes recibidos tienen el mismo formato (384 bytes, con STBC), lo que indica que transmite con al menos dos antenas y siempre de la misma manera. Además, casi todos llegaron en MCS 7, en cada ventana de 10 s se registraron entre 252 y 258 paquetes con esa velocidad, y solo ocasionalmente un paquete aislado en MCS 6. Se recibieron unos 25 paquetes por segundo. Este comportamiento es similar al del router utilizado en las pruebas anteriores, y opuesto al del iPhone, que alternaba constantemente entre velocidades de MCS 0 a 5. Por lo que, se espera que el CSI funcione correctamente con este router.

## 30/11 — Resultados de las pruebas con el nuevo ruter

Se repitió la prueba conjunta de PIR y CSI con el router de la cátedra, con la misma secuencia de situaciones. Primero habitación vacía, despues persona caminando, persona sentada fuera del campo de visión del PIR y habitación vacía nuevamente. Los datos se procesaron con la misma grilla común de 500 ms, sobre 347 instantes evaluados para ambos sensores.

<img width="1880" height="733" alt="matrices_confusion_grilla" src="https://github.com/user-attachments/assets/206cb51e-9351-4f35-9070-99f2ee29274b" />

<img width="2200" height="1237" alt="linea_de_tiempo_grilla" src="https://github.com/user-attachments/assets/5384cebd-5b75-4783-8c41-061258684198" />

Los resultados fueron muy similares a los obtenidos con el router utilizado en las pruebas anteriores. El CSI detectó a la persona el 100 % del tiempo, incluso sentada fuera del campo de visión del PIR, donde el PIR solo la detectó el 25 % del tiempo, y prácticamente no tuvo falsas alarmas con la habitación vacía. En la línea de tiempo se observa, como antes, que con la persona quieta el indicador de movimiento se acerca a su umbral y es el indicador de forma el que sostiene la detección.

Estos resultados confirman que, con un emisor que transmite de forma estable, el método CSI funciona de manera consistente con distintos routers. El router de la cátedra será el utilizado en la demo final.


# Resultado obtenido en la medición de latencia:

En esta última prueba, se midió por primera vez la latencia en ambos métodos. Se analizaron dos tipos de latencia, que miden cosas distintas.

- Latencia de detección: Es el tiempo que tarda cada método en reflejar la entrada o la salida de una persona. Se calculó con las horas originales de la base de datos, desde la marca manual hasta el cambio de estado de cada sensor. En esta prueba hubo una sola entrada y una sola salida, por lo que los valores obtenidos son de referencia y podrian cambiar si la configuración y ubicacion de los elementos de hardware se disponen de otra manera en la habitación:

--> Entrada: La detección del CSI comenzó entre 1 y 2 s después que la del PIR, en coincidencia con las pruebas anteriores, en las que la persona ingresó a la habitación por la linea de visión del PIR.

--> Salida: el PIR indicó ausencia 6,7 s antes que el CSI.


En la prueba anterior, había ocurrido lo contrario en en la salida, es decir que el PIR indicaba ausencia despues del CSI.

- Latencia de comunicación: Es el tiempo que tarda cada mensaje en viajar desde el ESP32 hasta el backend, medido con los relojes sincronizados por NTP.

  <img width="2200" height="782" alt="latencia_comunicacion_con_mediana" src="https://github.com/user-attachments/assets/a7bd7385-7b6a-4614-b620-b35b33275e3a" />

La mayoría de los mensajes llegó al backend entre unos 30 y 300 ms después de ser enviados 

Se calculó la mediana en ambos casos usando todos los mensajes de la prueba, 2995 del PIR y 6305 del CSI,. La mediana indica que el 50 % de los datos queda por debajo y el 50 % por encima de ese valor.

## 5/12 — Intento de prueba con un router antiguo (TP‑Link TL‑WA5110G)

Para descartar por completo al primer router que nos dio la cátedra (TP-Link), se intentó configurar como segundo punto de acceso y lograr recibir paquetes CSI para ver qué tipo de paquetes recibia el ESP32 y con qué MCS, en el monitor serial.

Intentos realizados:

- Búsqueda de su red Wi‑Fi: con el router encendido, se listaron desde la PC las redes cercanas (netsh wlan show networks mode=bssid). Se detectaron 32 redes, pero ninguna correspondía a la MAC del equipo indicada en la etiqueta, ni usaba el estándar 802.11g. Prueba fallida.
- Conexión al router de la casa: se conectó el TP‑Link por cable a un puerto LAN del router del departamento, alimentado con su fuente. La luz del puerto LAN se encendió, pero la dirección escrita a mano sobre el equipo (192.168.0.100) no respondió al ping ("Host de destino inaccesible"). Para llegar a la dirección de fábrica (192.168.1.254), se le agregó a la PC una segunda dirección del mismo rango (192.168.1.50). Tampoco hubo respuesta. Prueba fallida.
- La tabla de equipos detectados por la PC (arp -a) solo mostró el router de la casa;
- Por último, se reseteó el TP‑Link y se lo conectó por cable directo a una notebook con puerto de red. Nuevamente, no respondió al ping de su dirección de fábricas, ni se pudo abrir su página de configuración.


No se pudo acceder al equipo de ninguna forma, así que se descartó por completo la prueba con este router. De todas formas, según la hoja de datos del fabricante, el equipo no serviría para este proyecto ya que es un punto de acceso que solo soporta los estándares IEEE 802.11g e IEEE 802.11b. No soporta 802.11n, la norma que agrega el campo HT‑LTF y los índices MCS. El detector del Caso 2 usa justamente las 55 subportadoras del HT‑LTF, que un router 802.11g no transmite. Por eso, para el CSI se necesita un router que soporte al menos 802.11n, como el router del departamento o el Tenda N301 usados en las pruebas. 


Fuentes:

TP‑Link, Hoja de datos TL‑WA5110G V2 (ES): https://static.tp-link.com/resources/document/TL-WA5110G_V2_Datasheet_ES.pdf
