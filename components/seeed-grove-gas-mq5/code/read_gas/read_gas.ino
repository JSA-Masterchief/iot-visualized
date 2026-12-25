// Grove gas sensor (MQ5) on A0. The output voltage follows gas concentration as a trend only (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used). Let the heater warm up for at least 24 hours before you trust the trend.

const int GAS_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(GAS_PIN);
  Serial.println(raw);
  delay(1000);
}
