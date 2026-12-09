// Captura de CSI y cálculo de amplitudes.
//
// El chip Wi-Fi llama a csiCallback por cada paquete recibido. El callback corre en la tarea
// Wi-Fi, así que solo copia el bloque HT-LTF a una cola; loop() calcula las amplitudes y publica.
//
// Formato del buffer (ESP-IDF v4.4, "Wi-Fi Channel State Information"): cada subportadora ocupa
// 2 bytes [imaginaria, real]. Con canal de 20 MHz, el bloque LLTF va en los bytes 0..127 y el
// HT-LTF en los bytes 128..255, con las subportadoras en el orden 0..31, -32..-1.
#include "csi.h"

#include <Arduino.h>
#include <WiFi.h>
#include <math.h>
#include <string.h>

#include "esp_wifi.h"
#include "ping/ping_sock.h"

namespace {

constexpr size_t HTLTF_OFFSET = 128;
constexpr size_t BLOCK_BYTES = 128;  // 64 subportadoras x 2 bytes
constexpr int QUEUE_LENGTH = 16;

struct CsiBlock {
  int8_t data[BLOCK_BYTES];
};

QueueHandle_t queue = nullptr;
uint8_t router[6] = {0};
volatile uint32_t received = 0;
volatile uint32_t dropped = 0;
volatile uint32_t withoutHtLtf = 0;

// Posición en el bloque de cada subportadora usada, ordenadas de k = -28 a k = 28.
int positions[CSI_SUBCARRIERS];

void buildPositions() {
  size_t index = 0;
  for (int k = -28; k <= 28; k++) {
    if (k == 0 || k == 1) continue;  // k = 0 no lleva señal (DC); k = 1 se descarta como en el análisis
    positions[index++] = k >= 0 ? k : 64 + k;
  }
}

// --- Filtro por tipo de paquete ---
// 0 / -1 = aceptar cualquiera. Ajustar después de ver el diagnóstico del monitor serie.
constexpr uint16_t REQUIRED_LEN = 0;   // largo del CSI: 256 (sin STBC) o 384 (con STBC)
constexpr int REQUIRED_STBC = -1;      // 0 = sin STBC, 1 = con STBC

constexpr int MIN_MCS = 0;   // aceptar solo paquetes con MCS entre MIN_MCS y MAX_MCS
constexpr int MAX_MCS = 7;

// Diagnóstico: cantidad de paquetes y amplitud media por tipo (largo, modo, STBC, MCS).
struct Signature {
  uint32_t key;
  uint32_t count;
  float ampSum;
};
portMUX_TYPE statsMux = portMUX_INITIALIZER_UNLOCKED;
Signature signatures[8];
uint32_t filteredOut = 0;

uint32_t signatureKey(const wifi_csi_info_t *info) {
  return ((uint32_t)info->len << 16) | ((uint32_t)info->rx_ctrl.sig_mode << 12) |
         ((uint32_t)info->rx_ctrl.stbc << 8) | (uint32_t)info->rx_ctrl.mcs;
}

void countSignature(uint32_t key, float meanAmp) {
  for (Signature &s : signatures) {
    if (s.count == 0 || s.key == key) {
      s.key = key;
      s.count++;
      s.ampSum += meanAmp;
      return;
    }
  }
}

void csiCallback(void *, wifi_csi_info_t *info) {
  if (!info || !info->buf || memcmp(info->mac, router, 6) != 0) return;  // solo paquetes del router
  received++;
  if (info->len < HTLTF_OFFSET + BLOCK_BYTES) {
    withoutHtLtf++;
    return;
  }
  const int8_t *htltf = info->buf + HTLTF_OFFSET;
  float sum = 0;
  for (size_t i = 0; i < CSI_SUBCARRIERS; i++) {
    const int imag = htltf[2 * positions[i]];
    const int real = htltf[2 * positions[i] + 1];
    sum += sqrtf((float)(real * real + imag * imag));
  }
  const uint32_t key = signatureKey(info);
  const float meanAmp = sum / CSI_SUBCARRIERS;
  const bool rejected = (REQUIRED_LEN && info->len != REQUIRED_LEN) ||
                        (REQUIRED_STBC >= 0 && info->rx_ctrl.stbc != REQUIRED_STBC) ||
                        info->rx_ctrl.mcs < MIN_MCS || info->rx_ctrl.mcs > MAX_MCS;
  portENTER_CRITICAL(&statsMux);
  countSignature(key, meanAmp);
  if (rejected) filteredOut++;
  portEXIT_CRITICAL(&statsMux);
  if (rejected) return;
  CsiBlock block;
  memcpy(block.data, htltf, BLOCK_BYTES);
  if (xQueueSend(queue, &block, 0) != pdTRUE) dropped++;
}

}  // namespace

