// Read the Grove oxygen sensor (ME2-O2) on A0 and print the averaged voltage.
// The wiki: allow a 20 minute preheat, and calibrate against fresh air at start-up.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0.
// This prints volts only. Converting volts to a percent needs your own calibration in fresh air.

const int O2_PIN = A0;
const float ADC_REF = 5.0;   // Uno 5 V reference. Use 3.3 if the module runs from 3.3 V.

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 16; i++) {
    sum += analogRead(O2_PIN);
    delay(10);
  }
  float volts = (sum / 16.0) * ADC_REF / 1023.0;
  Serial.print("average volts ");
  Serial.println(volts, 3);
  delay(500);
}
