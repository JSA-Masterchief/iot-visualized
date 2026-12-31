// Measure the regulator output on A0 and print it. The Uno's ADC reads 0 to 5 V, so a divider is used when the output is above 5 V.
// Wiring: regulator GND -> Uno GND, VOUT -> A0 (through the divider below if the output is above 5 V).
// Divider: VOUT -- R1 -- A0 -- 10 kOhm -- GND, with R1 = 20 kOhm (ratio 3).
// The regulator input comes from your own supply (2.9 V up to the output setting); share its ground with the Uno only on the output side.

const float RATIO = 3;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0 * RATIO;
  Serial.print("VOUT = ");
  Serial.print(v, 2);
  Serial.println(" V");
  delay(500);
}
