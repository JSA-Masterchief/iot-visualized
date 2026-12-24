// Drive a PNP high-side switch from pin 7: LOW on the base turns the load on.
// Wiring: see this part's wiring list. The load sits between the collector and GND.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);   // start off
}

void loop() {
  digitalWrite(CTRL, LOW);  delay(1000);   // on
  digitalWrite(CTRL, HIGH); delay(1000);   // off
}
