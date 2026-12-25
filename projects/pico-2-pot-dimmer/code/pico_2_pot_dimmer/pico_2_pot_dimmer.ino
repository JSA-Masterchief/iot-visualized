// Pot dims an LED on the Raspberry Pi Pico 2.
// Pot: GND (pin 3) and 3V3 (pin 36) on the ends, wiper on GP26 (ADC0, pin 31).
// LED: GP15 (pin 20) through 220 Ohm to GND.

const uint8_t POT_PIN = 26;
const uint8_t LED_PIN = 15;
const int ADC_BITS = 12;
const int ADC_MAX = (1 << ADC_BITS) - 1;   // 4095
const int PWM_MAX = 255;                   // 8-bit PWM range set below

void setup() {
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(ADC_BITS);
  analogWriteRange(PWM_MAX);
}

void loop() {
  int raw = analogRead(POT_PIN);
  int duty = (long)raw * PWM_MAX / ADC_MAX;   // scale 0..4095 to 0..255
  analogWrite(LED_PIN, duty);
  delay(10);
}
