// Read the ADC1 channel on GPIO1 (ADC1_CH0 in the pinout drawing) and print the value once a second.
// No library is used. Connect a voltage between 0 V and 3.3 V to GPIO1 and GND.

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
