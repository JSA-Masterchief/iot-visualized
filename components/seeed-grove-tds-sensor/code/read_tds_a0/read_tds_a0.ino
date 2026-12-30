// Read the Grove TDS sensor on A0 and print the averaged volts. The wiki: 0 to 2.3 V for 0 to 1000 ppm.
// Calibrate with a known solution: this sketch does not convert volts to ppm.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int TDS_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < 20; i++) {
    sum += analogRead(TDS_PIN);
    delay(10);
  }
  float volts = (sum / 20.0) * 5.0 / 1023.0;
  Serial.print("average volts ");
  Serial.println(volts, 3);
  delay(500);
}
