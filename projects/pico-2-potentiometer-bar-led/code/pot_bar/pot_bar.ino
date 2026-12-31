// Five-LED level bar on a Pico 2. Knob wiper on GP26 (analog). LEDs on GP10 to GP14.
// The knob's travel is split into five bands; each band lights one more LED.
const int KNOB_PIN = 26;
const int LED_PINS[5] = {10, 11, 12, 13, 14};

void setup() {
  for (int i = 0; i < 5; i++) pinMode(LED_PINS[i], OUTPUT);
  analogReadResolution(12);
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(KNOB_PIN);             // 0 to 4095
  int level = map(raw, 0, 4095, 0, 5);        // 0 to 5 LEDs lit
  for (int i = 0; i < 5; i++) {
    digitalWrite(LED_PINS[i], i < level ? HIGH : LOW);
  }
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  lit ");
  Serial.println(level);
  delay(50);
}
