// LM13700 test: read the OTA output (through its load resistor) on A0 and print the voltage.
// The gain is set by the bias current into an Amp Bias pin (datasheet circuit). This sketch only reads the result.
const int OTA_OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(OTA_OUT_PIN) * 5.0 / 1023.0;
  Serial.print("OTA output = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
