// Read the ADC on GPIO0 (ADC1 channel 0 on the ESP32-C3) once a second and print the raw value.
// Connect a voltage between 0 V and 3.3 V to GPIO0 and GND. No library is used.

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}

void loop() {
  int raw = analogRead(0);
  Serial.print("GPIO0 raw ADC: ");
  Serial.println(raw);
  delay(1000);
}
