// Deep-sleep temperature logger: wake, read a TMP36 on GPIO34, print, and sleep again.
// Wiring: TMP36 VS to 3V3, VOUT to GPIO34, GND to GND.
// The TMP36 gives 500 mV at 0 C and 10 mV per degree.
#include "esp_sleep.h"

const int TMP36_PIN = 34;
const int SLEEP_SECONDS = 10;
RTC_DATA_ATTR int bootCount = 0;   // kept in RTC memory across deep sleep

float readCelsius() {
  long sumMv = 0;
  for (int i = 0; i < 16; i++) {
    sumMv += analogReadMilliVolts(TMP36_PIN);
    delay(2);
  }
  float mv = sumMv / 16.0;
  return (mv - 500.0) / 10.0;
}

void setup() {
  Serial.begin(115200);
  delay(100);
  bootCount++;

  float c = readCelsius();
  Serial.printf("Boot %d: %.1f C\n", bootCount, c);
  Serial.flush();

  esp_sleep_enable_timer_wakeup((uint64_t)SLEEP_SECONDS * 1000000ULL);
  esp_deep_sleep_start();
}

void loop() {
  // Never reached: setup() ends in deep sleep, and the board restarts from setup() on wake-up.
}
