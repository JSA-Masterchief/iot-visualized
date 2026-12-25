// The RLB0812 is a passive inductor: there is nothing to program.
// This sketch just says so on the serial monitor.

void setup() {
  Serial.begin(9600);
  Serial.println("RLB0812: passive inductor, no pins to drive.");
}

void loop() {
  delay(5000);
}
