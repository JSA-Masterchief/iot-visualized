// Measure a TLC555 astable's frequency on D2.
// Wiring: OUT -> D2, VDD -> 5V (or 3.3V), GND -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  unsigned long h = pulseIn(2, HIGH, 1000000UL), l = pulseIn(2, LOW, 1000000UL);
  if (h && l) { Serial.print(1e6 / (h + l), 1); Serial.println(" Hz"); } else Serial.println("no signal");
  delay(500);
}
