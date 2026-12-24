// Grove light sensor on A0. The module makes a voltage that follows the light (a photo-resistor and an LM358 op-amp).
// Compare readings in bright light and in the dark on your module: the wiki gives no numeric scale.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

void setup() {
  Serial.begin(9600);
}

void loop() {
  int value = analogRead(A0);
  Serial.print("light reading: ");
  Serial.println(value);
  delay(500);
}
