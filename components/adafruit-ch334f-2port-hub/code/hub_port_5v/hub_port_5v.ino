// Print the voltage on the hub's port 1 5V pad. Power the hub from a USB host first.
// Wiring: port 1 5V -> A0, GND -> GND. port 1 5V is 5V from the USB port, which an Arduino analog pin can read directly.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("port 1 5V: ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
