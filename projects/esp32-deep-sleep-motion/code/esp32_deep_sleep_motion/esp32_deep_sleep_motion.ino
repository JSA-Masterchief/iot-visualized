// Deep sleep until motion, on an ESP32 DevKitM-1.
// PIR OUT on GPIO32 (an RTC pin, used as the wake source, HIGH = motion).
// LED on GPIO25.

#include "esp_sleep.h"

const gpio_num_t PIR_PIN = GPIO_NUM_32;
const int LED_PIN = 25;
const unsigned long AWAKE_MS = 5000;

RTC_DATA_ATTR int wakeCount = 0;     // kept through deep sleep

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  wakeCount++;

  esp_sleep_wakeup_cause_t cause = esp_sleep_get_wakeup_cause();
  if (cause == ESP_SLEEP_WAKEUP_EXT0) {
    Serial.printf("Motion wake number %d\n", wakeCount);
  } else {
    Serial.println("Power-on start");
  }

  // Flash the LED while awake.
  unsigned long start = millis();
  while (millis() - start < AWAKE_MS) {
    digitalWrite(LED_PIN, HIGH);
    delay(250);
    digitalWrite(LED_PIN, LOW);
    delay(250);
  }

  // Wake when the PIR goes HIGH. Wait for it to fall LOW first, so an
  // ongoing motion does not wake the board straight back up.
  while (digitalRead(PIR_PIN) == HIGH) delay(100);

  Serial.println("Going to sleep");
  Serial.flush();
  esp_sleep_enable_ext0_wakeup(PIR_PIN, 1);
  esp_deep_sleep_start();
}

void loop() {
  // Not reached: setup() ends in deep sleep.
}
