// PWM LED fade on the Raspberry Pi Pico.
// The LED is on GP15 (pin 20) through 220 Ohm. analogWrite() sets the PWM duty
// cycle from 0 (off) to PWM_MAX (full on).

const uint8_t LED_PIN = 15;        // GP15
const int PWM_MAX = 255;           // top of the duty range set below
const uint32_t STEP_DELAY_MS = 5;  // time per step; change it to change the speed

void setup() {
  pinMode(LED_PIN, OUTPUT);
  analogWriteRange(PWM_MAX);       // duty values run 0 to 255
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
