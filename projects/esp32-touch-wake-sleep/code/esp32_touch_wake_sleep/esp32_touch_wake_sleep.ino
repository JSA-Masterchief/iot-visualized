// Touch-wake deep sleep on an ESP32 DevKitC.
// Touch pad on GPIO4 (touch channel T0). LED on GPIO25.
// The board sleeps after five seconds awake and wakes when the pad is touched.

#include "esp_sleep.h"

const int TOUCH_PIN = 4;             // T0
const int LED_PIN = 25;
const uint16_t TOUCH_THRESHOLD = 30; // touched values fall below this (calibrate)

RTC_DATA_ATTR int bootCount = 0;     // kept through deep sleep

void blink(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(150);
    digitalWrite(LED_PIN, LOW);
    delay(150);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  bootCount++;

  esp_sleep_wakeup_cause_t cause = esp_sleep_get_wakeup_cause();
  if (cause == ESP_SLEEP_WAKEUP_TOUCHPAD) {
    Serial.println("Woke up from a touch");
    blink(3);
  } else {
    Serial.println("Fresh start");
  }

  // Show the touch value so you can pick a threshold.
  Serial.print("Touch value now: ");
  Serial.println(touchRead(TOUCH_PIN));

  delay(5000);                       // stay awake for five seconds
  Serial.print("Going to sleep, boot number ");
  Serial.println(bootCount);
  Serial.flush();

  touchSleepWakeUpEnable(TOUCH_PIN, TOUCH_THRESHOLD);
  esp_deep_sleep_start();
}

void loop() {
  // Not reached: setup() ends in deep sleep.
}
