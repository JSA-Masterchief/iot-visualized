// Read the SEN-VIB01 piezo vibration sensor on A0 (Joy-IT manual example, 5 V reference).
// The sensor has no supply pin: the vibration itself generates the voltage on S.
void setup() {
  Serial.begin(115200);
}

void loop() {
  int sensorValue = analogRead(A0);
  float voltage = sensorValue * (5.0 / 1023.0);
  Serial.println(voltage);
}
