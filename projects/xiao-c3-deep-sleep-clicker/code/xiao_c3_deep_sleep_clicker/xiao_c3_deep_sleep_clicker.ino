// Deep sleep click counter on a XIAO ESP32-C3.
// Button between D2 (GPIO4) and GND, LED on D3 (GPIO5) through 220 Ohm.
// RTC_DATA_ATTR keeps the count across deep sleep. The button wakes the chip on a LOW level.
#include "esp_sleep.h"

const int BUTTON_GPIO = 4;     // D2 on the XIAO ESP32-C3
const int LED_PIN = D3;
const unsigned long STAY_AWAKE_MS = 5000;

RTC_DATA_ATTR int clicks = 0;  // survives deep sleep (but not a power cut)

void blink(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(LED_PIN, HIGH);
    delay(120);
    digitalWrite(LED_PIN, LOW);
    delay(120);
  }
}

void setup() {
  Serial.begin(115200);
  delay(200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_GPIO, INPUT_PULLUP);

  esp_sleep_wakeup_cause_t cause = esp_sleep_get_wakeup_cause();
  if (cause == ESP_SLEEP_WAKEUP_GPIO) {
    while (digitalRead(BUTTON_GPIO) == LOW) delay(10);    // wait for the release: the waking press counts once
    clicks++;
    Serial.print("woken by the button, count ");
    Serial.println(clicks);
    blink(2);
  } else {
    Serial.println("power-up or reset");
  }

  unsigned long started = millis();
  while (millis() - started < STAY_AWAKE_MS) {     // stay awake for a few presses in a row
    if (digitalRead(BUTTON_GPIO) == LOW) {
      while (digitalRead(BUTTON_GPIO) == LOW) delay(10);   // wait for the release
      clicks++;
      Serial.print("count "); Serial.println(clicks);
      blink(1);
      started = millis();                                  // another five seconds from this press
    }
    delay(10);
  }

  Serial.println("going to deep sleep; press the button to wake");
  Serial.flush();
  while (digitalRead(BUTTON_GPIO) == LOW) delay(10);      // do not sleep while the button is held
  esp_deep_sleep_enable_gpio_wakeup(1ULL << BUTTON_GPIO, ESP_GPIO_WAKEUP_GPIO_LOW);
  esp_deep_sleep_start();
}

void loop() {
  // never reached: the chip restarts from setup() after each deep sleep
}
