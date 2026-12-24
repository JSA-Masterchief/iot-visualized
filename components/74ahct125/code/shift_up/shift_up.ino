// Use a 74AHCT125 to turn a 3.3 V board's data signal into 5 V (for example for WS2812B LEDs).
// Here an Uno just toggles the input so you can see the output follow.
// Wiring: 1A <- D6, 1OE -> GND, VCC -> 5V, GND -> GND; 1Y -> LED strip DIN

void setup() {
  pinMode(6, OUTPUT);
}

void loop() {
  digitalWrite(6, HIGH); delay(500);
  digitalWrite(6, LOW);  delay(500);
}
