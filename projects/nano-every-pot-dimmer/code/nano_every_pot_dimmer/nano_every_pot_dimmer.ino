// Pot dims an LED on the Arduino Nano Every.
// Pot: GND_1 and 5V on the ends, wiper on A0.
// LED: D9 (PWM) through 470 Ohm to GND_2.

const uint8_t POT_PIN = A0;
const uint8_t LED_PIN = 9;
const int ADC_MAX = 1023;   // analogRead() returns 0 to 1023
const int PWM_MAX = 255;    // analogWrite() takes 0 to 255

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  int raw = analogRead(POT_PIN);
  int duty = (long)raw * PWM_MAX / ADC_MAX;  // scale 0..1023 to 0..255
  analogWrite(LED_PIN, duty);
  delay(10);
}
