// Read the Grove voltage divider output on A0 and print the A0 voltage and the raw count.
// The wiki: the gain is set by the dial switch (gain 3 or 10), and the input goes on J1.
// This sketch prints the A0 voltage only. Multiply by the gain's scale factor once you have confirmed it in the wiki's demo.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0. The external voltage goes to J1 (not to the Uno).

const int DIV_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(DIV_PIN);
  float a0_volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  A0 volts ");
  Serial.println(a0_volts, 3);
  delay(500);
}
