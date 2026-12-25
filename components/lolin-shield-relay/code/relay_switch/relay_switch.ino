// Switch the relay on and off every two seconds through D1 (GPIO5).
// The coil is driven by a 2N7002 MOSFET, so a HIGH level on D1 closes the relay (schematic).
// COM is joined to NO while the relay is on, and to NC while it is off.

void setup() {
  pinMode(D1, OUTPUT);
  digitalWrite(D1, LOW);
}

void loop() {
  digitalWrite(D1, HIGH);   // relay on
  delay(2000);
  digitalWrite(D1, LOW);    // relay off
  delay(2000);
}
