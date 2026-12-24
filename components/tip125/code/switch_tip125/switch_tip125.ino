// High-side PNP Darlington switch: LOW on pin 7 turns it on.
// Wiring: see this part's wiring list.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
  digitalWrite(CTRL, HIGH);
}

void loop() {
  digitalWrite(CTRL, LOW);  delay(1000);
  digitalWrite(CTRL, HIGH); delay(1000);
}
