// Print CAN frames (ESP32 TWAI)
// Receives CAN frames and prints each frame's ID and data bytes. Uses the ESP32's built-in TWAI (CAN) controller.
// Board: ESP32 (esp32:esp32:esp32). The unit's CAN_TX goes to GPIO 5 and its CAN_RX to GPIO 4 in this sketch;
// those pins are a choice, change them in the code. Power the unit from 5V and GND.
// The bus speed here is 500 kbit/s. Every other node on the bus must use the same speed.
// Note: the unit's CAN_TX/CAN_RX are logic-level signals from the transceiver. The docs do not give their level,
// so check the level with a meter before you connect them to a 3.3 V board.
#include "driver/twai.h"

void setup() {
  Serial.begin(115200);
  twai_general_config_t g_config = TWAI_GENERAL_CONFIG_DEFAULT(GPIO_NUM_5, GPIO_NUM_4, TWAI_MODE_NORMAL);
  twai_timing_config_t t_config = TWAI_TIMING_CONFIG_500KBITS();
  twai_filter_config_t f_config = TWAI_FILTER_CONFIG_ACCEPT_ALL();
  if (twai_driver_install(&g_config, &t_config, &f_config) != ESP_OK) {
    Serial.println("driver install failed");
    while (1) delay(1000);
  }
  if (twai_start() != ESP_OK) {
    Serial.println("start failed");
    while (1) delay(1000);
  }
  Serial.println("CAN listening at 500 kbit/s");
}

void loop() {
  twai_message_t msg;
  if (twai_receive(&msg, pdMS_TO_TICKS(1000)) == ESP_OK) {
    Serial.print("id 0x");
    Serial.print(msg.identifier, HEX);
    Serial.print("  len ");
    Serial.print(msg.data_length_code);
    Serial.print("  data");
    for (int i = 0; i < msg.data_length_code; i++) {
      Serial.print(" ");
      if (msg.data[i] < 16) Serial.print("0");
      Serial.print(msg.data[i], HEX);
    }
    Serial.println();
  }
}
