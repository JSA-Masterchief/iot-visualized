// High-side switch: LOW on pin 7 turns the PNP on, feeding the load from the supply.
// Wiring: see this part's wiring list. The load's other end goes to GND.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);   // start off
}

void loop() {
  digitalWrite(CTRL, LOW);  delay(1000);   // on
  digitalWrite(CTRL, HIGH); delay(1000);   // off
}
