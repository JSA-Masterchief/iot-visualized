// Send one CAN frame a second through the CAN Pal on an ESP32 (its TWAI peripheral). Needs a second node on the bus, or
// the frame will not be acknowledged. Wiring: Vcc -> 3V3, GND -> GND, TX -> GPIO 5, RX -> GPIO 4, CANH / CANL to the bus.

#include "driver/twai.h"

void setup() {
  Serial.begin(115200);
  twai_general_config_t g = TWAI_GENERAL_CONFIG_DEFAULT(GPIO_NUM_5, GPIO_NUM_4, TWAI_MODE_NORMAL);
  twai_timing_config_t t = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config_t f = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  if (twai_driver_install(&g, &t, &f) != ESP_OK || twai_start() != ESP_OK) {
    Serial.println("CAN driver did not start");
    while (true) delay(1000);
  }
}

void loop() {
  twai_message_t m = {};
  m.identifier = 0x123;
  m.data_length_code = 2;
  m.data[0] = 0xCA;
  m.data[1] = 0xFE;
  if (twai_transmit(&m, pdMS_TO_TICKS(100)) == ESP_OK) Serial.println("frame sent");
  else Serial.println("no ack: is another node on the bus?");
  delay(1000);
}
