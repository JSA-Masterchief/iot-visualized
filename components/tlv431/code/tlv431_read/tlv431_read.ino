// Read the cathode voltage on A0.
// Connect CATHODE to A0 directly only while the cathode stays below 5 V. Above 5 V, add a divider and set DIVIDER_RATIO to (R_top + R_bottom) / R_bottom.
// The divider ratio is 1.0. A0 reads 0 to 5 V, so keep the divided voltage under 5 V.
const float DIVIDER_RATIO = 1.0;
const float ADC_REF = 5.0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * ADC_REF / 1023.0 * DIVIDER_RATIO;
  Serial.print("Output = ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(500);
}
