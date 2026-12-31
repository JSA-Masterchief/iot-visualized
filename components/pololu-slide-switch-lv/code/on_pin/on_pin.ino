// Turn the load on and off from the Uno through the ON pin of the Pololu MOSFET slide switch.
// Wiring: switch GND -> Uno GND, ON -> D2. Set the on-board slide switch to OFF first: the ON pin only works then.
// Driving ON above about 1 V turns the switch on; low or disconnected leaves it off.

const int ON_PIN = 2;

void setup() {
  pinMode(ON_PIN, OUTPUT);
}

void loop() {
  digitalWrite(ON_PIN, HIGH);
  delay(5000);
  digitalWrite(ON_PIN, LOW);
  delay(5000);
}
