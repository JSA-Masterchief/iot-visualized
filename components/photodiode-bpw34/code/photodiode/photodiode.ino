// BPW34 reverse-biased with a 1 MOhm load resistor: brighter light = higher voltage.
// Wiring: 5V -> BPW34 cathode; anode -> A0 -> 1 MOhm -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(A0));
  delay(100);
}
