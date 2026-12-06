#pragma once

#include <stdint.h>

constexpr uint8_t PIR_PIN = 27;
constexpr unsigned long SAMPLE_INTERVAL_MS = 100; //antes era 500ms, se modifica a 100 para igualarlo al del csi.
constexpr unsigned long RECONNECT_INTERVAL_MS = 5000;

//constexpr char WIFI_SSID[] = "iPhone de Emiliano"; //escirbir iPhone (i minus, P mayus, sino no funciona)
//constexpr char WIFI_PASSWORD[] = "playaunion1";
//constexpr char MQTT_HOST[] = "172.20.10.2";

//router depto emi:
//constexpr char WIFI_SSID[] = "Personal-590-2.4GHz"; 
//constexpr char WIFI_PASSWORD[] = "EE0E473590";
//constexpr char MQTT_HOST[] = "192.168.0.4";
//---------------------------------------------

//router de prueba de la catedra:
constexpr char WIFI_SSID[] = "Tenda_1DB960"; 
constexpr char WIFI_PASSWORD[] = "7TFDYaKA";
constexpr char MQTT_HOST[] = "192.168.0.103";
//---------------------------------------------
constexpr uint16_t MQTT_PORT = 1883;
constexpr char MQTT_TOPIC[] = "sensores/pir/presencia";

// Disponibilidad de esta placa, independiente de las muestras.
constexpr char MQTT_STATUS_TOPIC[] = "sensores/pir/estado_esp32";
constexpr uint16_t MQTT_KEEPALIVE_SECONDS = 15;

// Servidor de hora (NTP) para medir la latencia de cada mensaje: la PC donde corren el broker y el
// backend, configurada como servidor de hora. Es la misma direccion que MQTT_HOST.
constexpr const char *NTP_SERVER = MQTT_HOST;
constexpr uint32_t NTP_SYNC_INTERVAL_MS = 5 * 60 * 1000;  // resincroniza el reloj cada 5 min
