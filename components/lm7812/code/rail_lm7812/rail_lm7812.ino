// Measure the LM7812's 12 V output through a divider: 10 kOhm from OUTPUT to A0, 4.7 kOhm from A0 to GND.
// The divider scales 12 V down to about 3.9 V, inside the Uno's 5 V range.
// Wiring: input 14.5 V to 27 V -> INPUT (pin 1), GND (pin 2) -> GND, OUTPUT (pin 3) -> 10k -> A0, A0 -> 4.7k -> GND.

void setup() {
  Serial.begin(9600);
}

void loop() {
  float adc = analogRead(A0) * 5.0 / 1023.0;
  float rail = adc * (10.0 + 4.7) / 4.7;   // undo the divider
  Serial.print("12 V rail: ");
  Serial.print(rail, 2);
  Serial.println(rail > 11.5 ? " V  (in regulation)" : " V  (low: input below 14.5 V?)");
  delay(500);
}
