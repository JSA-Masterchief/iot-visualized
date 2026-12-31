// Atomic CAN Base: sends and reads one CAN frame with the ESP32 TWAI driver (built into the ESP-IDF core).
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
#include "driver/twai.h"

// Set these to the Atom host's pins for CAN_TX and CAN_RX (from the docs host table). 500 kbps is an example rate.
#define CAN_TX_PIN 21
#define CAN_RX_PIN 22

void setup() {
  Serial.begin(115200);
  twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT((gpio_num_t)CAN_TX_PIN, (gpio_num_t)CAN_RX_PIN, TWAI_MODE_NORMAL);
  twai_timing_config_t t = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  twai_driver_install(&g, &t, &f);
  twai_start();
}

void loop() {
  twai_message_t msg;
  msg.identifier = 0x123;
  msg.data_length_code = 2;
  msg.data[0] = 0xAB;
  msg.data[1] = 0xCD;
  twai_transmit(&msg, pdMS_TO_TICKS(100));
  if (twai_receive(&msg, pdMS_TO_TICKS(100)) == ESP_OK) {
    Serial.printf("rx id 0x%X len %d\n", msg.identifier, msg.data_length_code);
  }
  delay(1000);
}
