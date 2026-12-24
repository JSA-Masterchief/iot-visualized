// Read a 9 V battery through a 3:1 divider on A0.
// Wiring: battery + -> 20 kOhm -> A0 -> 10 kOhm -> GND; battery - -> GND
// The divider makes 9 V read as 9 * 10 / 30 = 3 V on the pin.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * 3.0;
  Serial.print(v, 2);
  Serial.println(" V");
  delay(1000);
}
