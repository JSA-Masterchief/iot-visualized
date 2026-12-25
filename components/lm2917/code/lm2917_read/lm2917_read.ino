// Frequency-to-voltage converter: read the converter output on A0 and print it.
// The output is a floating transistor (COL, pin 5), so it needs a pull-up or a load before the voltage
// can be read. The pulse train goes into TACH+ (pin 1). TACH- (pin 8) must be tied to ground.
const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("Vout = ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(500);
}
