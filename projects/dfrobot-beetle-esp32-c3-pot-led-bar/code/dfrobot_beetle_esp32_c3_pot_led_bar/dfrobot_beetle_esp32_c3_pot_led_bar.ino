// Pot level bar on a DFRobot Beetle ESP32-C3: pot wiper IO0 (ADC), LEDs on IO4, IO5, IO6, IO7 (through 220 Ohm).
const int POT_PIN = 0;
const int LEDS[4] = {4, 5, 6, 7};

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  for (int i = 0; i < 4; i++) pinMode(LEDS[i], OUTPUT);
}

void loop() {
  int raw = analogRead(POT_PIN);                  // 0 to 4095
  int lit = raw * 5 / 4096;                       // 0 to 4 LEDs
  for (int i = 0; i < 4; i++) digitalWrite(LEDS[i], lit > i ? HIGH : LOW);
  Serial.print("raw "); Serial.print(raw);
  Serial.print("  leds "); Serial.println(lit);
  delay(50);
}
