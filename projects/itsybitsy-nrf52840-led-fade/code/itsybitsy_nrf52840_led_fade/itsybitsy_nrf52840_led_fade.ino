#include <Adafruit_TinyUSB.h>  // brings in the USB serial (Serial) that the core links against

// PWM LED fade on the Adafruit ItsyBitsy nRF52840 Express.
// LED: D9 through 220 Ohm to GND. analogWrite() sets the PWM duty cycle.

const uint8_t LED_PIN = 9;
const int PWM_BITS = 8;
const int PWM_MAX = (1 << PWM_BITS) - 1;   // 255
const uint32_t STEP_DELAY_MS = 5;          // time per step; change it to change the speed

void setup() {
  pinMode(LED_PIN, OUTPUT);
  analogWriteResolution(PWM_BITS);
  analogWrite(LED_PIN, 0);
  Serial.begin(115200);
}

void loop() {
  Serial.println("UP");
  for (int duty = 0; duty <= PWM_MAX; duty++) {
    analogWrite(LED_PIN, duty);
    delay(STEP_DELAY_MS);
  }

  Serial.println("DOWN");
  for (int duty = PWM_MAX; duty >= 0; duty--) {
    analogWrite(LED_PIN, duty);
    delay(STEP_DELAY_MS);
  }
}
