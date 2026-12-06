#pragma once

#include <stdint.h>

//celular emi:
//constexpr char WIFI_SSID[] = "iPhone de Emiliano"; //escirbir iPhone (i minus, P mayus, sino no funciona)
//constexpr char WIFI_PASSWORD[] = "playaunion1";
//constexpr char MQTT_HOST[] = "172.20.10.2";
//---------------------------------------------

//router depto emi:
//constexpr char WIFI_SSID[] = "Personal-590-2.4GHz"; 
//constexpr char WIFI_PASSWORD[] = "EE0E473590";
//constexpr char MQTT_HOST[] = "192.168.0.4";
//---------------------------------------------

//router de prueba de la catedra:
constexpr char WIFI_SSID[] = "Tenda_1DB960"; 
constexpr char WIFI_PASSWORD[] = "7TFDYaKA";
constexpr char MQTT_HOST[] = "192.168.0.101";
//---------------------------------------------
constexpr uint16_t MQTT_PORT = 1883;
constexpr char MQTT_TOPIC[] = "sensores/csi/amplitudes";

// Ping al router para que responda paquetes de forma constante: cada respuesta genera un paquete CSI.
constexpr uint32_t PING_INTERVAL_MS = 100;  // 10 paquetes por segundo
constexpr unsigned long RECONNECT_INTERVAL_MS = 5000;

// Disponibilidad de esta placa, independiente de las muestras.
constexpr char MQTT_STATUS_TOPIC[] = "sensores/csi/estado_esp32";
constexpr uint16_t MQTT_KEEPALIVE_SECONDS = 15;

// Servidor de hora (NTP) para medir la latencia de cada mensaje: la PC donde corren el broker y el
// backend, configurada como servidor de hora. Es la misma direccion que MQTT_HOST.
constexpr const char *NTP_SERVER = MQTT_HOST;
constexpr uint32_t NTP_SYNC_INTERVAL_MS = 5 * 60 * 1000;  // resincroniza el reloj cada 5 min
