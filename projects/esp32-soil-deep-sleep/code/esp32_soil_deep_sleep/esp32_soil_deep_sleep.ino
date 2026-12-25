// Soil check with deep sleep: read a capacitive soil sensor on GPIO32 once a minute, then sleep.
// Wiring: sensor VCC to 3V3, GND to GND, signal to GPIO32 (ADC1, so it works with Wi-Fi off).
#include "esp_sleep.h"

const int SOIL_PIN = 32;
const int SLEEP_SECONDS = 60;

int averageMillivolts() {
  long sum = 0;
  for (int i = 0; i < 16; i++) {
    sum += analogReadMilliVolts(SOIL_PIN);
    delay(5);
  }
  return sum / 16;
}

void setup() {
  Serial.begin(115200);
  delay(200);

  int mv = averageMillivolts();
  Serial.printf("Soil signal: %d mV\n", mv);
  Serial.flush();

  esp_sleep_enable_timer_wakeup((uint64_t)SLEEP_SECONDS * 1000000ULL);
  esp_deep_sleep_start();
}

void loop() {
  // Never reached: the board sleeps at the end of setup() and restarts from setup() on wake-up.
}
