// The MF-R010 is a passive resettable fuse: it needs nothing from the Uno.
// This sketch just says so on the serial monitor.

void setup() {
  Serial.begin(9600);
  Serial.println("MF-R010: PTC fuse, trips at 0.20 A and resets when cool.");
}

void loop() {
  delay(5000);
}
