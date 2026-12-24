// Bourns 3296 wiring: pin 1 (CW) -> 5V, pin 3 (CCW) -> GND, pin 2 (wiper) -> A0.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("wiper: ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(300);
}
