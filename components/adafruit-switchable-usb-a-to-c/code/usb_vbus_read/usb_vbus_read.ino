// Print the voltage on the breakout's VBUS pad. Plug the connector into a USB power source first.
// Wiring: VBUS -> A0, GND -> GND. VBUS is 5V from the USB port, which an Arduino analog pin can read directly.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("VBUS: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
