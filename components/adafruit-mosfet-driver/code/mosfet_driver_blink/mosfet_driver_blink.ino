// Switch a load on and off through the MOSFET driver once a second.
// Wiring: V+ -> the load supply (5V here), GND -> GND, In -> D5. The load goes between the + and - terminals (or V+ and Out):
// Out is pulled to ground while In is high. The load can draw up to 1.5 A continuous.

const int PIN_IN = 5;

void setup() {
  pinMode(PIN_IN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_IN, HIGH);
  delay(1000);
  digitalWrite(PIN_IN, LOW);
  delay(1000);
}