bool startCsi(const uint8_t *routerMac) {
  memcpy(router, routerMac, 6);
  buildPositions();
  if (!queue) queue = xQueueCreate(QUEUE_LENGTH, sizeof(CsiBlock));
  if (!queue) return false;

  wifi_csi_config_t config;
  memset(&config, 0, sizeof(config));
  config.lltf_en = true;
  config.htltf_en = true;
  config.stbc_htltf2_en = true;
  config.ltf_merge_en = true;
  config.channel_filter_en = false;  // datos sin suavizar entre subportadoras
  config.manu_scale = false;

  return esp_wifi_set_csi_config(&config) == ESP_OK &&
         esp_wifi_set_csi_rx_cb(csiCallback, nullptr) == ESP_OK &&
         esp_wifi_set_csi(true) == ESP_OK;
}

bool startPingToGateway(uint32_t intervalMs) {
  const IPAddress gateway = WiFi.gatewayIP();
  esp_ping_config_t config;
  memset(&config, 0, sizeof(config));
  config.count = ESP_PING_COUNT_INFINITE;
  config.interval_ms = intervalMs;
  config.timeout_ms = 1000;
  config.data_size = 1;
  config.ttl = 64;
  IP_ADDR4(&config.target_addr, gateway[0], gateway[1], gateway[2], gateway[3]);
  config.task_stack_size = 4096;
  config.task_prio = 2;

  esp_ping_callbacks_t callbacks;
  memset(&callbacks, 0, sizeof(callbacks));  // no hace falta procesar las respuestas
  esp_ping_handle_t ping;
  return esp_ping_new_session(&config, &callbacks, &ping) == ESP_OK && esp_ping_start(ping) == ESP_OK;
}

bool takeCsiAmplitudes(float *amplitudes) {
  CsiBlock block;
  if (!queue || xQueueReceive(queue, &block, 0) != pdTRUE) return false;
  for (size_t i = 0; i < CSI_SUBCARRIERS; i++) {
    const int imag = block.data[2 * positions[i]];
    const int real = block.data[2 * positions[i] + 1];
    amplitudes[i] = sqrtf((float)(real * real + imag * imag));
  }
  return true;
}

CsiStats csiStats() {
  return {received, dropped, withoutHtLtf};
}

void printCsiSignatures() {
  Signature snapshot[8];
  portENTER_CRITICAL(&statsMux);
  memcpy(snapshot, signatures, sizeof(snapshot));
  memset(signatures, 0, sizeof(signatures));
  const uint32_t discarded = filteredOut;
  filteredOut = 0;
  portEXIT_CRITICAL(&statsMux);

  Serial.printf("  Tipos de paquete (ultimos 10 s) | descartados por filtro: %lu\n", (unsigned long)discarded);
  for (const Signature &s : snapshot) {
    if (s.count == 0) continue;
    Serial.printf("    largo %3lu | modo %lu | STBC %lu | MCS %2lu -> %4lu paquetes, amplitud media %.1f\n",
                  (unsigned long)(s.key >> 16), (unsigned long)((s.key >> 12) & 0xF),
                  (unsigned long)((s.key >> 8) & 0xF), (unsigned long)(s.key & 0xFF),
                  (unsigned long)s.count, s.ampSum / s.count);
  }
}
