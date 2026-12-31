// Measure the regulator output on A0 and print it. The Uno's ADC reads 0 to 5 V, so a divider is used when VOUT is above 5 V.
// Wiring: regulator GND -> Uno GND, VOUT -> A0 (through the divider below if the output is above 5 V).
// Divider: VOUT -- R1 -- A0 -- 10 kOhm -- GND, with R1 = 10 kOhm (ratio 2).
// The regulator input comes from your own source (2.9 V to 7.5 V); never feed it from the Uno's 5 V pin if that would put VIN above VOUT.

const float RATIO = 2;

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
