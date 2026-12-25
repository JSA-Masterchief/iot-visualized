// Read the ADC on GPIO1 (ADC1 channel 0) once a second and print the raw value.
// Connect a voltage between 0 V and 3.3 V to GPIO1 and GND. No library is used.

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}

void loop() {
  int raw = analogRead(1);
  Serial.print("GPIO1 raw ADC: ");
  Serial.println(raw);
  delay(1000);
}
