// Print a counter over USB serial. Needs no wiring: plug in the Pro Micro and open the Serial Monitor.
// Board: Arduino Leonardo core (the Pro Micro 5V/16MHz is Leonardo-compatible, per the guide).

unsigned long count = 0;

void setup() {
  Serial.begin(9600);
  unsigned long start = millis();
  while (!Serial && millis() - start < 3000) {
  }
}

void loop() {
  Serial.print("count ");
  Serial.println(count);
  count++;
  delay(500);
}
