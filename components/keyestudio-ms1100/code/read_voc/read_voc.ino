// Read the MS1100 formaldehyde / benzene / VOC gas sensor on A0 and print the analog voltage.
// The wiki gives no conversion to a gas concentration, so the sketch prints volts only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(A0) * 5.0 / 1023.0;
  Serial.print("MS1100 volts ");
  Serial.println(volts, 3);
  delay(1000);
}
