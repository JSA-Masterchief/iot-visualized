// Read the SEN0165 ORP meter on A0 and print the output voltage.
// The wiki's range is -2000 mV to 2000 mV. The Uno's ADC reads 0-5 V, so the output is shown as volts here.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("ORP output volts ");
  Serial.println(volts, 3);
  delay(1000);
}
