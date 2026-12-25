// Read the 5 V output on A0.
// Connect OUTPUT to A0 directly. The 5 V output is within the Uno's 0 to 5 V input range.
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
