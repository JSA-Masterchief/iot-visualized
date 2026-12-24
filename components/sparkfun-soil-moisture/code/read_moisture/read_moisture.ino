// Read the SparkFun Soil Moisture Sensor once a second.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0
// Higher numbers mean wetter soil. The readings change with the sensor's supply voltage.
// Keep the probes unpowered between readings: the guide warns that constant power corrodes them.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.println(raw);
  delay(1000);
}
