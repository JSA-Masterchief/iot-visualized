// Red, then green, then both on (one resistor each): a three-leg LED.
// Wiring: AR -> pin 9 via 220 Ohm; AG -> pin 10 via 220 Ohm; K -> GND.

const int RED = 9;
const int GREEN = 10;

void setup() {
  pinMode(RED, OUTPUT);
  pinMode(GREEN, OUTPUT);
}

void loop() {
  digitalWrite(RED, HIGH);  digitalWrite(GREEN, LOW);  delay(800);
  digitalWrite(RED, LOW);   digitalWrite(GREEN, HIGH); delay(800);
  digitalWrite(RED, HIGH);  digitalWrite(GREEN, HIGH); delay(800);
  digitalWrite(RED, LOW);   digitalWrite(GREEN, LOW);  delay(400);
}
