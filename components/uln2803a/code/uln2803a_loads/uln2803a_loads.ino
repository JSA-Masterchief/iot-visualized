// ULN2803A on the Uno: inputs 1B..8B on D2..D9. Each output pin pulls low when its input is high,
// so a LED or relay between the load supply and the output pin turns on.
void setup() {
  for (int pin = 2; pin <= 9; pin++) pinMode(pin, OUTPUT);
}

void loop() {
  for (int pin = 2; pin <= 9; pin++) {
    digitalWrite(pin, HIGH);
    delay(200);
    digitalWrite(pin, LOW);
  }
}
