// Switch a load from pin 7 through the transistor: on for a second, off for a second.
// Wiring: see this part's wiring list; the load sits between its supply and the drain/collector.

const int CTRL = 7;

void setup() {
  pinMode(CTRL, OUTPUT);
}

void loop() {
  digitalWrite(CTRL, HIGH); delay(1000);
  digitalWrite(CTRL, LOW);  delay(1000);
}
