// Read the 12 V output on A0 through a divider.
// Connect OUTPUT to A0 through two 10 kOhm resistors. The divider keeps 12 V at 6 V on the pin.
// The divider ratio is 2.0. A0 reads 0 to 5 V, so keep the divided voltage under 5 V.
const float DIVIDER_RATIO = 2.0;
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
