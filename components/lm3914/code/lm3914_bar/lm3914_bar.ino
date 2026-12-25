// LM3914 bar display check: read the signal (a pot wiper, 0 to 5 V) on A0 and print a 10-step bar.
// Wire the LED display as in the datasheet's 0 to 5 V bar-graph circuit (figure 1, page 2) for the divider and LED resistors.
const int SIG_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(SIG_PIN) * 5.0 / 1023.0;
  int steps = (int)(volts / 5.0 * 10.0 + 0.5);   // 0 to 10 LEDs
  Serial.print(volts, 2);
  Serial.print(" V  ");
  for (int i = 0; i < steps; i++) Serial.print('#');
  Serial.println();
  delay(200);
}
