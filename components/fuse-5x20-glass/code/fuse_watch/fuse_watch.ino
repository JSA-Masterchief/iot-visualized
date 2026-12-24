// A fuse is a wire: this just reads the supply voltage on both sides of it.
// Wiring: supply + -> fuse C1 ; fuse C2 -> A0 (through 10 kOhm) and the load
// If A0 reads 0 V with the load on, the fuse has blown.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.println(v < 0.5 ? "no voltage after the fuse: blown or open" : "fuse is passing current");
  delay(500);
}
