// LDR in a voltage divider on A0.
// Wiring: 5V -> LDR -> A0 -> 10 kOhm -> GND
// More light = lower LDR resistance = higher reading.

void setup() {
  Serial.begin(9600);
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  int light = analogRead(A0);            // 0 (dark) .. 1023 (bright)
  digitalWrite(LED_BUILTIN, light < 300 ? HIGH : LOW);   // a night light
  Serial.println(light);
  delay(200);
}
