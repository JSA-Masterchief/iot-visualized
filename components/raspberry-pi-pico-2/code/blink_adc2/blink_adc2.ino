// Raspberry Pi Pico 2 (arduino-pico core): blink the LED and read ADC0 on GP26.
// Wiring: a potentiometer's ends to 3V3(OUT) and AGND, its middle pin to GP26.

const int POT = 26;          // GP26 = ADC0

void setup() {
  Serial.begin(115200);
  pinMode(LED_BUILTIN, OUTPUT);   // GPIO25 on Pico, the wireless chip on Pico W
  analogReadResolution(12);        // 0..4095
}

void loop() {
  digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
  int raw = analogRead(POT);
  float volts = raw * 3.3f / 4095.0f;
  Serial.print("GP26: ");
  Serial.print(raw);
  Serial.print("  ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(250);
}
