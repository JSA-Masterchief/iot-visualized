// FSR 402 in a voltage divider on A0.
// Wiring: 5V -> FSR -> A0 -> 10 kOhm -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  int v = analogRead(A0);
  const char* how = v < 10 ? "nothing" : v < 200 ? "light touch" : v < 500 ? "squeeze" : v < 800 ? "medium" : "hard";
  Serial.print(v); Serial.print("  "); Serial.println(how);
  delay(100);
}
